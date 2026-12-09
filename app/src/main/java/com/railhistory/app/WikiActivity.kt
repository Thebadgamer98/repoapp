package com.railhistory.app

import android.annotation.SuppressLint
import android.content.Context
import android.content.Intent
import android.os.Bundle
import android.view.View
import android.webkit.WebResourceRequest
import android.webkit.WebView
import android.webkit.WebViewClient
import android.widget.ProgressBar
import android.widget.TextView
import android.graphics.Typeface
import android.view.Gravity
import android.view.inputmethod.EditorInfo
import android.view.inputmethod.InputMethodManager
import android.widget.EditText
import android.widget.LinearLayout
import androidx.activity.OnBackPressedCallback
import androidx.appcompat.app.AppCompatActivity
import androidx.core.view.GravityCompat
import androidx.drawerlayout.widget.DrawerLayout
import org.json.JSONArray
import org.json.JSONObject
import org.json.JSONTokener

/**
 * Full Wikipedia article inside the app: the page/html REST output with scripts, Wikipedia's
 * own stylesheets and navigation boxes removed, shown in the reader's colours and font
 * settings. Wikipedia links open the next article here; everything else goes to the browser.
 * The page ends with the CC BY-SA line and per-image credits fetched from Commons.
 */
class WikiActivity : AppCompatActivity() {
    private lateinit var web: WebView
    private lateinit var status: TextView
    private lateinit var bar: ProgressBar
    private lateinit var store: Store
    private var title = ""
    private var pageUrl = ""
    private lateinit var drawer: DrawerLayout
    private lateinit var tocList: LinearLayout
    private var sections: List<Triple<Int, String, String>> = emptyList()

    @SuppressLint("SetJavaScriptEnabled")
    override fun onCreate(savedInstanceState: Bundle?) {
        super.onCreate(savedInstanceState)
        setContentView(R.layout.activity_wiki)
        store = Store(this)
        title = intent.getStringExtra("title") ?: run { finish(); return }
        pageUrl = Wiki.pageUrl(title)
        status = findViewById(R.id.wikiStatus)
        bar = findViewById(R.id.wikiProgress)
        findViewById<TextView>(R.id.wikiBarTitle).text = title
        findViewById<View>(R.id.wikiBack).setOnClickListener { finish() }
        findViewById<View>(R.id.wikiBrowser).setOnClickListener { WikiUi.browse(this, pageUrl) }
        findViewById<View>(R.id.wikiShare).setOnClickListener {
            val i = Intent(Intent.ACTION_SEND).setType("text/plain").putExtra(Intent.EXTRA_TEXT, "$title – Wikipedia\n$pageUrl")
            startActivity(Intent.createChooser(i, "Share"))
        }
        drawer = findViewById(R.id.wDrawer)
        tocList = findViewById(R.id.wTocList)
        drawer.setDrawerLockMode(DrawerLayout.LOCK_MODE_LOCKED_CLOSED)  // unlocked once sections are known
        findViewById<View>(R.id.wBtnContents).setOnClickListener { if (sections.isNotEmpty()) drawer.openDrawer(GravityCompat.END) }
        web = findViewById(R.id.wikiWeb)
        setupFind()
        onBackPressedDispatcher.addCallback(this, object : OnBackPressedCallback(true) {
            override fun handleOnBackPressed() {
                when {
                    findViewById<View>(R.id.wFindBar).visibility == View.VISIBLE -> closeFind()
                    drawer.isDrawerOpen(GravityCompat.END) -> drawer.closeDrawer(GravityCompat.END)
                    else -> finish()
                }
            }
        })
        web.settings.javaScriptEnabled = true   // only our own injected snippets run; page scripts are stripped
        web.settings.textZoom = store.textZoom
        web.setBackgroundColor(getColor(R.color.bg))
        web.webViewClient = object : WebViewClient() {
            override fun shouldOverrideUrlLoading(view: WebView, request: WebResourceRequest): Boolean {
                val u = request.url
                if (u.scheme == "about" || (u.fragment != null && u.path == android.net.Uri.parse(pageUrl).path)) return false
                val t = Wiki.titleOf(u)
                if (t != null && request.isForMainFrame) { open(this@WikiActivity, t); return true }
                WikiUi.browse(this@WikiActivity, u.toString())
                return true
            }
            override fun onPageStarted(view: WebView, url: String, favicon: android.graphics.Bitmap?) { Reading.apply(view, store) }
            override fun onPageFinished(view: WebView, url: String) { Reading.apply(view, store); loadCredits(); loadSections() }
        }
        load()
    }

