package com.railhistory.app

import android.content.Context
import android.util.Log
import java.io.File

/**
 * CI-only check (rh.kokoroSmoke hook): downloads the real voice pack, verifies it, loads it and
 * synthesises one sentence, logging timings under RHKokoro. Never runs for a normal user.
 */
object KokoroSmoke {
    fun run(ctx: Context) {
        Thread {
            val dir = File(ctx.filesDir, "kokoro")
            val dl = KokoroDownloader(dir, KokoroPack.files)
            var lastPct = -1
            val t0 = System.currentTimeMillis()
            val r = dl.download { d, t -> val p = (d * 10 / t).toInt(); if (p != lastPct) { lastPct = p; Log.i("RHKokoro", "download ${p * 10}%") } }
            Log.i("RHKokoro", "download result=$r in ${System.currentTimeMillis() - t0} ms; ready=${dl.isReady()}")
            if (r != DownloadResult.Ready) return@Thread
            val again = System.currentTimeMillis(); val r2 = dl.download { _, _ -> }
            Log.i("RHKokoro", "second run (should skip, no network) result=$r2 in ${System.currentTimeMillis() - again} ms")
            try {
                val e = KokoroEngine(dir)
                val t1 = System.currentTimeMillis(); e.load()
                Log.i("RHKokoro", "engine load ${System.currentTimeMillis() - t1} ms, voices=${e.voiceNames.size}")
                val text = "The Stockton and Darlington Railway opened on 27 September 1825, running about 25 miles from Shildon to Stockton."
                val t2 = System.currentTimeMillis()
                val pcm = e.synth(text, "af_heart", 1f)
                val ms = System.currentTimeMillis() - t2
                val secs = (pcm?.size ?: 0) / KokoroEngine.SAMPLE_RATE.toDouble()
                val peak = pcm?.maxOfOrNull { kotlin.math.abs(it.toInt()) } ?: 0
                Log.i("RHKokoro", "synth ${ms} ms for %.1f s of audio (rtf %.2f), peak=$peak".format(secs, ms / 1000.0 / secs.coerceAtLeast(0.001)))
            } catch (t: Throwable) { Log.e("RHKokoro", "smoke failed", t) }
        }.start()
    }
}
