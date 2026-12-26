package com.railhistory.app

import android.content.Context
import android.os.Build
import android.os.Environment
import android.os.Handler
import android.os.Looper
import android.util.Log
import org.json.JSONObject
import java.io.File
import java.net.HttpURLConnection
import java.net.URL
import java.util.concurrent.Executors

/**
 * World map data for the detailed map: 10 x 10 degree tiles (rail, roads, rivers, canals, built-up areas, towns and a
 * population grid), built by .github/workflows/mapdata.yml with tools/region.py and published as assets of the
 * `mapdata` release. Tiles are downloaded the first time the map is zoomed into them and kept in filesDir/maps.
 */
object MapTiles {
    private const val BASE = "https://github.com/Thebadgamer98/repoapp/releases/download/mapdata/"
    /** Folder the tiles and index.json are downloaded from (also used by the bulk download). */
    fun baseUrl(@Suppress("UNUSED_PARAMETER") ctx: Context): String = BASE
    /** Start downloading tiles at this zoom; draw them from DRAW_ZOOM (fewer tiles are in view when zoomed in). */
    const val MIN_ZOOM = 7.0
    const val DRAW_ZOOM = 6.0
    private const val KEEP = 10                 // tiles kept in memory

    private val pool = Executors.newFixedThreadPool(2)
    private val main = Handler(Looper.getMainLooper())
    private val busy = HashSet<String>()
    private val absent = HashSet<String>()      // tiles the index does not list (open sea, no data)
    private val mem = object : LinkedHashMap<String, StreetLayer>(16, 0.75f, true) {
        override fun removeEldestEntry(e: MutableMap.MutableEntry<String, StreetLayer>) = size > KEEP
    }
    private var index: Map<String, Long>? = null
    private var indexTried = 0L
    private val retryAfter = HashMap<String, Long>()
    private var asked = false
    @Volatile private var lead: String? = null     // the tile nearest the view centre

    // Short message drawn on the map (progress or error); expires by itself.
    @Volatile private var statusText: String? = null
    @Volatile private var statusUntil = 0L
    var onStatus: (() -> Unit)? = null
    var onNeedStorage: (() -> Unit)? = null
    fun status(): String? = if (System.currentTimeMillis() < statusUntil) statusText else null
    fun say(t: String?, ms: Long = 8000) {
        Log.i("RHMap", t ?: "(status cleared)")
        statusText = t; statusUntil = if (t == null) 0 else System.currentTimeMillis() + ms
        main.post { onStatus?.invoke() }
    }

    /** True when "All files access" is on, so tiles live in /sdcard/RailwayHistory/maps and survive uninstalling. */
    fun persistent(): Boolean = Build.VERSION.SDK_INT >= 30 && Environment.isExternalStorageManager()

    fun dir(ctx: Context): File {
        if (persistent()) {
            val d = File(Environment.getExternalStorageDirectory(), (if (BuildConfig.IS_BETA) "RailwayHistoryBeta/maps" else "RailwayHistory/maps"))
            if (d.isDirectory || d.mkdirs()) return d
        }
        return File(ctx.applicationContext.filesDir, "maps").apply { mkdirs() }
    }

    /** Where map data is kept, for the info dialog. */
    fun where(): String = if (persistent()) "Internal storage > "+(if (BuildConfig.IS_BETA) "RailwayHistoryBeta" else "RailwayHistory")+" > maps (kept if the app is uninstalled)" else "app storage (deleted if the app is uninstalled)"

    /** After "All files access" is granted: moves tiles downloaded so far into the shared folder. */
    fun migrate(ctx: Context) {
        if (!persistent()) return
        pool.execute {
            runCatching {
                val from = File(ctx.applicationContext.filesDir, "maps"); val to = dir(ctx)
                if (from.canonicalPath == to.canonicalPath) return@runCatching
                from.listFiles()?.forEach { f -> val t = File(to, f.name); if (!t.exists()) f.copyTo(t); f.delete() }
                Log.i("RHMap", "migrated map data to " + to.path)
            }
        }
    }

    /** Tiles touching the view (west, south, east, north in degrees), nearest the centre first, at most 6. */
    fun tilesFor(w: Double, s: Double, e: Double, n: Double, cLon: Double, cLat: Double): List<String> {
        val out = ArrayList<Triple<Double, Int, Int>>()
        var lo = Math.floorDiv(Math.floor(w.coerceIn(-180.0, 179.99)).toInt(), 10) * 10
        val hiLon = Math.floorDiv(Math.floor(e.coerceIn(-180.0, 179.99)).toInt(), 10) * 10
        while (lo <= hiLon) {
            var la = Math.floorDiv(Math.floor(s.coerceIn(-90.0, 89.99)).toInt(), 10) * 10
            val hiLat = Math.floorDiv(Math.floor(n.coerceIn(-90.0, 89.99)).toInt(), 10) * 10
            while (la <= hiLat) {
                val dx = (lo + 5) - cLon; val dy = (la + 5) - cLat
                out.add(Triple(dx * dx + dy * dy, lo, la)); la += 10
            }
            lo += 10
        }
        return out.sortedBy { it.first }.take(6).map { "t_${it.second}_${it.third}" }
    }

    fun loaded(): List<StreetLayer> = synchronized(mem) { mem.values.toList() }

