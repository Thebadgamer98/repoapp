package com.railhistory.app

import ai.onnxruntime.OnnxTensor
import ai.onnxruntime.OrtEnvironment
import ai.onnxruntime.OrtSession
import android.media.AudioAttributes
import android.media.AudioFormat
import android.media.AudioTrack
import android.util.Log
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
class KokoroEngine(private val dir: File, private val ctx: android.content.Context? = null) : TtsBackend {
    override val sampleRate get() = SAMPLE_RATE
    /** "cpu" or "nnapi": what the session actually runs on (see [chooseAccel]). */
    @Volatile var accel = "cpu"; private set
    private val aprefs get() = ctx?.getSharedPreferences("kokoro_accel", android.content.Context.MODE_PRIVATE)
    private var env: OrtEnvironment? = null
    private var session: OrtSession? = null
    private var g2p: KokoroG2P? = null
    @Volatile private var g2pGb: KokoroG2P? = null
    private val styles = HashMap<String, FloatArray>()
    var voiceNames: List<String> = emptyList(); private set

    val loaded get() = session != null

    @Synchronized fun load() {
        if (session != null) return
        val dict = HashMap<String, String>(200_000)
        for (n in listOf("us_gold.json", "us_silver.json")) readDict(File(dir, n), dict)
        g2p = KokoroG2P { dict[it] }
        loadBritish()
        ZipFile(File(dir, "voices-v1.0.bin")).use { z ->
            voiceNames = z.entries().asSequence().map { it.name.removeSuffix(".npy") }.sorted().toList()
        }
        val e = OrtEnvironment.getEnvironment()
        env = e
        val model = File(dir, "kokoro-v1.0.int8.onnx").path
        val first = voiceNames.firstOrNull { it == "af_heart" } ?: voiceNames.first()
        val ap = aprefs
        // A native crash while trying the accelerator leaves "trying" set; the next launch then pins CPU for good.
        if (ap != null && ap.getBoolean("trying", false)) { ap.edit().putString("choice", "cpu").putBoolean("trying", false).commit(); Log.w("RHKokoro", "accelerator crashed last time; using CPU") }
        val choice = ap?.getString("choice", null)
        if (choice == "nnapi" && ap != null) {
            ap.edit().putBoolean("trying", true).commit()
            val ok = runCatching { newSession(e, model, true) }.getOrNull()
            if (ok != null) { session = ok; accel = "nnapi" } else { ap.edit().putString("choice", "cpu").commit(); session = newSession(e, model, false) }
            ap.edit().putBoolean("trying", false).commit()
        } else session = newSession(e, model, false)
        // Warm-up: the first run pays one-off allocation/kernel-selection costs; do it here, not on the first paragraph.
        val t0 = System.currentTimeMillis()
        runCatching { style(first); synth("Hello there.", first, 1f) }
        Log.i("RHKokoro", "warm-up synth ${System.currentTimeMillis() - t0} ms on $accel")
        if (ap != null && choice == null && accel == "cpu") chooseAccel(e, model, first, ap)
    }

    private fun newSession(e: OrtEnvironment, model: String, nnapi: Boolean): OrtSession {
        val opts = OrtSession.SessionOptions().apply {
            setIntraOpNumThreads(Runtime.getRuntime().availableProcessors().coerceIn(2, 4))
            if (nnapi) addNnapi(java.util.EnumSet.of(ai.onnxruntime.providers.NNAPIFlags.USE_FP16))
        }
        return e.createSession(model, opts)
    }

    private fun timeSynth(voice: String): Pair<Long, ShortArray?> {
        val text = "The Stockton and Darlington Railway opened in 1825."
        synth(text, voice, 1f) // warm
        val t = System.currentTimeMillis(); val pcm = synth(text, voice, 1f)
        return (System.currentTimeMillis() - t) to pcm
    }

    /**
     * Once per install, in the background so playback never waits on it: try the phone's neural-network accelerator
     * (NNAPI, which can use the GPU/NPU) on a separate session and switch to it only if it is clearly faster and
     * gives sane audio. Failures and hangs leave the CPU session in use; a crash is caught on the next launch.
     */
    private fun chooseAccel(e: OrtEnvironment, model: String, voice: String, ap: android.content.SharedPreferences) {
        val emulator = android.os.Build.FINGERPRINT.contains("generic") || android.os.Build.HARDWARE.contains("ranchu") || android.os.Build.HARDWARE.contains("goldfish")
        if (android.os.Build.VERSION.SDK_INT < 27 || emulator) { ap.edit().putString("choice", "cpu").apply(); Log.i("RHKokoro", "accel: skipped (emulator or old Android)"); return }
        val (cpuMs, cpuPcm) = timeSynth(voice)
        ap.edit().putBoolean("trying", true).commit()
        Thread {
            var pick = "cpu"
            try {
                val nn = newSession(e, model, true)
                val text = "The Stockton and Darlington Railway opened in 1825."
                synthOn(nn, e, text, voice, 1f)
                val t = System.currentTimeMillis(); val nnPcm = synthOn(nn, e, text, voice, 1f); val nnMs = System.currentTimeMillis() - t
                val peak = nnPcm?.maxOfOrNull { kotlin.math.abs(it.toInt()) } ?: 0
                val sane = nnPcm != null && cpuPcm != null && peak > 500 && nnPcm.size in (cpuPcm.size * 8 / 10)..(cpuPcm.size * 12 / 10)
                Log.i("RHKokoro", "accel trial: cpu $cpuMs ms, nnapi $nnMs ms, sane=$sane")
                if (sane && nnMs < cpuMs * 0.85) {
                    synchronized(runLock) { val old = session; session = nn; accel = "nnapi"; old?.close() }
                    pick = "nnapi"
                } else nn.close()
            } catch (t: Throwable) { Log.w("RHKokoro", "accel trial failed: ${t.message}") }
            ap.edit().putString("choice", pick).putBoolean("trying", false).commit()
            Log.i("RHKokoro", "accelerator choice: $pick")
        }.apply { isDaemon = true; name = "kokoro-accel-trial"; priority = Thread.MIN_PRIORITY }.start()
    }

