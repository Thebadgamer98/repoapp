package com.railhistory.app

import android.util.Log
import com.k2fsa.sherpa.onnx.OfflineTts
import com.k2fsa.sherpa.onnx.OfflineTtsConfig
import com.k2fsa.sherpa.onnx.OfflineTtsModelConfig
import com.k2fsa.sherpa.onnx.OfflineTtsVitsModelConfig

/**
 * Runs one Piper voice (VITS ONNX) through sherpa-onnx, which also does the espeak-ng pronunciation step.
 * Voice ids are the PiperVoice ids; one engine holds one voice, so changing voice makes a new engine.
 */
class PiperEngine(private val store: PiperStore, private val voice: PiperVoice) : TtsBackend {
    private var tts: OfflineTts? = null
    override var sampleRate = 22050; private set
    private val lock = Any()

    @Synchronized fun load() {
        if (tts != null) return
        val cfg = OfflineTtsConfig(
            model = OfflineTtsModelConfig(
                vits = OfflineTtsVitsModelConfig(
                    model = store.modelFile(voice).path, tokens = store.tokensFile(voice).path, dataDir = store.espeakDir().path,
                ),
                numThreads = Runtime.getRuntime().availableProcessors().coerceIn(2, 4),
                provider = "cpu",
            ),
        )
        val t = OfflineTts(config = cfg)
        tts = t; sampleRate = t.sampleRate()
        val t0 = System.currentTimeMillis()
        runCatching { synth("Hello there.", voice.id, 1f) }
        Log.i("RHPiper", "loaded ${voice.id}, sampleRate=$sampleRate, warm-up ${System.currentTimeMillis() - t0} ms")
    }

    override fun synth(text: String, voice: String, speed: Float): ShortArray? = synchronized(lock) {
        val t = tts ?: return null
        val a = t.generate(text, 0, speed)
        val f = a.samples
        if (f.isEmpty()) return null
        ShortArray(f.size) { (f[it].coerceIn(-1f, 1f) * 32767f).toInt().toShort() }
    }

    @Synchronized fun close() { synchronized(lock) { tts?.release(); tts = null } }
}
