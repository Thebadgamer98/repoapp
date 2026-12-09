package com.railhistory.app

import java.io.File
import java.io.IOException
import java.io.InputStream
import java.net.HttpURLConnection
import java.net.URL
import java.security.MessageDigest

/** One file of the on-device Kokoro voice pack: where to get it and exactly what it must hash to. */
data class PackFile(val name: String, val url: String, val sha256: String, val size: Long)

/**
 * The Kokoro-82M (v1.0, int8-quantised ONNX) voice pack. Nothing here is bundled in the APK or
 * assets: the files are fetched once into the app's private files directory and checked against
 * the SHA-256 values pinned below.
 *
 *  - kokoro-v1.0.int8.onnx / voices-v1.0.bin: the model and its voice styles, from the
 *    kokoro-onnx project's "model-files-v1.0" GitHub release (repackaged from hexgrad/Kokoro-82M, Apache-2.0).
 *  - us_gold.json / us_silver.json: hexgrad/misaki's American English pronunciation dictionaries
 *    (pinned to a commit) used to turn article text into the phonemes the model expects.
 */
object KokoroPack {
    private const val MODEL_REL = "https://github.com/thewh1teagle/kokoro-onnx/releases/download/model-files-v1.0"
    private const val MISAKI = "https://raw.githubusercontent.com/hexgrad/misaki/fba1236595f2d2bf21d414ba6e57d25256afada3/misaki/data"

    val files = listOf(
        PackFile("kokoro-v1.0.int8.onnx", "$MODEL_REL/kokoro-v1.0.int8.onnx",
            "6e742170d309016e5891a994e1ce1559c702a2ccd0075e67ef7157974f6406cb", 92_361_271L),
        PackFile("voices-v1.0.bin", "$MODEL_REL/voices-v1.0.bin",
            "bca610b8308e8d99f32e6fe4197e7ec01679264efed0cac9140fe9c29f1fbf7d", 28_214_398L),
        PackFile("us_gold.json", "$MISAKI/us_gold.json", "dc414872a49a28ae6c141463d502fd945f3b2fde040484fdc47d00cc4612686f", 3_000_469L),
        PackFile("us_silver.json", "$MISAKI/us_silver.json", "de8f67be911bb6c659187b4a65fd966b6a30e56350e0f790d763210b053ac475", 3_099_517L),
    )
    val totalBytes get() = files.sumOf { it.size }

    /** Optional extra: misaki's British dictionaries, so the British voices (bf_*, bm_*) get British pronunciation. */
    val britishFiles = listOf(
        PackFile("gb_gold.json", "$MISAKI/gb_gold.json", "29e62f4b60261c88f7f3c2c7811ca3825978948090b72d2b27d565b729282f71", 2_838_552L),
        PackFile("gb_silver.json", "$MISAKI/gb_silver.json", "48131e2d92ccc41655f4543e87e0f938e71463eb5a54be7f0693bb712ebb6bce", 3_663_898L),
    )
    val britishBytes get() = britishFiles.sumOf { it.size }
}

sealed class DownloadResult {
    object Ready : DownloadResult()
    object Cancelled : DownloadResult()
    data class Failed(val message: String, val canRetry: Boolean = true) : DownloadResult()
}

/**
 * Downloads the files into [dir], each to "<name>.part" first and renamed only once the SHA-256
 * matches. Re-running resumes a partial file (HTTP Range), skips files that are already present
 * and verified, and deletes and reports any file whose checksum is wrong. Pure JVM, so it is unit tested.
 */
class KokoroDownloader(private val dir: File, private val files: List<PackFile>) {
    @Volatile private var cancelled = false
    fun cancel() { cancelled = true }

    /** True when every file is present and verified (no network, cheap after the first check). */
    fun isReady(): Boolean = files.all { verified(it) }

    /** Cheap check (sizes only, no hashing) for menus; [isReady] is the real one. */
    fun looksPresent(): Boolean = files.all { File(dir, it.name).let { f -> f.isFile && f.length() == it.size } }

    /** Deletes the whole pack (and any partial downloads). */
    fun remove() { dir.listFiles()?.forEach { it.delete() } }

    private fun marker(f: PackFile) = File(dir, f.name + ".ok")

