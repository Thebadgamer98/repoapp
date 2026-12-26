package com.railhistory.app

import android.content.Context
import android.media.MediaCodec
import android.media.MediaCodecInfo
import android.media.MediaFormat
import android.media.MediaMuxer
import android.security.keystore.KeyGenParameterSpec
import android.security.keystore.KeyProperties
import android.util.Base64
import org.json.JSONArray
import org.json.JSONObject
import java.io.File
import java.io.FileOutputStream
import java.io.IOException
import java.io.InputStream
import java.net.HttpURLConnection
import java.net.URL
import java.security.KeyStore
import java.security.MessageDigest
import java.util.concurrent.Callable
import java.util.concurrent.Executors
import javax.crypto.Cipher
import javax.crypto.KeyGenerator
import javax.crypto.SecretKey
import javax.crypto.spec.GCMParameterSpec

/** Small secrets (Google key, routine token) encrypted with an Android Keystore key. The prefs file is excluded from backups. */
object Secrets {
    private const val ALIAS = "rh_podcast_secrets"
    private const val FILE = "podcast_secrets"

    private fun key(): SecretKey {
        val ks = KeyStore.getInstance("AndroidKeyStore").apply { load(null) }
        (ks.getKey(ALIAS, null) as? SecretKey)?.let { return it }
        val g = KeyGenerator.getInstance(KeyProperties.KEY_ALGORITHM_AES, "AndroidKeyStore")
        g.init(KeyGenParameterSpec.Builder(ALIAS, KeyProperties.PURPOSE_ENCRYPT or KeyProperties.PURPOSE_DECRYPT)
            .setBlockModes(KeyProperties.BLOCK_MODE_GCM).setEncryptionPaddings(KeyProperties.ENCRYPTION_PADDING_NONE).build())
        return g.generateKey()
    }

    fun put(ctx: Context, name: String, value: String?) {
        val p = ctx.applicationContext.getSharedPreferences(FILE, Context.MODE_PRIVATE)
        if (value.isNullOrBlank()) { p.edit().remove(name).apply(); return }
        val c = Cipher.getInstance("AES/GCM/NoPadding"); c.init(Cipher.ENCRYPT_MODE, key())
        val ct = c.doFinal(value.trim().toByteArray())
        p.edit().putString(name, Base64.encodeToString(c.iv + ct, Base64.NO_WRAP)).apply()
    }

    fun get(ctx: Context, name: String): String? {
        val raw = ctx.applicationContext.getSharedPreferences(FILE, Context.MODE_PRIVATE).getString(name, null) ?: return null
        return runCatching {
            val b = Base64.decode(raw, Base64.NO_WRAP)
            val c = Cipher.getInstance("AES/GCM/NoPadding")
            c.init(Cipher.DECRYPT_MODE, key(), GCMParameterSpec(128, b, 0, 12))
            String(c.doFinal(b, 12, b.size - 12))
        }.getOrNull()
    }
}

data class PLine(val spk: Char, val text: String)
data class PScript(val title: String?, val lines: List<PLine>, val request: String?)

/** Episodes on the phone: script, audio and details per article id, under files/podcasts. */
object Podcast {
    const val RATE = 24000
    const val PREFIX = "en-GB-Chirp3-HD-"
    val FEMALE = listOf("Achernar", "Aoede", "Autonoe", "Callirrhoe", "Despina", "Erinome", "Gacrux", "Kore", "Laomedeia", "Leda", "Pulcherrima", "Sulafat", "Vindemiatrix", "Zephyr")
    val MALE = listOf("Achird", "Algenib", "Algieba", "Alnilam", "Charon", "Enceladus", "Fenrir", "Iapetus", "Orus", "Puck", "Rasalgethi", "Sadachbia", "Sadaltager", "Schedar", "Umbriel", "Zubenelgenubi")
    val VOICES: List<String> = FEMALE.map { "$it (woman)" } + MALE.map { "$it (man)" }
    const val DEFAULT_E = "Leda"; const val DEFAULT_G = "Enceladus"

    fun dir(ctx: Context) = File(ctx.applicationContext.filesDir, "podcasts").apply { mkdirs() }
    fun audio(ctx: Context, id: String) = File(dir(ctx), "$id.m4a")
    fun scriptFile(ctx: Context, id: String) = File(dir(ctx), "$id.script.json")
    private fun metaFile(ctx: Context, id: String) = File(dir(ctx), "$id.json")
    fun exists(ctx: Context, id: String) = audio(ctx, id).length() > 0 && metaFile(ctx, id).exists()
    fun meta(ctx: Context, id: String): JSONObject? = runCatching { JSONObject(metaFile(ctx, id).readText()) }.getOrNull()
    fun title(ctx: Context, id: String): String? = meta(ctx, id)?.optString("title")?.takeIf { it.isNotBlank() }
    fun delete(ctx: Context, id: String) { audio(ctx, id).delete(); metaFile(ctx, id).delete(); scriptFile(ctx, id).delete(); ListenQueue.remove(ctx, id) }
    /** Ids of finished episodes, newest first. */
    fun episodes(ctx: Context): List<String> =
        (dir(ctx).listFiles { f -> f.name.endsWith(".m4a") } ?: emptyArray()).map { it.name.removeSuffix(".m4a") }.filter { exists(ctx, it) }
            .sortedByDescending { meta(ctx, it)?.optString("created") ?: "" }

