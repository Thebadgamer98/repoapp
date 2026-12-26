package com.railhistory.app

import android.content.BroadcastReceiver
import android.content.Context
import android.content.Intent
import android.content.IntentFilter
import androidx.core.content.ContextCompat
import android.os.Handler
import android.os.Looper
import android.util.Log
import android.media.AudioAttributes
import android.media.AudioFocusRequest
import android.media.AudioManager
import android.media.MediaPlayer
import android.os.PowerManager
import android.view.View
import android.webkit.WebView
import android.widget.TextView
import org.json.JSONArray

/** The "Listen next" list of article ids, kept in app preferences. */
object ListenQueue {
    private const val PREFS = "listenqueue"
    private fun prefs(ctx: Context) = ctx.applicationContext.getSharedPreferences(PREFS, Context.MODE_PRIVATE)

    fun ids(ctx: Context): List<String> {
        val raw = prefs(ctx).getString("ids", "[]") ?: "[]"
        return runCatching { JSONArray(raw).let { a -> (0 until a.length()).map { a.getString(it) } } }.getOrDefault(emptyList())
    }

    private fun save(ctx: Context, l: List<String>) { prefs(ctx).edit().putString("ids", JSONArray(l).toString()).apply() }

    fun add(ctx: Context, id: String): Boolean {
        val l = ids(ctx); if (id in l) return false
        save(ctx, l + id); return true
    }
    fun remove(ctx: Context, id: String) = save(ctx, ids(ctx) - id)
    fun clear(ctx: Context) = save(ctx, emptyList())
    fun pop(ctx: Context): String? { val l = ids(ctx); val f = l.firstOrNull() ?: return null; save(ctx, l.drop(1)); return f }
}

/**
 * Plays articles with no screen open: an invisible WebView supplies the article text to a normal [ReadAloud]
 * (same voices, same media card). When an article ends it moves on to the next one in [ListenQueue].
 * Main thread only.
 */
object BackgroundListen {
    private val main = Handler(Looper.getMainLooper())
    private var web: WebView? = null
    private var player: ReadAloud? = null
    private var app: Context? = null
    // Finished podcast episodes play in a MediaPlayer instead of the speech engine.
    private var mp: MediaPlayer? = null
    private var epId: String? = null
    private var epFocus: AudioFocusRequest? = null
    private var epResume = false
    private val epTick = object : Runnable { override fun run() { savePos(); if (mp != null) main.postDelayed(this, 10_000) } } // remembers the place even if the app is killed
    private val noisy = object : BroadcastReceiver() { override fun onReceive(c: Context?, i: Intent?) { epControls.onPause() } } // headphones unplugged
    private val epControls = object : PlaybackBridge.Controls {
        override fun onPlay() { mp?.let { if (!it.isPlaying) { takeFocus(); it.start(); publishEpisode() } } }
        override fun onPause() { epResume = false; mp?.let { if (it.isPlaying) { it.pause(); savePos(); publishEpisode() } } }
        override fun onNext() { mp?.let { it.seekTo(minOf(it.currentPosition + 30000, it.duration)); publishEpisode() } }
        override fun onPrev() { mp?.let { it.seekTo(maxOf(it.currentPosition - 15000, 0)); publishEpisode() } }
        override fun onStop() { stop() }
        override fun onSeek(ms: Long) { mp?.let { it.seekTo(ms.toInt().coerceIn(0, it.duration)); publishEpisode() } }
    }

    val active get() = player != null || mp != null
    var currentId: String? = null; private set

    /** Starts reading [id] from paragraph [startIndex]. Replaces anything already playing in the background. */
    fun start(ctx: Context, id: String, startIndex: Int = 0) {
        val a = ctx.applicationContext; app = a
        val article = Catalog.byId(a, id)
        Log.i("RHListen", "background start $id from $startIndex found=${article != null}")
        if (article == null) return
        teardown(keepCard = true)
        currentId = id
        val w = WebView(a)
        w.settings.javaScriptEnabled = true
        w.settings.allowFileAccess = true
        val bar = View(a).apply { visibility = View.GONE } // ReadAloud.toggle() opens when this is hidden
        fun tv() = TextView(a)
        val r = ReadAloud(a, w, bar, tv(), tv(), tv(), tv(), tv(), tv()) { main.post(it) }
        r.articleId = id; r.articleTitle = article.title; r.startIndex = startIndex
        r.onArticleFinished = { main.post { if (player === r && !playNext(a)) stop() } }
        r.onClosed = { main.post { if (player === r) stop() } } // closed from the media card
        var started = false
        w.webViewClient = object : android.webkit.WebViewClient() {
            override fun onPageFinished(view: WebView, url: String?) {
                if (started || player !== r) return
                Log.i("RHListen", "background page loaded $url")
                started = true; r.toggle()
            }
        }
        web = w; player = r
        w.loadUrl("file:///android_asset/articles/$id.html")
    }

