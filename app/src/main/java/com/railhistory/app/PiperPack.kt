package com.railhistory.app

import org.apache.commons.compress.archivers.tar.TarArchiveInputStream
import org.apache.commons.compress.compressors.bzip2.BZip2CompressorInputStream
import java.io.File
import java.io.IOException

/** One downloadable Piper voice (a sherpa-onnx "vits-piper" package, each ~67 MB including shared pronunciation data). */
data class PiperVoice(val id: String, val label: String, val archive: PackFile, val license: String)

/**
 * British Piper voices, in the order they are offered. Files come from the k2-fsa/sherpa-onnx "tts-models"
 * GitHub release and are checked against the SHA-256 values pinned here. The same archive holds the
 * espeak-ng pronunciation data, which is unpacked once and shared by every voice.
 */
object PiperPack {
    private const val REL = "https://github.com/k2-fsa/sherpa-onnx/releases/download/tts-models"
    private fun v(id: String, label: String, sha: String, size: Long, license: String) =
        PiperVoice(id, label, PackFile("vits-piper-en_GB-$id.tar.bz2", "$REL/vits-piper-en_GB-$id.tar.bz2", sha, size), license)

    val voices = listOf(
        v("alba-medium", "Alba (British, female, Scottish-tinged)", "fcd45962906933eec4431d3688f7d74aaac8713c87c6717f91fd3b23463aa1a1", 67_212_349L, "CC BY 4.0 (University of Edinburgh)"),
        v("jenny_dioco-medium", "Jenny (British, female)", "a0888024569bafbefc05a4b48ddf8419d8dbbf3205f4af37cf7c6f1a87cc20c5", 67_225_842L, "Jenny dataset licence (Dioco)"),
        v("cori-medium", "Cori (British, female)", "49c9a5361bbdd95d7ca9687c4de11e5908481f65e7c7c368960df79949fdac2b", 67_257_412L, "Public domain (LibriVox)"),
        v("southern_english_female-medium", "Southern English (British, female)", "cea2dcbe8a8e2a44a4bab6824e10dc38fcd5cf84458e8b3f3e5be1c5fb804512", 80_275_090L, "See voice source"),
    )
    fun byId(id: String) = voices.firstOrNull { it.id == id }
}

/** Where Piper voices live on disk and how an archive becomes a usable voice folder. */
class PiperStore(private val root: File) {
    private val espeak get() = File(root, "espeak-ng-data")
    fun voiceDir(v: PiperVoice) = File(root, v.id)
    fun modelFile(v: PiperVoice) = File(voiceDir(v), "model.onnx")
    fun tokensFile(v: PiperVoice) = File(voiceDir(v), "tokens.txt")
    fun espeakDir() = espeak
    fun isInstalled(v: PiperVoice) = File(voiceDir(v), ".done").isFile && File(root, ".espeak-done").isFile
    fun installedIds() = PiperPack.voices.filter { isInstalled(it) }.map { it.id }

    /** Downloads (resumable, hash-checked) then unpacks. [progress] gets bytes done / total of the download. */
    fun install(v: PiperVoice, downloader: (File, PackFile) -> KokoroDownloader, progress: (Long, Long) -> Unit): DownloadResult {
        val dl = File(root, "dl-${v.id}")
        val d = downloader(dl, v.archive)
        val r = d.download(progress)
        if (r != DownloadResult.Ready) return r
        log("downloaded ${v.id}, unpacking")
        val t0 = System.currentTimeMillis()
        return try { unpack(v, File(dl, v.archive.name)); dl.deleteRecursively(); log("unpacked in ${System.currentTimeMillis() - t0} ms"); DownloadResult.Ready }
        catch (e: IOException) { DownloadResult.Failed("Couldn't unpack ${v.label}: ${e.message}") }
    }

    // android.util.Log isn't available in plain JVM unit tests.
    private fun log(m: String) { runCatching { android.util.Log.i("RHPiper", m) } }

    fun remove(v: PiperVoice) { voiceDir(v).deleteRecursively() }
    fun removeAll() { root.deleteRecursively() }

    private fun unpack(v: PiperVoice, archive: File) {
        val stage = File(root, "stage-${v.id}"); stage.deleteRecursively(); stage.mkdirs()
        val needEspeak = !File(root, ".espeak-done").isFile
        val espStage = File(root, "stage-espeak"); if (needEspeak) { espStage.deleteRecursively(); espStage.mkdirs() }
        TarArchiveInputStream(BZip2CompressorInputStream(archive.inputStream().buffered(1 shl 16))).use { tar ->
            while (true) {
                val e = tar.nextEntry ?: break
                if (e.isDirectory) continue
                val rel = e.name.substringAfter('/', "")           // drop the leading "vits-piper-…/"
                val dest = when {
                    rel.startsWith("espeak-ng-data/") -> if (needEspeak) File(espStage, rel.removePrefix("espeak-ng-data/")) else null
                    rel.endsWith(".onnx") -> File(stage, "model.onnx")
                    rel == "tokens.txt" -> File(stage, "tokens.txt")
                    else -> null
                } ?: continue
                val base = if (dest.path.startsWith(espStage.path)) espStage else stage
                if (!dest.canonicalPath.startsWith(base.canonicalPath + File.separator)) throw IOException("unsafe path in archive")
                dest.parentFile?.mkdirs()
                dest.outputStream().use { out -> tar.copyTo(out) }
            }
        }
        if (!File(stage, "model.onnx").isFile || !File(stage, "tokens.txt").isFile) throw IOException("archive is missing model files")
        if (needEspeak) {
            if (!File(espStage, "phontab").isFile) throw IOException("archive is missing pronunciation data")
            espeak.deleteRecursively(); espStage.renameTo(espeak); File(root, ".espeak-done").writeText("ok")
        }
        File(stage, ".done").writeText("ok")
        voiceDir(v).deleteRecursively(); stage.renameTo(voiceDir(v))
    }
}