    fun fmtTime(secs: Int) = "%d:%02d".format(secs / 60, secs % 60)

    /** Reads a script in either shape: Voice Studio JSON (sections of ["E"|"G", text]) or "A:" / "B:" (also Emma: / George:) text lines. */
    fun parseScript(raw: String): PScript {
        val t = raw.trim()
        val out = ArrayList<PLine>(); var title: String? = null; var req: String? = null
        fun spk(s: String): Char? = when (s.trim().uppercase()) { "E", "A", "EMMA", "H1" -> 'E'; "G", "B", "GEORGE", "H2" -> 'G'; else -> null }
        if (t.startsWith("{")) {
            val j = JSONObject(t)
            title = j.optString("title").ifBlank { null }; req = j.optString("request").ifBlank { null }
            val secs = j.optJSONArray("sections") ?: JSONArray()
            for (i in 0 until secs.length()) {
                val ls = secs.getJSONObject(i).optJSONArray("lines") ?: continue
                for (k in 0 until ls.length()) {
                    val l = ls.getJSONArray(k)
                    val s = spk(l.getString(0)) ?: throw IOException("Section ${i + 1}, line ${k + 1}: speaker must be E or G")
                    val x = l.getString(1).trim(); if (x.isNotEmpty()) out.add(PLine(s, x))
                }
            }
        } else {
            val re = Regex("""^\s*(A|B|E|G|Emma|George)\s*:\s*(.+)$""", RegexOption.IGNORE_CASE)
            for (line in t.lines()) {
                val m = re.find(line)
                if (m != null) out.add(PLine(spk(m.groupValues[1])!!, m.groupValues[2].trim()))
                else if (title == null && line.startsWith("title:", true)) title = line.substringAfter(':').trim().trim('"')
            }
        }
        if (out.isEmpty()) throw IOException("No spoken lines found. Start each line with Emma: or George: (or A: / B:).")
        return PScript(title, out, req)
    }

    fun saveScript(ctx: Context, id: String, s: PScript) {
        val a = JSONArray(); s.lines.forEach { a.put(JSONArray().put(it.spk.toString()).put(it.text)) }
        scriptFile(ctx, id).writeText(JSONObject().put("title", s.title ?: "").put("sections", JSONArray().put(JSONObject().put("lines", a))).toString())
    }
    fun loadScript(ctx: Context, id: String): PScript? = runCatching { parseScript(scriptFile(ctx, id).readText()) }.getOrNull()
}

/** Voices a script with Google Cloud Text-to-Speech (Chirp 3 HD) and packs it into one AAC file. */
object PodcastRender {
    private const val ENDPOINT = "https://texttospeech.googleapis.com/v1"

    class Cancelled : Exception("Cancelled")
    /** Trying again will not help (bad key, API switched off, script too long). */
    class Fatal(m: String) : IOException(m)

    /** Checks the key and returns how many British Chirp 3 HD voices it can use. */
    fun testKey(key: String): Int {
        val c = URL("$ENDPOINT/voices?languageCode=en-GB").openConnection() as HttpURLConnection
        c.setRequestProperty("X-Goog-Api-Key", key); c.connectTimeout = 15000; c.readTimeout = 20000
        try {
            val code = c.responseCode
            val body = (if (code in 200..299) c.inputStream else c.errorStream)?.bufferedReader()?.use { it.readText() } ?: ""
            if (code !in 200..299) throw IOException("Google said HTTP $code: ${body.take(300)}")
            val v = JSONObject(body).optJSONArray("voices") ?: JSONArray()
            return (0 until v.length()).count { v.getJSONObject(it).optString("name").contains("Chirp3-HD") }
        } finally { c.disconnect() }
    }

    private fun pcmOf(wav: ByteArray): ByteArray {
        var i = 12
        while (i + 8 <= wav.size) {
            val id = String(wav, i, 4, Charsets.US_ASCII)
            var sz = (wav[i + 4].toInt() and 255) or ((wav[i + 5].toInt() and 255) shl 8) or ((wav[i + 6].toInt() and 255) shl 16) or ((wav[i + 7].toInt() and 255) shl 24)
            if (id == "data") { sz = minOf(sz, wav.size - i - 8).coerceAtLeast(0); return wav.copyOfRange(i + 8, i + 8 + (sz and 1.inv())) }
            i += 8 + sz + (sz and 1)
        }
        throw IOException("No audio data in Google's reply")
    }

