package com.railhistory.app

import android.annotation.SuppressLint
import android.content.Intent
import android.net.Uri
import android.os.Bundle
import android.webkit.WebResourceRequest
import android.webkit.WebSettings
import android.webkit.WebView
import android.webkit.WebViewClient
import android.widget.ProgressBar
import android.widget.TextView
import androidx.activity.OnBackPressedCallback
import androidx.appcompat.app.AppCompatActivity

class ReaderActivity : AppCompatActivity() {
    private lateinit var web: WebView
    private lateinit var store: Store
    private lateinit var article: Article
    private lateinit var star: TextView
    private lateinit var bar: ProgressBar
    private val zooms = intArrayOf(100, 115, 130, 150)

    @SuppressLint("SetJavaScriptEnabled")
    override fun onCreate(savedInstanceState: Bundle?) {
        super.onCreate(savedInstanceState)
        setContentView(R.layout.activity_reader)
        store = Store(this)
        val id = intent.getStringExtra("id")
        val a = id?.let { Catalog.byId(this, it) }
        if (a == null) { finish(); return }
        article = a

        findViewById<TextView>(R.id.barTitle).text = article.title
        findViewById<TextView>(R.id.btnBack).setOnClickListener { finish() }
        star = findViewById(R.id.btnStar)
        bar = findViewById(R.id.readProgress)
        updateStar()
        star.setOnClickListener { store.toggleBookmark(article.id); updateStar() }
        findViewById<TextView>(R.id.btnFeedback).setOnClickListener { FeedbackActivity.open(this, article.id) }

        web = findViewById(R.id.web)
        val s = web.settings
        s.javaScriptEnabled = true
        s.domStorageEnabled = true
        s.allowFileAccess = true
        s.setSupportZoom(true)
        s.builtInZoomControls = true
        s.displayZoomControls = false
        s.useWideViewPort = true
        s.cacheMode = WebSettings.LOAD_DEFAULT
        s.textZoom = store.textZoom

        findViewById<TextView>(R.id.btnText).setOnClickListener {
            val next = zooms[(zooms.indexOf(store.textZoom).coerceAtLeast(0) + 1) % zooms.size]
            store.textZoom = next
            web.settings.textZoom = next
        }

        web.webViewClient = object : WebViewClient() {
            override fun shouldOverrideUrlLoading(view: WebView, request: WebResourceRequest): Boolean {
                val u = request.url
                if (u.scheme == "file") {
                    // Link to another article: open it in its own reader screen so back returns here.
                    val m = Regex("/android_asset/articles/([\\w-]+)\\.html$").find(u.path ?: "")
                    val target = m?.groupValues?.get(1)
                    if (target != null && target != article.id && Catalog.byId(this@ReaderActivity, target) != null) {
                        startActivity(Intent(this@ReaderActivity, ReaderActivity::class.java).putExtra("id", target))
                        return true
                    }
                    return false
                }
                try { startActivity(Intent(Intent.ACTION_VIEW, u)) } catch (_: Exception) {}
                return true
            }

            override fun onPageFinished(view: WebView, url: String) {
                if (url.contains("#")) return
                val y = store.scrollY(article.id)
                if (y > 0) view.postDelayed({ view.scrollTo(0, y) }, 350)
            }
        }
        web.setOnScrollChangeListener { _, _, y, _, _ -> bar.progress = (pct(y) * 1000).toInt() }

        onBackPressedDispatcher.addCallback(this, object : OnBackPressedCallback(true) {
            override fun handleOnBackPressed() {
                if (web.canGoBack()) web.goBack() else finish()
            }
        })

        store.markRead(article.id)
        web.loadUrl(article.url)
    }

    @Suppress("DEPRECATION")
    private fun pct(y: Int): Float {
        val total = (web.contentHeight * web.scale).toInt() - web.height
        return if (total <= 0) 0f else (y.toFloat() / total).coerceIn(0f, 1f)
    }

    private fun updateStar() {
        star.text = if (store.isBookmarked(article.id)) "★" else "☆"
    }

    override fun onPause() {
        super.onPause()
        if (::web.isInitialized) {
            web.onPause()
            store.saveScroll(article.id, web.scrollY, pct(web.scrollY))
        }
    }

    override fun onResume() {
        super.onResume()
        if (::web.isInitialized) web.onResume()
    }

    override fun onDestroy() {
        if (::web.isInitialized) web.destroy()
        super.onDestroy()
    }
}
