package com.railhistory.app

import android.content.Context
import android.graphics.Bitmap
import android.graphics.BitmapFactory
import android.net.Uri
import android.os.Handler
import android.os.Looper
import org.json.JSONArray
import org.json.JSONObject
import java.io.File
import java.net.HttpURLConnection
import java.net.URL
import java.security.MessageDigest
import java.util.concurrent.Executors

/**
 * Live Wikipedia / Wikimedia client (free public APIs, no key, no login).
 * Polite by design: descriptive User-Agent, one request at a time per worker (2 workers),
 * and every response cached on the device for 24 hours. When offline an expired cache entry
 * is still used (marked stale) rather than showing nothing.
 */
object Wiki {
    const val HOST = "https://en.wikipedia.org"
    const val TTL_MS = 24L * 3600 * 1000
    private val pool = Executors.newFixedThreadPool(2)
    private val main = Handler(Looper.getMainLooper())

    val userAgent: String get() =
        "RailwayHistoryApp/${BuildConfig.VERSION_NAME} (https://github.com/Thebadgamer98/repoapp; Android reader app, contact via GitHub issues)"

    /** Result of a fetch: [Ok] with data (maybe from an old cache), [NotFound], or [Offline] (no network and nothing cached). */
    sealed class Res<out T> {
        data class Ok<T>(val v: T, val stale: Boolean = false) : Res<T>()
        object NotFound : Res<Nothing>()
        object Offline : Res<Nothing>()
    }

    data class Summary(
        val title: String, val description: String?, val extract: String,
        val thumb: String?, val original: String?, val pageUrl: String, val historyUrl: String, val lang: String,
        val qid: String? = null,
    )
    data class Credit(val file: String, val artist: String, val license: String, val url: String)

    fun slug(title: String) = title.trim().replace(' ', '_')
    fun pageUrl(title: String) = "$HOST/wiki/" + Uri.encode(slug(title), "_(),:'")
    fun historyUrl(title: String) = "$HOST/w/index.php?title=" + Uri.encode(slug(title)) + "&action=history"

    /** If [u] is a Wikipedia article URL, its title (decoded, underscores kept as spaces), else null. */
    fun titleOf(u: Uri): String? {
        val h = u.host ?: return null
        if (!(h == "wikipedia.org" || h == "wikipedia.com" || h.endsWith(".wikipedia.org") || h.endsWith(".wikipedia.com"))) return null
        val seg = u.path?.takeIf { it.startsWith("/wiki/") }?.removePrefix("/wiki/")
            ?: u.getQueryParameter("title")
            ?: return null
        val t = Uri.decode(seg).replace('_', ' ').trim()
        if (t.isEmpty() || t.contains(':') && t.substringBefore(':').lowercase() in setOf("special", "file", "category", "help", "talk", "template", "wikipedia", "portal")) return null
        return t
    }

    // ---- public calls (callbacks on the main thread) ----

    fun summary(ctx: Context, title: String, cb: (Res<Summary>) -> Unit) = async(cb) {
        get(ctx, "$HOST/api/rest_v1/page/summary/" + Uri.encode(slug(title), "(),:'")).map { j ->
            val o = JSONObject(j)
            if (o.optString("type") == "https://mediawiki.org/wiki/HyperSwitch/errors/not_found") return@map null
            val t = o.optString("title", title)
            Summary(t, o.optString("description").ifBlank { null }, o.optString("extract"),
                o.optJSONObject("thumbnail")?.optString("source"), o.optJSONObject("originalimage")?.optString("source"),
                o.optJSONObject("content_urls")?.optJSONObject("desktop")?.optString("page") ?: pageUrl(t), historyUrl(t),
                o.optString("lang", "en"), o.optString("wikibase_item").ifBlank { null })
        }
    }

