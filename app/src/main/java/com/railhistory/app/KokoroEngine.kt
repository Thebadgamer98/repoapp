package com.railhistory.app

import ai.onnxruntime.OnnxTensor
import ai.onnxruntime.OrtEnvironment
import ai.onnxruntime.OrtSession
import android.media.AudioAttributes
import android.media.AudioFormat
import android.media.AudioTrack
import android.util.JsonReader
import android.util.JsonToken
import java.io.File
import java.io.FileReader
import java.nio.ByteBuffer
import java.nio.ByteOrder
import java.util.concurrent.LinkedBlockingQueue
import java.util.concurrent.TimeUnit
import java.util.concurrent.atomic.AtomicInteger
import java.util.zip.ZipFile

/**
 * Runs Kokoro-82M (int8 ONNX) on the phone with ONNX Runtime. Needs the voice pack that
 * [KokoroDownloader] put in the app's files directory; nothing is read from assets.
 * Call [load] off the main thread (it parses the dictionaries and creates the session).
 */
class KokoroEngine(private val dir: File) {
    private var env: OrtEnvironment? = null
    private var session: OrtSession? = null
    private var g2p: KokoroG2P? = null
    private val styles = HashMap<String, FloatArray>()
    var voiceNames: List<String> = emptyList(); private set

    val loaded get() = session != null

    @Synchronized fun load() {
        if (session != null) return
        val dict = HashMap<String, String>(200_000)
        for (n in listOf("us_gold.json", "us_silver.json")) readDict(File(dir, n), dict)
        g2p = KokoroG2P { dict[it] }
        ZipFile(File(dir, "voices-v1.0.bin")).use { z ->
            voiceNames = z.entries().asSequence().map { it.name.removeSuffix(".npy") }.sorted().toList()
        }
        val e = OrtEnvironment.getEnvironment()
        val opts = OrtSession.SessionOptions().apply {
            setIntraOpNumThreads(Runtime.getRuntime().availableProcessors().coerceIn(2, 4))
        }
        session = e.createSession(File(dir, "kokoro-v1.0.int8.onnx").path, opts)
        env = e
    }

    // misaki dictionaries: word -> phonemes, or word -> {DEFAULT: phonemes, VERB: ...}. We take DEFAULT.
    private fun readDict(f: File, into: HashMap<String, String>) {
        JsonReader(FileReader(f).buffered(1 shl 16)).use { r ->
            r.beginObject()
            while (r.hasNext()) {
                val k = r.nextName()
                var v: String? = null
                when (r.peek()) {
                    JsonToken.STRING -> v = r.nextString()
                    JsonToken.BEGIN_OBJECT -> {
                        r.beginObject()
                        while (r.hasNext()) { val n = r.nextName(); if (n == "DEFAULT" && r.peek() == JsonToken.STRING) v = r.nextString() else r.skipValue() }
                        r.endObject()
                    }
                    else -> r.skipValue()
                }
                if (v != null && !into.containsKey(k)) into[k] = v
            }
            r.endObject()
        }
    }

    // voices-v1.0.bin is an .npz: a zip of "<voice>.npy", each float32 [510, 1, 256] (one style row per phoneme count).
    private fun style(voice: String): FloatArray = synchronized(styles) {
        styles.getOrPut(voice) {
            ZipFile(File(dir, "voices-v1.0.bin")).use { z ->
                val bytes = z.getInputStream(z.getEntry("$voice.npy")).readBytes()
                val hl = (bytes[8].toInt() and 0xff) or ((bytes[9].toInt() and 0xff) shl 8)
                val bb = ByteBuffer.wrap(bytes, 10 + hl, bytes.size - 10 - hl).order(ByteOrder.LITTLE_ENDIAN)
                FloatArray(bb.remaining() / 4).also { bb.asFloatBuffer().get(it) }
            }
        }
    }

    /** 24 kHz mono 16-bit samples for [text], or null if nothing in it can be spoken. */
    fun synth(text: String, voice: String, speed: Float): ShortArray? {
        val s = session ?: return null; val e = env ?: return null
        val ph = g2p?.phonemize(text) ?: return null
        val ids = ph.mapNotNull { KokoroVocab.map[it] }.take(MAX_TOKENS)
        if (ids.isEmpty()) return null
        val all = style(voice)
        val row = (ids.size.coerceAtMost(all.size / STYLE_DIM) - 1) * STYLE_DIM
        val toks = LongArray(ids.size + 2).also { for (i in ids.indices) it[i + 1] = ids[i].toLong() }
        OnnxTensor.createTensor(e, arrayOf(toks)).use { t ->
            OnnxTensor.createTensor(e, arrayOf(all.copyOfRange(row, row + STYLE_DIM))).use { st ->
                OnnxTensor.createTensor(e, floatArrayOf(speed)).use { sp ->
                    s.run(mapOf("tokens" to t, "style" to st, "speed" to sp)).use { res ->
                        val f = res[0].value as FloatArray
                        return ShortArray(f.size) { (f[it].coerceIn(-1f, 1f) * 32767f).toInt().toShort() }
                    }
                }
            }
        }
    }

    @Synchronized fun close() { session?.close(); session = null }