    private fun request(key: String, voice: String, text: String, rate: Double): ByteArray {
        var last: Exception? = null
        for (attempt in 1..4) {
            val c = URL("$ENDPOINT/text:synthesize").openConnection() as HttpURLConnection
            try {
                c.requestMethod = "POST"; c.doOutput = true; c.connectTimeout = 15000; c.readTimeout = 40000
                c.setRequestProperty("Content-Type", "application/json; charset=utf-8"); c.setRequestProperty("X-Goog-Api-Key", key)
                val body = JSONObject().put("input", JSONObject().put("text", text))
                    .put("voice", JSONObject().put("languageCode", "en-GB").put("name", voice))
                    .put("audioConfig", JSONObject().put("audioEncoding", "LINEAR16").put("sampleRateHertz", Podcast.RATE).put("speakingRate", rate))
                c.outputStream.use { it.write(body.toString().toByteArray()) }
                val code = c.responseCode
                if (code == 200) {
                    val j = JSONObject(c.inputStream.bufferedReader().use { it.readText() })
                    return pcmOf(Base64.decode(j.getString("audioContent"), Base64.DEFAULT))
                }
                val err = c.errorStream?.bufferedReader()?.use { it.readText() } ?: ""
                if (code < 500 && code != 429) throw Fatal("Google said HTTP $code: ${err.take(300)}")
                last = IOException("Google said HTTP $code")
            } catch (e: Fatal) { throw e
            } catch (e: IOException) { last = e
            } finally { c.disconnect() }
            Thread.sleep(2000L * attempt)
        }
        throw last ?: IOException("Could not reach Google")
    }

    /** Sentences packed into pieces under Google's 5000-byte limit. */
    private fun pieces(text: String, max: Int = 4000): List<String> {
        if (text.toByteArray().size <= max) return listOf(text)
        val out = ArrayList<String>(); val sb = StringBuilder()
        for (s in text.split(Regex("(?<=[.!?])\\s+"))) {
            if (sb.isNotEmpty() && (sb.length + s.length) * 2 > max) { out.add(sb.toString().trim()); sb.setLength(0) }
            sb.append(s).append(' ')
        }
        if (sb.isNotBlank()) out.add(sb.toString().trim())
        return out
    }

    /** One line, voiced and kept in the cache, so a failed run picks up where it stopped. */
    private fun lineFile(ctx: Context, key: String, voice: String, text: String, rate: Double): File {
        val dir = File(ctx.cacheDir, "tts").apply { mkdirs() }
        val h = MessageDigest.getInstance("SHA-1").digest("$voice|$rate|$text".toByteArray()).joinToString("") { "%02x".format(it) }
        val f = File(dir, "$h.pcm")
        if (f.length() > 0) return f
        val tmp = File(dir, "$h.tmp")
        FileOutputStream(tmp).use { o -> pieces(text).forEach { o.write(request(key, voice, it, rate)) } }
        tmp.renameTo(f); return f
    }

    /** Makes the episode for [id]. [onProgress] gets (done, total, stage text). Returns the finished file. */
    fun render(ctx: Context, id: String, title: String, script: PScript, voiceE: String, voiceG: String,
               onProgress: (Int, Int, String) -> Unit, cancelled: () -> Boolean): File {
        val key = Secrets.get(ctx, "google") ?: throw Fatal("Add your Google key under Setup first.")
        if (script.lines.sumOf { it.text.length } > 60_000) throw Fatal("This script is over 60,000 characters. Shorten it first.")
        val lines = script.lines
        val pool = Executors.newFixedThreadPool(3)
        val mix = File(ctx.cacheDir, "mix-$id.pcm")
        try {
            val futures = lines.map { l -> pool.submit(Callable { if (cancelled()) throw Cancelled(); lineFile(ctx, key, if (l.spk == 'E') voiceE else voiceG, l.text, 1.0) }) }
            val spans = JSONArray(); var at = 0L; val used = ArrayList<File>()
            FileOutputStream(mix).use { out ->
                fun silence(sec: Double) { out.write(ByteArray(((sec * Podcast.RATE).toInt()) * 2)); at += (sec * Podcast.RATE).toLong() * 2 }
                silence(0.8)
                var prev: Char? = null
                futures.forEachIndexed { i, f ->
                    val pcm = try { f.get() } catch (e: java.util.concurrent.ExecutionException) { throw (e.cause as? Exception) ?: e }
                    if (cancelled()) throw Cancelled()
                    if (prev != null) silence(if (prev == lines[i].spk) 0.28 else 0.42)
                    val start = at.toDouble() / 2 / Podcast.RATE
                    used.add(pcm)
                    pcm.inputStream().use { it.copyTo(out) }; at += pcm.length()
                    spans.put(JSONArray().put(start).put(at.toDouble() / 2 / Podcast.RATE).put(lines[i].spk.toString()))
                    prev = lines[i].spk
                    onProgress(i + 1, lines.size, "Voiced ${i + 1} of ${lines.size} lines")
                }
                silence(1.5)
            }
            onProgress(lines.size, lines.size, "Packing the audio…")
            val secs = at / 2.0 / Podcast.RATE
            val tmp = File(Podcast.dir(ctx), "$id.m4a.tmp")
            encodeAac(mix, tmp, cancelled)
            val dest = Podcast.audio(ctx, id); dest.delete(); tmp.renameTo(dest)
            File(Podcast.dir(ctx), "$id.json").writeText(JSONObject().put("id", id).put("title", title).put("secs", secs.toInt())
                .put("created", java.time.Instant.now().toString()).put("voices", voiceE.removePrefix(Podcast.PREFIX) + " & " + voiceG.removePrefix(Podcast.PREFIX))
                .put("lines", lines.size).put("spans", spans).toString())
            used.forEach { it.delete() } // about 3 MB a minute, only needed until the episode exists
            return dest
        } finally { pool.shutdownNow(); mix.delete() }
    }