    private fun load() {
        status.visibility = View.GONE; bar.visibility = View.VISIBLE
        Wiki.html(this, title) { r ->
            bar.visibility = View.GONE
            when (r) {
                is Wiki.Res.Ok -> {
                    findViewById<TextView>(R.id.wikiBarTitle).text = title
                    web.loadDataWithBaseURL(pageUrl, prepare(r.v, r.stale), "text/html", "utf-8", null)
                }
                Wiki.Res.NotFound -> msg("Wikipedia has no page called \"$title\".", false)
                Wiki.Res.Offline -> msg("You're offline. Tap to retry. Pages you have read before are kept for a day.", true)
            }
        }
    }

    private fun msg(t: String, retry: Boolean) {
        status.text = t; status.visibility = View.VISIBLE
        status.setOnClickListener(if (retry) View.OnClickListener { load() } else null)
    }

    private fun hex(res: Int) = String.format("#%06X", 0xFFFFFF and getColor(res))

    private fun esc(s: String) = android.text.TextUtils.htmlEncode(s)

    private fun prepare(raw: String, stale: Boolean): String {
        var h = raw
        h = h.replace(Regex("(?is)<script.*?</script>"), "").replace(Regex("(?is)<link[^>]*>"), "").replace(Regex("(?is)<base[^>]*>"), "")
        val css = """
          :root{--bg:${hex(R.color.bg)};--ink:${hex(R.color.ink)};--ink2:${hex(R.color.ink2)};--muted:${hex(R.color.muted)};--rule:${hex(R.color.rule)};--accent:${hex(R.color.accent)};--link:${hex(R.color.accent)};--serif:Georgia,'Noto Serif',serif;--sans:Roboto,sans-serif}
          html{background:var(--bg)}
          body{margin:0;padding:14px 16px 40px;max-width:760px;margin:auto;background:var(--bg);color:var(--ink);font:16.5px/1.62 var(--serif);overflow-wrap:break-word}
          h1,h2,h3,h4{font-family:var(--serif);color:var(--ink);line-height:1.25}
          h1{font-size:1.7em;margin:.2em 0 .1em}
          h2{font-size:1.35em;border-bottom:1px solid var(--rule);padding-bottom:.15em;margin-top:1.5em}
          a{color:var(--link);text-decoration:none}
          img{max-width:100%;height:auto}
          figure{margin:1em 0}figcaption{font:13px/1.4 var(--sans);color:var(--muted)}
          table{display:block;overflow-x:auto;max-width:100%;border-collapse:collapse;font:14px/1.45 var(--sans);color:var(--ink)}
          td,th{border:1px solid var(--rule);padding:4px 6px}
          .infobox,.infobox_v2,table.infobox{float:none;width:100%!important;margin:1em 0}
          .navbox,.vertical-navbox,.sidebar,.ambox,.metadata,.mw-empty-elt,.noprint,.mw-editsection,style,[role=navigation],.hatnote:empty,.reference-text .mw-cite-backlink{display:none!important}
          sup{font-size:.7em;line-height:0}
          .rh-from{font:13px/1.4 var(--sans);color:var(--muted);margin:0 0 14px}
          #rh-foot{margin-top:2.2em;padding-top:12px;border-top:1px solid var(--rule);font:13px/1.5 var(--sans);color:var(--muted)}
          #rh-foot h3{font:600 14px var(--sans);margin:.4em 0}
          #rh-foot li{margin:.25em 0}
        """.trimIndent()
        val head = "<meta name=viewport content=\"width=device-width,initial-scale=1\"><style>$css</style>"
        val top = "<h1>${esc(title)}</h1><p class=rh-from>From Wikipedia, <a href=\"${WikiUi.LICENSE_URL}\">CC BY-SA 4.0</a>" +
            (if (stale) " · saved copy" else "") + "</p>"
        val foot = "<div id=rh-foot><p>This article is from Wikipedia and is shared under <a href=\"${WikiUi.LICENSE_URL}\">CC BY-SA 4.0</a>. " +
            "<a href=\"${esc(pageUrl)}\">Original page</a> · <a href=\"${esc(Wiki.historyUrl(title))}\">History and authors</a></p>" +
            "<div id=rh-credits></div></div>"
        h = insert(h, Regex("(?i)<head(\\s[^>]*)?>"), head, after = true)
        h = insert(h, Regex("(?i)<body[^>]*>"), top, after = true)
        return insert(h, Regex("(?i)</body>"), foot, after = false)
    }