    companion object {
        const val SAMPLE_RATE = 24000
        private const val STYLE_DIM = 256
        private const val MAX_TOKENS = 510
        /** A short, friendly selection (id, label); only ids present in the pack are offered. */
        val featured = listOf(
            "af_heart" to "Heart (US, female)", "af_bella" to "Bella (US, female)", "af_nicole" to "Nicole (US, female)",
            "am_michael" to "Michael (US, male)", "am_fenrir" to "Fenrir (US, male)",
            "bf_emma" to "Emma (British, female)", "bm_george" to "George (British, male)", "bm_fable" to "Fable (British, male)",
        )
    }
}

/**
 * Speaks a list of paragraphs sentence by sentence. A worker synthesises one sentence ahead of the
 * one being played, so playback is gap-free when the phone is fast enough (and pauses when it isn't).
 * Kokoro reports no word timings, so callers get sentence ranges, not words.
 */
class KokoroPlayer(private val engine: KokoroEngine, private val ui: (Runnable) -> Unit) {
    private class Item(val para: Int, val range: IntRange, val pcm: ShortArray?, val endOfPara: Boolean, val last: Boolean)

    private val gen = AtomicInteger()
    private var threads: List<Thread> = emptyList()
    @Volatile private var track: AudioTrack? = null

    /** Current position, so pause/resume and speed changes continue from the same sentence. */
    @Volatile var para = 0; private set
    @Volatile var charPos = 0; private set

    fun start(
        paras: List<String>, fromPara: Int, fromChar: Int, voice: String, speed: Float,
        onSentence: (para: Int, start: Int, end: Int) -> Unit, onFinished: () -> Unit, onError: (String) -> Unit,
    ) {
        stop()
        val my = gen.incrementAndGet()
        val q = LinkedBlockingQueue<Item>(2)
        val producer = Thread {
            try {
                var p = fromPara
                while (p < paras.size && gen.get() == my) {
                    val ranges = KokoroText.pieces(paras[p]).filter { p != fromPara || it.last >= fromChar }
                    for ((k, r) in ranges.withIndex()) {
                        if (gen.get() != my) return@Thread
                        val pcm = engine.synth(paras[p].substring(r.first, r.last + 1), voice, speed)
                        val endPara = k == ranges.lastIndex
                        val lastItem = endPara && p == paras.size - 1
                        while (gen.get() == my && !q.offer(Item(p, r, pcm, endPara, lastItem), 200, TimeUnit.MILLISECONDS)) { }
                    }
                    p++
                }
            } catch (e: InterruptedException) {
            } catch (e: Throwable) { if (gen.get() == my) ui(Runnable { onError(e.message ?: e.javaClass.simpleName) }) }
        }
        val consumer = Thread {
            var tr: AudioTrack? = null
            var written = 0L
            try {
                val min = AudioTrack.getMinBufferSize(KokoroEngine.SAMPLE_RATE, AudioFormat.CHANNEL_OUT_MONO, AudioFormat.ENCODING_PCM_16BIT)
                tr = AudioTrack.Builder()
                    .setAudioAttributes(AudioAttributes.Builder().setUsage(AudioAttributes.USAGE_MEDIA).setContentType(AudioAttributes.CONTENT_TYPE_SPEECH).build())
                    .setAudioFormat(AudioFormat.Builder().setSampleRate(KokoroEngine.SAMPLE_RATE).setEncoding(AudioFormat.ENCODING_PCM_16BIT).setChannelMask(AudioFormat.CHANNEL_OUT_MONO).build())
                    .setBufferSizeInBytes(maxOf(min * 2, KokoroEngine.SAMPLE_RATE / 2 * 2))
                    .setTransferMode(AudioTrack.MODE_STREAM).build()
                track = tr; tr.play()
                while (gen.get() == my) {
                    val it = q.poll(200, TimeUnit.MILLISECONDS) ?: continue
                    para = it.para; charPos = it.range.first
                    ui(Runnable { if (gen.get() == my) onSentence(it.para, it.range.first, it.range.last + 1) })
                    it.pcm?.let { pcm -> tr.write(pcm, 0, pcm.size); written += pcm.size } // blocks while the buffer is full
                    val gap = ShortArray(KokoroEngine.SAMPLE_RATE * (if (it.endOfPara) 320 else 140) / 1000)
                    tr.write(gap, 0, gap.size); written += gap.size
                    if (it.last) {
                        // let the buffered tail play out before reporting we are done
                        var waited = 0
                        while (gen.get() == my && tr.playbackHeadPosition < written && waited < 4000) { Thread.sleep(50); waited += 50 }
                        if (gen.get() == my) ui(Runnable { onFinished() })
                        break
                    }
                }
            } catch (e: InterruptedException) {
            } catch (e: Throwable) { if (gen.get() == my) ui(Runnable { onError(e.message ?: e.javaClass.simpleName) }) }
            finally { runCatching { tr?.pause(); tr?.flush(); tr?.release() }; if (track === tr) track = null }
        }
        threads = listOf(producer, consumer)
        producer.start(); consumer.start()
    }

    fun stop() {
        gen.incrementAndGet()
        runCatching { track?.pause(); track?.flush() } // unblocks a pending write()
        threads.forEach { it.interrupt() }
        threads = emptyList()
    }
}