    /** 16-bit mono PCM file -> AAC-LC in an .m4a, using the phone's own encoder. */
    fun encodeAac(pcm: File, out: File, cancelled: () -> Boolean = { false }) {
        val fmt = MediaFormat.createAudioFormat(MediaFormat.MIMETYPE_AUDIO_AAC, Podcast.RATE, 1).apply {
            setInteger(MediaFormat.KEY_AAC_PROFILE, MediaCodecInfo.CodecProfileLevel.AACObjectLC)
            setInteger(MediaFormat.KEY_BIT_RATE, 64000)
            setInteger(MediaFormat.KEY_MAX_INPUT_SIZE, 16384)
        }
        val codec = MediaCodec.createEncoderByType(MediaFormat.MIMETYPE_AUDIO_AAC)
        codec.configure(fmt, null, null, MediaCodec.CONFIGURE_FLAG_ENCODE); codec.start()
        out.delete()
        val mux = MediaMuxer(out.path, MediaMuxer.OutputFormat.MUXER_OUTPUT_MPEG_4)
        var track = -1; var started = false
        val info = MediaCodec.BufferInfo()
        var inDone = false; var outDone = false; var bytes = 0L
        try {
            pcm.inputStream().buffered(1 shl 16).use { src ->
                while (!outDone) {
                    if (cancelled()) throw Cancelled()
                    if (!inDone) {
                        val ix = codec.dequeueInputBuffer(10000)
                        if (ix >= 0) {
                            val buf = codec.getInputBuffer(ix)!!; buf.clear()
                            val tmp = ByteArray(minOf(buf.capacity(), 8192) and 1.inv())
                            val n = readFully(src, tmp)
                            val pts = bytes / 2 * 1_000_000L / Podcast.RATE
                            if (n <= 0) { codec.queueInputBuffer(ix, 0, 0, pts, MediaCodec.BUFFER_FLAG_END_OF_STREAM); inDone = true }
                            else { buf.put(tmp, 0, n); codec.queueInputBuffer(ix, 0, n, pts, 0); bytes += n }
                        }
                    }
                    var ox = codec.dequeueOutputBuffer(info, 10000)
                    while (ox != MediaCodec.INFO_TRY_AGAIN_LATER) {
                        if (ox == MediaCodec.INFO_OUTPUT_FORMAT_CHANGED) { track = mux.addTrack(codec.outputFormat); mux.start(); started = true }
                        else if (ox >= 0) {
                            val ob = codec.getOutputBuffer(ox)!!
                            if (info.flags and MediaCodec.BUFFER_FLAG_CODEC_CONFIG != 0) info.size = 0
                            if (info.size > 0 && started) { ob.position(info.offset); ob.limit(info.offset + info.size); mux.writeSampleData(track, ob, info) }
                            codec.releaseOutputBuffer(ox, false)
                            if (info.flags and MediaCodec.BUFFER_FLAG_END_OF_STREAM != 0) { outDone = true; break }
                        }
                        ox = codec.dequeueOutputBuffer(info, 0)
                    }
                }
            }
        } finally {
            runCatching { codec.stop() }; codec.release()
            if (started) runCatching { mux.stop() }; runCatching { mux.release() }
        }
    }

    private fun readFully(s: InputStream, b: ByteArray): Int {
        var n = 0
        while (n < b.size) { val r = s.read(b, n, b.size - n); if (r < 0) break; n += r }
        return n and 1.inv()
    }
}
