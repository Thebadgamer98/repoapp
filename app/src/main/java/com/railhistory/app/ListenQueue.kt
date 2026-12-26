package com.railhistory.app

import android.content.Context
import android.os.Handler
import android.os.Looper
import android.util.Log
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

    val active get() = player != null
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

    /** Moves on to the next queued article. False when the queue is empty. */
    fun playNext(ctx: Context): Boolean {
        val a = ctx.applicationContext
        while (true) {
            val id = ListenQueue.pop(a) ?: return false
            if (Catalog.byId(a, id) != null) { start(a, id); return true }
        }
    }

    /** Stops everything and removes the media card. */
    fun stop() = teardown(keepCard = false)

    private fun teardown(keepCard: Boolean) {
        val r = player; val w = web
        player = null; web = null; currentId = null
        if (r != null) { r.onClosed = null; r.onArticleFinished = null; r.keepCardOnClose = keepCard; r.shutdown() }
        w?.destroy()
        if (!keepCard && r != null) app?.let { PlaybackService.quit(it) }
    }
}
