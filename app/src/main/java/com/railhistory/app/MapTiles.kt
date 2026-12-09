package com.railhistory.app

import android.content.Context
import android.os.Handler
import android.os.Looper
import android.widget.Toast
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
    /** Start downloading tiles at this zoom; draw them from DRAW_ZOOM (fewer tiles are in view when zoomed in). */
    const val MIN_ZOOM = 7.5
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
    private var told = false

    fun dir(ctx: Context) = File(ctx.applicationContext.filesDir, "maps").apply { mkdirs() }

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
        for (k in keys) {
            synchronized(this) {
                if (mem.containsKey(k) || busy.contains(k) || absent.contains(k)) return@synchronized
                busy.add(k)
                pool.execute { try { if (fetch(app, k)) main.post(changed) } finally { synchronized(this) { busy.remove(k) } } }
            }
        }
    }

    private fun fetch(app: Context, key: String): Boolean {
        val f = File(dir(app), "$key.bin")
        if (!f.exists()) {
            val idx = loadIndex(app)
            if (idx == null) return false                       // offline and no index yet: try again later
            if (!idx.containsKey(key)) { synchronized(this) { absent.add(key) }; return false }
            if (!told) { told = true; main.post { Toast.makeText(app, "Downloading map data for this area (about " + ((idx[key] ?: 0L) / 1048576 + 1) + " MB)…", Toast.LENGTH_LONG).show() } }
            val part = File(dir(app), "$key.part")
            if (!download(BASE + "$key.bin", part)) { part.delete(); return false }
            part.renameTo(f)
        }
        val layer = StreetLayer.parseFile(f) ?: run { f.delete(); return false }
        synchronized(mem) { mem[key] = layer }
        return true
    }

    private fun loadIndex(app: Context): Map<String, Long>? {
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

    private fun download(url: String, to: File): Boolean = runCatching {
        val c = URL(url).openConnection() as HttpURLConnection
        c.connectTimeout = 15000; c.readTimeout = 30000; c.instanceFollowRedirects = true
        if (c.responseCode != 200) return false
        c.inputStream.use { i -> to.outputStream().use { o -> i.copyTo(o) } }
        true
    }.getOrDefault(false)

    /** Size of downloaded map data in bytes. */
    fun usedBytes(ctx: Context): Long = dir(ctx).listFiles()?.filter { it.name.startsWith("t_") }?.sumOf { it.length() } ?: 0L

    fun deleteAll(ctx: Context) {
        dir(ctx).listFiles()?.forEach { it.delete() }
        synchronized(mem) { mem.clear() }
        synchronized(this) { absent.clear() }
        index = null
    }
}