    private val runLock = Any()

    val hasBritish get() = g2pGb != null

    /** Loads the optional British dictionaries if the files are present; call off the main thread. */
    @Synchronized fun loadBritish() {
        if (g2pGb != null || !KokoroDownloader(dir, KokoroPack.britishFiles).looksPresent()) return
        val d = HashMap<String, String>(200_000)
        for (n in listOf("gb_gold.json", "gb_silver.json")) readDict(File(dir, n), d)
        g2pGb = KokoroG2P { d[it] }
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
    override fun synth(text: String, voice: String, speed: Float): ShortArray? = synchronized(runLock) { synthLocked(text, voice, speed) }

    private fun synthLocked(text: String, voice: String, speed: Float): ShortArray? {
        val s = session ?: return null; val e = env ?: return null
        return synthOn(s, e, text, voice, speed)
    }

    private fun synthOn(s: OrtSession, e: OrtEnvironment, text: String, voice: String, speed: Float): ShortArray? {
        val ph = ((if (voice.startsWith('b')) g2pGb else null) ?: g2p)?.phonemize(text) ?: return null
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
            "bf_emma" to "Emma (British, female)", "bf_isabella" to "Isabella (British, female)",
            "bf_alice" to "Alice (British, female)", "bf_lily" to "Lily (British, female)", "bm_george" to "George (British, male)", "bm_fable" to "Fable (British, male)",
        )
    }
}

/**
 * Speaks a list of paragraphs sentence by sentence. A producer thread synthesises ahead of the
 * sentence being played (up to [LOOKAHEAD] pieces, across paragraph boundaries), a consumer thread
 * feeds the AudioTrack. Finished audio is kept in a small cache so pause/resume, prev/next and speed
 * round trips do not synthesise the same sentence twice. Every path (empty pieces, synthesis errors,
 * stalled audio) advances the chain; only a failed audio device stops it.
 * Kokoro reports no word timings, so callers get sentence ranges, not words.
 */
class KokoroPlayer(private val engine: TtsBackend, private val ui: (Runnable) -> Unit) {
    private class Item(val para: Int, val range: IntRange, val pcm: ShortArray?, val endOfPara: Boolean, val last: Boolean)

    private val gen = AtomicInteger()
    private var threads: List<Thread> = emptyList()
    @Volatile private var track: AudioTrack? = null

    private val cache = object : LinkedHashMap<String, ShortArray>(64, 0.75f, true) {
        override fun removeEldestEntry(e: MutableMap.MutableEntry<String, ShortArray>) = size > CACHE_ITEMS
    }

    /** Current position, so pause/resume and speed changes continue from the same sentence. */
    @Volatile var para = 0; private set
    @Volatile var charPos = 0; private set

    private fun synthCached(text: String, voice: String, speed: Float): ShortArray? {
        val key = "$voice|$speed|$text"
        synchronized(cache) { cache[key]?.let { return it } }
        val t0 = System.currentTimeMillis()
        val pcm = engine.synth(text, voice, speed)
        if (pcm != null) {
            val ms = System.currentTimeMillis() - t0
            val secs = pcm.size / engine.sampleRate.toDouble()
            Log.i("RHKokoro", "synth ${text.length} chars: $ms ms for %.1f s audio (rtf %.2f)".format(secs, ms / 1000.0 / secs.coerceAtLeast(0.001)))
            synchronized(cache) { cache[key] = pcm }
        }
        return pcm
    }