    /** Puts [text] after (or before) the first match of [at]; if there is none, at the start (after) or end (before). */
    private fun insert(h: String, at: Regex, text: String, after: Boolean): String {
        val m = at.find(h) ?: return if (after) text + h else h + text
        val i = if (after) m.range.last + 1 else m.range.first
        return h.substring(0, i) + text + h.substring(i)
    }

    private fun loadCredits() {
        web.evaluateJavascript("JSON.stringify([].map.call(document.images,function(i){return i.currentSrc||i.src}))") { res ->
            val s = runCatching { JSONTokener(res).nextValue() as String }.getOrNull() ?: return@evaluateJavascript
            val arr = runCatching { JSONArray(s) }.getOrNull() ?: return@evaluateJavascript
            val files = (0 until arr.length()).mapNotNull { Wiki.fileOf(arr.getString(it)) }.distinct()
            if (files.isEmpty()) return@evaluateJavascript
            Wiki.credits(this, files) { cr ->
                val list = (cr as? Wiki.Res.Ok)?.v ?: return@credits
                val sb = StringBuilder("<h3>Image credits</h3><ul>")
                for (c in list) sb.append("<li>").append(esc(c.file)).append(": ").append(esc(c.artist)).append(", <a href=\"")
                    .append(esc(c.url)).append("\">").append(esc(c.license)).append("</a></li>")
                sb.append("</ul>")
                web.evaluateJavascript("(function(){var e=document.getElementById('rh-credits');if(e)e.innerHTML=" + JSONObject.quote(sb.toString()) + ";})()", null)
            }
        }
    }

    // ---- Contents ----

    private fun loadSections() {
        val js = """(function(){var hs=[].slice.call(document.querySelectorAll('h2,h3')).filter(function(h){
            return !h.closest('table,figure,#rh-foot') && h.textContent.trim();});
            return JSON.stringify(hs.map(function(h,i){if(!h.id)h.id='rh-sec-'+i;
            return [h.tagName=='H3'?3:2,h.id,h.textContent.replace(/\s+/g,' ').trim()];}));})()"""
        web.evaluateJavascript(js) { res ->
            val arr = runCatching { JSONArray(JSONTokener(res).nextValue() as String) }.getOrNull() ?: return@evaluateJavascript
            sections = (0 until arr.length()).map { i -> val e = arr.getJSONArray(i); Triple(e.getInt(0), e.getString(1), e.getString(2)) }
            tocList.removeAllViews()
            val btn = findViewById<View>(R.id.wBtnContents)
            if (sections.isEmpty()) { btn.visibility = View.GONE; return@evaluateJavascript }
            btn.visibility = View.VISIBLE
            drawer.setDrawerLockMode(DrawerLayout.LOCK_MODE_UNLOCKED)
            tocList.addView(tocRow(1, "", title))
            sections.forEach { (lvl, id, text) -> tocList.addView(tocRow(lvl, id, text)) }
            if (intent.getBooleanExtra("rh.wikiContents", false)) { intent.removeExtra("rh.wikiContents"); web.postDelayed({ drawer.openDrawer(GravityCompat.END) }, 600) }
        }
    }