    /** Makes sure these tiles are in memory, downloading any that are missing; [changed] runs after each one arrives. */
    fun ensure(ctx: Context, keys: List<String>, changed: () -> Unit) {
        val app = ctx.applicationContext
        lead = keys.firstOrNull()
        for (k in keys) {
            synchronized(this) {
                if (mem.containsKey(k) || busy.contains(k) || absent.contains(k)) return@synchronized
                if ((retryAfter[k] ?: 0L) > System.currentTimeMillis()) return@synchronized
                busy.add(k)
                pool.execute { try { if (fetch(app, k)) main.post(changed) } finally { synchronized(this) { busy.remove(k) } } }
            }
        }
    }

    private fun fetch(app: Context, key: String): Boolean {
        val f = File(dir(app), "$key.bin")
        // A tile that was rebuilt on the server (different size in the index) is downloaded again.
        if (f.exists()) runCatching { loadIndex(app)?.get(key) }.getOrNull()?.let { if (it != f.length()) f.delete() }
        if (!f.exists()) {
            val idx = loadIndex(app)
            if (idx == null) { fail(key, "Can't download map data: no internet connection?"); return false }
            if (!idx.containsKey(key)) { synchronized(this) { absent.add(key) }; if (key == lead) say("No downloadable detail for this area (yet)"); return false }
            if (!asked && !persistent()) { asked = true; main.post { onNeedStorage?.invoke() } }
            val part = File(dir(app), "$key.part")
            val mb = (idx[key] ?: 0L) / 1048576.0
            val size = String.format(java.util.Locale.US, "%.1f", mb)
            say("Downloading map data… 0% ($size MB)", 60000)
            if (!download(BASE + "$key.bin", part) { pct -> say("Downloading map data… $pct% ($size MB)", 60000) }) { part.delete(); fail(key, "Map data download failed. Will retry shortly."); return false }
            if (!part.renameTo(f)) { part.copyTo(f, true); part.delete() }
        }
        val layer = StreetLayer.parseFile(f) ?: run { f.delete(); fail(key, "Map data file was damaged; will download it again."); return false }
        synchronized(mem) { mem[key] = layer }
        say("Map data loaded", 1500)
        return true
    }

    private fun fail(key: String, msg: String) {
        synchronized(this) { retryAfter[key] = System.currentTimeMillis() + 30_000L }
        say(msg, 12000)
        main.postDelayed({ onStatus?.invoke() }, 31_000L)   // redraw, which retries
    }

    fun loadIndex(app: Context): Map<String, Long>? {
        index?.let { return it }
        val f = File(dir(app), "index.json")
        val stale = !f.exists() || System.currentTimeMillis() - f.lastModified() > 24 * 3600_000L
        if (stale && System.currentTimeMillis() - indexTried > 5 * 60_000L) {
            indexTried = System.currentTimeMillis()
            val part = File(dir(app), "index.part")
            if (download(BASE + "index.json", part)) { part.renameTo(f); synchronized(this) { absent.clear() } } else part.delete()
        }
        if (!f.exists()) return null
        return runCatching {
            val t = JSONObject(f.readText()).getJSONObject("tiles")
            val m = HashMap<String, Long>(); t.keys().forEach { m[it] = t.getLong(it) }
            m as Map<String, Long>
        }.getOrNull()?.also { index = it }
    }

    private fun download(url: String, to: File, progress: ((Int) -> Unit)? = null): Boolean = try {
        val c = URL(url).openConnection() as HttpURLConnection
        c.connectTimeout = 15000; c.readTimeout = 30000; c.instanceFollowRedirects = true
        if (c.responseCode != 200) { Log.w("RHMap", "HTTP " + c.responseCode + " for " + url); false }
        else {
            val total = c.contentLengthLong
            c.inputStream.use { i -> to.outputStream().use { o ->
                val buf = ByteArray(64 * 1024); var done = 0L; var last = -1
                while (true) {
                    val n = i.read(buf); if (n < 0) break
                    o.write(buf, 0, n); done += n
                    if (progress != null && total > 0) { val p = (done * 100 / total).toInt(); if (p != last && p % 5 == 0) { last = p; progress(p) } }
                }
            } }
            true
        }
    } catch (e: Exception) { Log.w("RHMap", "download failed: " + e); false }

    /** Downloads [url] to [to], continuing a partial file when the server allows it. Returns false on failure or when [stop] is true. */
    fun downloadResumable(url: String, to: File, stop: () -> Boolean, progress: (Long) -> Unit): Boolean = try {
        val have = if (to.exists()) to.length() else 0L
        val c = URL(url).openConnection() as HttpURLConnection
        c.connectTimeout = 15000; c.readTimeout = 30000; c.instanceFollowRedirects = true
        if (have > 0) c.setRequestProperty("Range", "bytes=$have-")
        val code = c.responseCode
        if (code != 200 && code != 206) { Log.w("RHMap", "HTTP $code for $url"); if (code == 416) to.delete(); false }
        else {
            var done = if (code == 206) have else 0L
            c.inputStream.use { i -> java.io.FileOutputStream(to, code == 206).use { o ->
                val buf = ByteArray(64 * 1024)
                while (!stop()) {
                    val n = i.read(buf); if (n < 0) return@use
                    o.write(buf, 0, n); done += n; progress(done)
                }
            } }
            !stop()
        }
    } catch (e: Exception) { Log.w("RHMap", "download failed: $e"); false }

    /** Size of downloaded map data in bytes. */
    fun usedBytes(ctx: Context): Long = dir(ctx).listFiles()?.filter { it.name.startsWith("t_") }?.sumOf { it.length() } ?: 0L

    fun deleteAll(ctx: Context) {
        dir(ctx).listFiles()?.forEach { it.delete() }
        synchronized(mem) { mem.clear() }
        synchronized(this) { absent.clear(); retryAfter.clear() }
        index = null
    }
}
