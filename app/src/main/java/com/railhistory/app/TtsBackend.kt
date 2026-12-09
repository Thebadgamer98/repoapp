package com.railhistory.app

/** Something that turns one short piece of text into 16-bit mono PCM: Kokoro or Piper. */
interface TtsBackend {
    val sampleRate: Int
    /** Samples at [sampleRate] for [text], or null if nothing in it can be spoken. */
    fun synth(text: String, voice: String, speed: Float): ShortArray?
}