    /** Wikipedia pages with coordinates near a point (title, lat, lon, metres away), nearest first. */
    data class Near(val title: String, val lat: Double, val lon: Double, val metres: Double)
    fun near(ctx: Context, lat: Double, lon: Double, radiusM: Int, cb: (Res<List<Near>>) -> Unit) = async(cb) {
        val u = "$HOST/w/api.php?action=query&list=geosearch&format=json&gslimit=30&gsradius=$radiusM&gscoord=" +
            String.format(java.util.Locale.US, "%.4f", lat) + "%7C" + String.format(java.util.Locale.US, "%.4f", lon)
        get(ctx, u).map { j ->
            val a = JSONObject(j).getJSONObject("query").getJSONArray("geosearch")
            (0 until a.length()).map { a.getJSONObject(it) }.map { Near(it.getString("title"), it.optDouble("lat"), it.optDouble("lon"), it.optDouble("dist")) }
        }
    }

    /** Wikitext of the lead section (the infobox lives there), for the population/area fallback when Wikidata has no value. */
    fun leadWikitext(ctx: Context, title: String, cb: (Res<String>) -> Unit) = async(cb) {
        get(ctx, "$HOST/w/api.php?action=parse&format=json&formatversion=2&prop=wikitext&section=0&redirects=1&page=" + Uri.encode(slug(title), "(),:'")).map { j ->
            JSONObject(j).getJSONObject("parse").getString("wikitext")
        }
    }

    /** Raw Wikidata claims for one item (population, area, inception...), parsed by [Settlements]. */
    fun wikidataClaims(ctx: Context, qid: String, cb: (Res<JSONObject>) -> Unit) = async(cb) {
        get(ctx, "https://www.wikidata.org/w/api.php?action=wbgetentities&format=json&props=claims&ids=" + Uri.encode(qid)).map { j ->
            JSONObject(j).getJSONObject("entities").getJSONObject(qid).getJSONObject("claims")
        }
    }

    fun html(ctx: Context, title: String, cb: (Res<String>) -> Unit) = async(cb) {
        get(ctx, "$HOST/api/rest_v1/page/html/" + Uri.encode(slug(title), "(),:'")).map { it }
    }

    /** Author and licence for Wikimedia files, by file name ("Foo.jpg"): Commons first, then files local to English Wikipedia. */
    fun credits(ctx: Context, files: List<String>, cb: (Res<List<Credit>>) -> Unit) = async(cb) {
        val names = files.distinct().take(20)
        if (names.isEmpty()) return@async Res.Ok(emptyList<Credit>())
        val first = creditsAt(ctx, "https://commons.wikimedia.org", names)
        if (first !is Res.Ok) return@async first
        val missing = names.filter { n -> first.v.none { it.file.replace('_', ' ') == n.replace('_', ' ') } }
        if (missing.isEmpty()) return@async first
        val second = (creditsAt(ctx, HOST, missing) as? Res.Ok)?.v ?: emptyList()
        Res.Ok(first.v + second, first.stale)
    }

    private fun creditsAt(ctx: Context, host: String, names: List<String>): Res<List<Credit>> {
        val titles = names.joinToString("|") { "File:$it" }
        val url = "$host/w/api.php?action=query&format=json&prop=imageinfo&iiprop=extmetadata%7Curl" +
            "&iiextmetadatafilter=Artist%7CLicenseShortName%7CCredit&origin=*&titles=" + Uri.encode(titles)
        return get(ctx, url).map { j ->
            val pages = JSONObject(j).optJSONObject("query")?.optJSONObject("pages") ?: return@map emptyList<Credit>()
            val out = ArrayList<Credit>()
            for (k in pages.keys()) {
                val p = pages.getJSONObject(k)
                val info = p.optJSONArray("imageinfo")?.optJSONObject(0) ?: continue
                val m = info.optJSONObject("extmetadata")
                fun f(n: String) = stripTags(m?.optJSONObject(n)?.optString("value").orEmpty())
                val file = p.optString("title").removePrefix("File:")
                out.add(Credit(file, f("Artist").ifBlank { f("Credit") }.ifBlank { "Unknown author" },
                    f("LicenseShortName").ifBlank { "See file page" },
                    "$host/wiki/" + Uri.encode("File:" + file.replace(' ', '_'), "_(),:'")))
            }
            out
        }
    }