    fun start(
        paras: List<String>, fromPara: Int, fromChar: Int, voice: String, speed: Float,
        onSentence: (para: Int, start: Int, end: Int) -> Unit, onFinished: () -> Unit, onError: (String) -> Unit,
    ) {
        stop()
        val my = gen.incrementAndGet()
        val tStart = System.currentTimeMillis()
        val q = LinkedBlockingQueue<Item>(LOOKAHEAD)
        val producer = Thread {
            try {
                // Build the list of pieces first (cheap), so we always know which piece is the very last one.
                class Piece(val p: Int, val r: IntRange, val endPara: Boolean)
                val pieces = ArrayList<Piece>()
                for (p in fromPara until paras.size) {
                    var rs = KokoroText.pieces(paras[p]).filter { p != fromPara || it.last >= fromChar }
                    if (rs.isNotEmpty() && pieces.isEmpty()) rs = KokoroText.quickStart(paras[p], rs[0]) + rs.drop(1) // short first chunk = fast first audio
                    rs.forEachIndexed { k, r -> pieces.add(Piece(p, r, k == rs.lastIndex)) }
                }
                if (pieces.isEmpty()) { ui(Runnable { if (gen.get() == my) onFinished() }); return@Thread }
                for ((n, pc) in pieces.withIndex()) {
                    if (gen.get() != my) return@Thread
                    val text = KokoroText.speakable(paras[pc.p].substring(pc.r.first, pc.r.last + 1))
                    val pcm = try { synthCached(text, voice, speed) } catch (e: Exception) {
                        if (gen.get() != my) return@Thread
                        Log.e("RHKokoro", "skipping piece after synth error: ${e.message}"); null // keep going
                    }
                    val item = Item(pc.p, pc.r, pcm, pc.endPara, n == pieces.lastIndex)
                    while (gen.get() == my && !q.offer(item, 200, TimeUnit.MILLISECONDS)) { }
                }
            } catch (e: InterruptedException) {
            } catch (e: Throwable) { if (gen.get() == my) ui(Runnable { onError(e.message ?: e.javaClass.simpleName) }) }
        }.apply { priority = Thread.NORM_PRIORITY + 1; name = "kokoro-synth" }
        val consumer = Thread {
            var tr: AudioTrack? = null
            var written = 0L
            var first = true
            try {
                val min = AudioTrack.getMinBufferSize(engine.sampleRate, AudioFormat.CHANNEL_OUT_MONO, AudioFormat.ENCODING_PCM_16BIT)
                val at = AudioTrack.Builder()
                    .setAudioAttributes(AudioAttributes.Builder().setUsage(AudioAttributes.USAGE_MEDIA).setContentType(AudioAttributes.CONTENT_TYPE_SPEECH).build())
                    .setAudioFormat(AudioFormat.Builder().setSampleRate(engine.sampleRate).setEncoding(AudioFormat.ENCODING_PCM_16BIT).setChannelMask(AudioFormat.CHANNEL_OUT_MONO).build())
                    .setBufferSizeInBytes(maxOf(min * 2, engine.sampleRate / 2 * 2))
                    .setTransferMode(AudioTrack.MODE_STREAM).build()
                tr = at; track = at; at.play()
                // Non-blocking writes: a blocking write() on a stalled/paused track can hang this thread forever.
                fun feed(buf: ShortArray) {
                    var off = 0; var stalled = 0
                    while (off < buf.size && gen.get() == my) {
                        val n = at.write(buf, off, buf.size - off, AudioTrack.WRITE_NON_BLOCKING)
                        if (n < 0) throw IllegalStateException("audio write failed ($n)")
                        if (n == 0) {
                            Thread.sleep(15); stalled += 15
                            if (stalled > 8000 && at.playState != AudioTrack.PLAYSTATE_PLAYING) { at.play(); stalled = 0 }
                        } else { off += n; stalled = 0 }
                    }
                    written += buf.size
                }
                while (gen.get() == my) {
                    val it = q.poll(200, TimeUnit.MILLISECONDS) ?: continue
                    para = it.para; charPos = it.range.first
                    if (first) { first = false; Log.i("RHKokoro", "time to first audio ${System.currentTimeMillis() - tStart} ms") }
                    ui(Runnable { if (gen.get() == my) onSentence(it.para, it.range.first, it.range.last + 1) })
                    it.pcm?.let { pcm -> feed(pcm) }
                    feed(ShortArray(engine.sampleRate * (if (it.endOfPara) 320 else 140) / 1000))
                    if (it.last) {
                        // let the buffered tail play out before reporting we are done
                        var waited = 0
                        while (gen.get() == my && at.playbackHeadPosition < written && waited < 4000) { Thread.sleep(50); waited += 50 }
                        if (gen.get() == my) ui(Runnable { onFinished() })
                        break
                    }
                }
            } catch (e: InterruptedException) {
            } catch (e: Throwable) { if (gen.get() == my) ui(Runnable { onError(e.message ?: e.javaClass.simpleName) }) }
            finally { runCatching { tr?.pause(); tr?.flush(); tr?.release() }; if (track === tr) track = null }
        }.apply { name = "kokoro-audio" }
        threads = listOf(producer, consumer)
        producer.start(); consumer.start()
    }

    fun stop() {
        gen.incrementAndGet()
        runCatching { track?.pause(); track?.flush() }
        threads.forEach { it.interrupt() }
        threads = emptyList()
    }

    private companion object {
        const val LOOKAHEAD = 4
        const val CACHE_ITEMS = 40
    }
}