    // A file counts as verified if it has the right size and either a marker written after a
    // full SHA-256 check for this exact size+mtime, or it hashes correctly right now.
    private fun verified(p: PackFile): Boolean {
        val f = File(dir, p.name)
        if (!f.isFile || f.length() != p.size) return false
        val stamp = "${p.sha256}:${f.length()}:${f.lastModified()}"
        val m = marker(p)
        if (m.isFile && runCatching { m.readText() }.getOrNull() == stamp) return true
        if (sha256(f.inputStream()) != p.sha256) return false
        runCatching { m.writeText(stamp) }
        return true
    }

    /** [progress] gets (bytes done, total bytes) over the whole pack, including already present files. */
    fun download(progress: (Long, Long) -> Unit): DownloadResult {
        cancelled = false
        if (!dir.isDirectory && !dir.mkdirs()) return DownloadResult.Failed("Can't create ${dir.path}", false)
        val total = files.sumOf { it.size }
        var done = 0L
        for (p in files) {
            if (cancelled) return DownloadResult.Cancelled
            if (verified(p)) { done += p.size; progress(done, total); continue }
            val r = fetch(p) { n -> progress(done + n, total) }
            if (r != null) return r
            done += p.size
            progress(done, total)
        }
        return DownloadResult.Ready
    }

    private fun fetch(p: PackFile, onBytes: (Long) -> Unit): DownloadResult? {
        val dest = File(dir, p.name); val part = File(dir, p.name + ".part")
        dest.delete(); marker(p).delete()
        try {
            var have = if (part.isFile) part.length() else 0L
            if (have > p.size) { part.delete(); have = 0 }
            if (have < p.size) {
                val conn = open(p.url, have)
                try {
                    val code = conn.responseCode
                    if (code == 416) { part.delete(); have = 0; return fetch(p, onBytes) }
                    if (code != 200 && code != 206) return DownloadResult.Failed("Server said HTTP $code for ${p.name}")
                    val append = code == 206 && have > 0
                    if (!append) have = 0
                    conn.inputStream.use { ins ->
                        java.io.FileOutputStream(part, append).use { out ->
                            val buf = ByteArray(64 * 1024); var n = have; onBytes(n)
                            while (true) {
                                if (cancelled) return DownloadResult.Cancelled
                                val r = ins.read(buf); if (r < 0) break
                                out.write(buf, 0, r); n += r; onBytes(n)
                            }
                        }
                    }
                } finally { conn.disconnect() }
            }
            if (part.length() != p.size) return DownloadResult.Failed("${p.name} came down incomplete (${part.length()} of ${p.size} bytes). Tap to retry; it will resume.")
            if (sha256(part.inputStream()) != p.sha256) {
                part.delete()
                return DownloadResult.Failed("Checksum mismatch for ${p.name}; the file was deleted and not used.", true)
            }
            if (!part.renameTo(dest)) return DownloadResult.Failed("Couldn't move ${p.name} into place", false)
            runCatching { marker(p).writeText("${p.sha256}:${dest.length()}:${dest.lastModified()}") }
            return null
        } catch (e: IOException) {
            return DownloadResult.Failed("Download interrupted (${e.message ?: e.javaClass.simpleName}). Tap to retry; it will resume.")
        }
    }

    // Follows redirects by hand (GitHub hands release files to another host) so Range survives them.
    private fun open(url: String, from: Long): HttpURLConnection {
        var u = url
        repeat(6) {
            val c = URL(u).openConnection() as HttpURLConnection
            c.instanceFollowRedirects = false
            c.connectTimeout = 15_000; c.readTimeout = 30_000
            c.setRequestProperty("User-Agent", "RailwayHistory-app")
            if (from > 0) c.setRequestProperty("Range", "bytes=$from-")
            val code = c.responseCode
            if (code in 301..303 || code == 307 || code == 308) {
                u = URL(URL(u), c.getHeaderField("Location") ?: throw IOException("Redirect without Location")).toString()
                c.disconnect()
            } else return c
        }
        throw IOException("Too many redirects")
    }

    companion object {
        fun sha256(ins: InputStream): String {
            val md = MessageDigest.getInstance("SHA-256")
            ins.use { s -> val b = ByteArray(256 * 1024); while (true) { val r = s.read(b); if (r < 0) break; md.update(b, 0, r) } }
            return md.digest().joinToString("") { "%02x".format(it) }
        }
    }
}