    /** Moves on to the next queued article (its podcast episode if it has one, else read aloud). False when the queue is empty. */
    fun playNext(ctx: Context): Boolean {
        val a = ctx.applicationContext
        while (true) {
            val id = ListenQueue.pop(a) ?: return false
            if (Podcast.exists(a, id) && startEpisode(a, id)) return true
            if (Catalog.byId(a, id) != null) { start(a, id); return true }
        }
    }

    private fun takeFocus() { val f = epFocus ?: return; (app?.getSystemService(Context.AUDIO_SERVICE) as? AudioManager)?.requestAudioFocus(f) }

    private fun savePos() {
        val p = mp ?: return; val id = epId ?: return; val a = app ?: return
        a.getSharedPreferences("podcastpos", Context.MODE_PRIVATE).edit().putInt(id, if (p.currentPosition > p.duration - 5000) 0 else p.currentPosition).apply()
    }

    private fun publishEpisode() {
        val p = mp ?: return; val id = epId ?: return; val a = app ?: return
        val title = Podcast.title(a, id) ?: Catalog.byId(a, id)?.title ?: "Podcast episode"
        PlaybackService.publish(a, PlaybackBridge.State(id, title, "Podcast · ${Podcast.fmtTime(p.duration / 1000)}", p.isPlaying, p.currentPosition.toLong(), p.duration.toLong()))
    }

    /** Plays the saved podcast episode for [id], resuming where it was left. Replaces anything already playing. */
    fun startEpisode(ctx: Context, id: String): Boolean {
        val a = ctx.applicationContext; app = a
        val f = Podcast.audio(a, id)
        if (!f.exists()) return false
        teardown(keepCard = true)
        val p = MediaPlayer()
        try {
            p.setAudioAttributes(AudioAttributes.Builder().setUsage(AudioAttributes.USAGE_MEDIA).setContentType(AudioAttributes.CONTENT_TYPE_SPEECH).build())
            p.setWakeMode(a, PowerManager.PARTIAL_WAKE_LOCK)
            p.setDataSource(f.path); p.prepare()
        } catch (e: Exception) { Log.e("RHListen", "episode failed", e); p.release(); PlaybackService.quit(a); return false }
        val resume = a.getSharedPreferences("podcastpos", Context.MODE_PRIVATE).getInt(id, 0)
        if (resume in 1 until p.duration - 5000) p.seekTo(resume)
        p.setOnCompletionListener {
            a.getSharedPreferences("podcastpos", Context.MODE_PRIVATE).edit().remove(id).apply()
            main.post { if (mp === p && !playNext(a)) stop() }
        }
        mp = p; epId = id; currentId = id
        val req = AudioFocusRequest.Builder(AudioManager.AUDIOFOCUS_GAIN)
            .setAudioAttributes(AudioAttributes.Builder().setUsage(AudioAttributes.USAGE_MEDIA).setContentType(AudioAttributes.CONTENT_TYPE_SPEECH).build())
            .setOnAudioFocusChangeListener { change ->
                main.post {
                    val m = mp ?: return@post
                    when (change) {
                        AudioManager.AUDIOFOCUS_GAIN -> if (epResume) { epResume = false; m.start(); publishEpisode() }
                        AudioManager.AUDIOFOCUS_LOSS -> { epResume = false; if (m.isPlaying) { m.pause(); savePos(); publishEpisode() } }
                        else -> if (m.isPlaying) { epResume = true; m.pause(); publishEpisode() }
                    }
                }
            }.build()
        epFocus = req; takeFocus()
        PlaybackBridge.controls = epControls
        p.start(); publishEpisode()
        main.postDelayed(epTick, 10_000)
        ContextCompat.registerReceiver(a, noisy, IntentFilter(AudioManager.ACTION_AUDIO_BECOMING_NOISY), ContextCompat.RECEIVER_NOT_EXPORTED)
        return true
    }

    /** Stops everything and removes the media card. */
    fun stop() = teardown(keepCard = false)

    private fun teardown(keepCard: Boolean) {
        val m = mp
        if (m != null) {
            savePos(); main.removeCallbacks(epTick); app?.let { runCatching { it.unregisterReceiver(noisy) } }
            mp = null; epId = null; epResume = false
            runCatching { m.stop() }; m.release()
            epFocus?.let { f -> app?.let { (it.getSystemService(Context.AUDIO_SERVICE) as AudioManager).abandonAudioFocusRequest(f) } }; epFocus = null
            if (PlaybackBridge.controls === epControls) PlaybackBridge.controls = null
            currentId = null
            if (!keepCard) app?.let { PlaybackService.quit(it) }
        }
        val r = player; val w = web
        player = null; web = null; currentId = null
        if (r != null) { r.onClosed = null; r.onArticleFinished = null; r.keepCardOnClose = keepCard; r.shutdown() }
        w?.destroy()
        if (!keepCard && r != null) app?.let { PlaybackService.quit(it) }
    }
}