    /** Thumbnail bytes decoded to a bitmap, with the same 24 h disk cache. */
    fun image(ctx: Context, url: String, cb: (Bitmap?) -> Unit) {
        pool.execute {
            val b = (get(ctx, url, binary = true) as? Res.Ok)?.let { runCatching { BitmapFactory.decodeFile(it.v) }.getOrNull() }
            main.post { cb(b) }
        }
    }

    /** Commons file name from an upload.wikimedia.org image URL, or null. */
    fun fileOf(src: String): String? {
        val m = Regex("""upload\.wikimedia\.org/wikipedia/(?:commons|en)/(?:thumb/)?[0-9a-f]/[0-9a-f]{2}/([^/]+)""").find(src) ?: return null
        return Uri.decode(m.groupValues[1]).replace('_', ' ')
    }

    fun stripTags(s: String) = android.text.Html.fromHtml(s, android.text.Html.FROM_HTML_MODE_COMPACT).toString().trim()

    // ---- plumbing ----

    private fun <T> Res<String>.map(f: (String) -> T?): Res<T> = when (this) {
        is Res.Ok -> try { f(v)?.let { Res.Ok(it, stale) } ?: Res.NotFound } catch (e: Exception) { Res.NotFound }
        Res.NotFound -> Res.NotFound
        Res.Offline -> Res.Offline
    }

    private fun <T> async(cb: (Res<T>) -> Unit, work: () -> Res<T>) {
        pool.execute {
            val r = try { work() } catch (e: Exception) { Res.Offline }
            main.post { cb(r) }
        }
    }

    private fun cacheFile(ctx: Context, url: String): File {
        val d = File(ctx.cacheDir, "wiki"); d.mkdirs()
        val h = MessageDigest.getInstance("SHA-1").digest(url.toByteArray()).joinToString("") { "%02x".format(it) }
        return File(d, h)
    }

    /**
     * Returns the body text (or, for binary, the cached file path). Fresh cache wins; otherwise network;
     * on network failure an expired cache entry is used; 404 is NotFound (and remembered for a day).
     */
    private fun get(ctx: Context, url: String, binary: Boolean = false): Res<String> {
        val f = cacheFile(ctx, url)
        val miss = File(f.path + ".404")
        val now = System.currentTimeMillis()
        if (miss.exists() && now - miss.lastModified() < TTL_MS) return Res.NotFound
        if (f.exists() && now - f.lastModified() < TTL_MS) return Res.Ok(if (binary) f.path else f.readText())
        return try {
            val c = URL(url).openConnection() as HttpURLConnection
            c.connectTimeout = 8000; c.readTimeout = 12000
            c.setRequestProperty("User-Agent", userAgent)
            c.setRequestProperty("Accept-Encoding", "gzip")
            c.setRequestProperty("Api-User-Agent", userAgent)
            when (val code = c.responseCode) {
                200 -> {
                    val raw = if (c.contentEncoding == "gzip") java.util.zip.GZIPInputStream(c.inputStream) else c.inputStream
                    val bytes = raw.use { it.readBytes() }
                    f.writeBytes(bytes); miss.delete()
                    Res.Ok(if (binary) f.path else String(bytes, Charsets.UTF_8))
                }
                404 -> { miss.writeText("404"); Res.NotFound }
                else -> stale(f, binary) ?: if (code == 429 || code >= 500) Res.Offline else Res.NotFound
            }
        } catch (e: Exception) {
            stale(f, binary) ?: Res.Offline
        }
    }

    private fun stale(f: File, binary: Boolean): Res<String>? =
        if (f.exists()) Res.Ok(if (binary) f.path else f.readText(), stale = true) else null
}
