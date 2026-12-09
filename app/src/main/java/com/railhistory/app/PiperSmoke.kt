package com.railhistory.app

import android.content.Context
import android.util.Log
import java.io.File

/** CI-only (rh.piperSmoke hook): downloads one real Piper voice, unpacks it, loads it and synthesises a sentence. Logged under RHPiper. */
object PiperSmoke {
    fun run(ctx: Context) {
        Thread {
            try {
                Log.i("RHPiper", "smoke start")
                val store = PiperStore(File(ctx.filesDir, "piper"))
                val v = PiperPack.voices.first()
                val t0 = System.currentTimeMillis()
                val r = store.install(v, { d, f -> KokoroDownloader(d, listOf(f)) }) { _, _ -> }
                Log.i("RHPiper", "install result=$r in ${System.currentTimeMillis() - t0} ms; installed=${store.isInstalled(v)}")
                if (r != DownloadResult.Ready) return@Thread
                val e = PiperEngine(store, v)
                val t1 = System.currentTimeMillis(); e.load()
                Log.i("RHPiper", "engine load ${System.currentTimeMillis() - t1} ms")
                val text = "The Stockton and Darlington Railway opened on 27 September 1825, running about 25 miles from Shildon to Stockton."
                val t2 = System.currentTimeMillis()
                val pcm = e.synth(text, v.id, 1f)
                val ms = System.currentTimeMillis() - t2
                val secs = (pcm?.size ?: 0) / e.sampleRate.toDouble()
                val peak = pcm?.maxOfOrNull { kotlin.math.abs(it.toInt()) } ?: 0
                Log.i("RHPiper", "synth $ms ms for %.1f s of audio (rtf %.2f), peak=$peak, rate=${e.sampleRate}".format(secs, ms / 1000.0 / secs.coerceAtLeast(0.001)))
                Log.i("RHPiper", "smoke finished")
            } catch (t: Throwable) { Log.e("RHPiper", "smoke failed", t) }
        }.start()
    }
}