    private fun tocRow(level: Int, id: String, text: String): TextView {
        val dp = resources.displayMetrics.density
        val tv = TextView(this)
        tv.text = text
        tv.gravity = Gravity.CENTER_VERTICAL
        tv.minHeight = (44 * dp).toInt()
        tv.setPadding(((if (level == 3) 36 else 20) * dp).toInt(), (8 * dp).toInt(), (20 * dp).toInt(), (8 * dp).toInt())
        tv.textSize = when (level) { 1 -> 17f; 2 -> 16f; else -> 14.5f }
        if (level == 1) tv.typeface = Typeface.SERIF
        tv.setTextColor(getColor(if (level == 3) R.color.ink2 else R.color.ink))
        val out = android.util.TypedValue()
        theme.resolveAttribute(android.R.attr.selectableItemBackground, out, true)
        tv.setBackgroundResource(out.resourceId)
        tv.setOnClickListener {
            drawer.closeDrawer(GravityCompat.END)
            if (id.isEmpty()) web.scrollTo(0, 0)
            else web.evaluateJavascript("(function(){var e=document.getElementById(${JSONObject.quote(id)});if(e){e.scrollIntoView();window.scrollBy(0,-6);}})()", null)
        }
        return tv
    }

    // ---- Find in page ----

    private fun setupFind() {
        val bar = findViewById<View>(R.id.wFindBar)
        val input = findViewById<EditText>(R.id.wFindInput)
        val count = findViewById<TextView>(R.id.wFindCount)
        findViewById<View>(R.id.wikiFind).setOnClickListener { if (bar.visibility == View.VISIBLE) closeFind() else openFind() }
        findViewById<View>(R.id.wFindClose).setOnClickListener { closeFind() }
        findViewById<View>(R.id.wFindNext).setOnClickListener { web.findNext(true) }
        findViewById<View>(R.id.wFindPrev).setOnClickListener { web.findNext(false) }
        input.addTextChangedListener(object : android.text.TextWatcher {
            override fun beforeTextChanged(s: CharSequence?, a: Int, b: Int, c: Int) {}
            override fun onTextChanged(s: CharSequence?, a: Int, b: Int, c: Int) {}
            override fun afterTextChanged(s: android.text.Editable?) {
                val q = s?.toString().orEmpty()
                if (q.isEmpty()) { web.clearMatches(); count.text = "" } else web.findAllAsync(q)
            }
        })
        input.setOnEditorActionListener { _, id, _ -> if (id == EditorInfo.IME_ACTION_SEARCH) { web.findNext(true); true } else false }
        web.setFindListener { active, total, done ->
            if (!done) return@setFindListener
            count.text = if (input.text.isNullOrEmpty()) "" else if (total == 0) "0" else "${active + 1}/$total"
        }
    }

    private fun openFind() {
        findViewById<View>(R.id.wFindBar).visibility = View.VISIBLE
        val input = findViewById<EditText>(R.id.wFindInput)
        input.requestFocus()
        (getSystemService(Context.INPUT_METHOD_SERVICE) as InputMethodManager).showSoftInput(input, 0)
    }

    private fun closeFind() {
        val input = findViewById<EditText>(R.id.wFindInput)
        (getSystemService(Context.INPUT_METHOD_SERVICE) as InputMethodManager).hideSoftInputFromWindow(input.windowToken, 0)
        input.setText(""); web.clearMatches()
        findViewById<View>(R.id.wFindBar).visibility = View.GONE
    }

    override fun onDestroy() { if (::web.isInitialized) web.destroy(); super.onDestroy() }

    companion object {
        fun open(ctx: Context, title: String) = ctx.startActivity(Intent(ctx, WikiActivity::class.java).putExtra("title", title))
    }
}
