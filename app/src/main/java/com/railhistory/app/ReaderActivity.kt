package com.railhistory.app

import android.annotation.SuppressLint
import android.content.Context
import android.content.Intent
import android.graphics.Typeface
import android.os.Build
import android.os.Bundle
import android.os.SystemClock
import android.view.Gravity
import android.view.MotionEvent
import android.util.Log
import android.view.View
import android.webkit.WebResourceRequest
import android.webkit.WebSettings
import android.webkit.WebView
import android.webkit.WebViewClient
import android.view.inputmethod.EditorInfo
import android.view.inputmethod.InputMethodManager
import android.widget.EditText
import android.widget.LinearLayout
import android.widget.ProgressBar
import android.widget.TextView
import android.widget.Toast
import androidx.activity.OnBackPressedCallback
import androidx.appcompat.app.AppCompatActivity
import androidx.core.view.GravityCompat
import androidx.drawerlayout.widget.DrawerLayout
import org.json.JSONArray
import org.json.JSONObject
import org.json.JSONTokener

class ReaderActivity : AppCompatActivity() {
    private lateinit var web: WebView
    private lateinit var store: Store
    private lateinit var article: Article
    private lateinit var star: TextView
    private lateinit var bar: ProgressBar
    private lateinit var drawer: DrawerLayout
    private lateinit var tocList: LinearLayout
    private val zooms = Reading.SIZES
    private var sections: List<Triple<Int, String, String>> = emptyList()
    private var visitRow = -1L
    private val clock = ReadingClock { SystemClock.elapsedRealtime() }
    private var loaded = false
    private lateinit var listen: ReadAloud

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
        // Articles with a place get a map button that opens Places on that article.
        if (article.lat != null) findViewById<TextView>(R.id.btnMap).apply {
            visibility = View.VISIBLE
            setOnClickListener { PlacesActivity.open(this@ReaderActivity, article.id) }
        }
        findViewById<TextView>(R.id.btnMore).setOnClickListener { v ->
            android.widget.PopupMenu(this, v).apply {
                menu.add(0, 1, 0, "Export as Markdown")
                menu.add(0, 3, 1, "Export as HTML")
                menu.add(0, 4, 2, "Export as PDF")
                menu.add(0, 5, 3, "Add to listen queue")
                menu.add(0, 6, 4, "Listen queue (${ListenQueue.ids(this@ReaderActivity).size})…")
                menu.add(0, 7, 5, if (Podcast.exists(this@ReaderActivity, article.id)) "Podcast episode (ready)…" else "Make podcast episode…")
                menu.add(0, 2, 6, "Send feedback")
                setOnMenuItemClickListener {
                    when (it.itemId) {
                        1 -> exportMarkdown()
                        3 -> exportHtml()
                        4 -> Export.printPdf(this@ReaderActivity, web, article.title)
                        5 -> Toast.makeText(this@ReaderActivity, if (ListenQueue.add(this@ReaderActivity, article.id)) "Added. It plays after the current article." else "Already in the listen queue.", Toast.LENGTH_SHORT).show()
                        6 -> showListenQueue()
                        7 -> PodcastActivity.open(this@ReaderActivity, article.id)
                        else -> FeedbackActivity.open(this@ReaderActivity, article.id)
                    }
                    true
                }
            }.show()
        }

        drawer = findViewById(R.id.drawer)
        tocList = findViewById(R.id.tocList)
        drawer.setDrawerLockMode(DrawerLayout.LOCK_MODE_LOCKED_CLOSED)  // unlocked once sections are known
        findViewById<TextView>(R.id.btnContents).setOnClickListener { openContents() }
        drawer.addDrawerListener(object : DrawerLayout.SimpleDrawerListener() {
            override fun onDrawerOpened(drawerView: View) { highlightCurrent() }
        })

        web = findViewById(R.id.web)
        web.addJavascriptInterface(object {
            @android.webkit.JavascriptInterface
            fun open(json: String, index: Int) { runOnUiThread { PhotoViewerActivity.open(this@ReaderActivity, json, index) } }
            @android.webkit.JavascriptInterface
            fun zoomState(open: Boolean) { zoomOpen = open }
        }, "RHPhotos")
        setupFind()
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
            Reading.apply(web, store)
        }

        listen = ReadAloud(this, web, findViewById(R.id.listenBar), findViewById(R.id.listenPlay),
            findViewById(R.id.listenPrev), findViewById(R.id.listenNext), findViewById(R.id.listenSpeed),
            findViewById(R.id.listenVoice), findViewById(R.id.listenStatus)) { runOnUiThread(it) }
        listen.articleId = article.id; listen.articleTitle = article.title
        listen.onTakeOver = { BackgroundListen.stop() }
        // When this article ends, carry on with the next queued one in the background player.
        listen.onArticleFinished = {
            if (ListenQueue.ids(this).isNotEmpty()) { listen.keepCardOnClose = true; listen.close(); BackgroundListen.playNext(this) }
        }
        findViewById<TextView>(R.id.btnListen).setOnClickListener {
            // Android 13+: the lock-screen / shade media card needs notification permission; playback works without it.
            if (Build.VERSION.SDK_INT >= 33 && !listen.isOpen &&
                checkSelfPermission(android.Manifest.permission.POST_NOTIFICATIONS) != android.content.pm.PackageManager.PERMISSION_GRANTED)
                requestPermissions(arrayOf(android.Manifest.permission.POST_NOTIFICATIONS), 77)
            if (!listen.isOpen) BackgroundListen.stop() // only one thing speaks at a time
            listen.toggle()
        }
        findViewById<TextView>(R.id.listenClose).setOnClickListener { listen.close() }

        web.webViewClient = object : WebViewClient() {
            override fun shouldOverrideUrlLoading(view: WebView, request: WebResourceRequest): Boolean {
                val u = request.url
                if (u.scheme == "file") {
                    // Link to another article: show the article sheet (link preview); Read opens it.
                    val m = Regex("/android_asset/articles/([\\w-]+)\\.html$").find(u.path ?: "")
                    val target = m?.groupValues?.get(1)?.let { Catalog.byId(this@ReaderActivity, it) }
                    if (target != null && target.id != article.id) {
                        ArticleSheet.show(this@ReaderActivity, target, "link", article.id, u.fragment)
                        return true
                    }
                    return false
                }
                // Wikipedia links get the live preview card; Read more opens the full article in the app.
                Wiki.titleOf(u)?.let { WikiSheet.show(this@ReaderActivity, it); return true }
                try { startActivity(Intent(Intent.ACTION_VIEW, u)) } catch (_: Exception) {}
                return true
            }

            override fun onPageStarted(view: WebView, url: String, favicon: android.graphics.Bitmap?) {
                Reading.apply(view, store)
            }

            override fun onPageFinished(view: WebView, url: String) {
                Reading.apply(view, store)
                if (loaded) return
                loaded = true
                loadSections()
                installPhotoTap()
                installZoomMaps()
                if (!url.contains("#")) {
                    val y = store.scrollY(article.id)
                    if (y > 0) view.postDelayed({ view.scrollTo(0, y) }, 350)
                }
                screenshotHooks()
            }
        }
        web.setOnScrollChangeListener { _, _, y, _, _ -> bar.progress = (pct(y) * 1000).toInt() }

        onBackPressedDispatcher.addCallback(this, object : OnBackPressedCallback(true) {
            override fun handleOnBackPressed() {
                when {
                    zoomOpen -> web.evaluateJavascript("window.__rhZoomClose&&window.__rhZoomClose()", null)
                    findViewById<View>(R.id.findBar).visibility == View.VISIBLE -> closeFind()
                    drawer.isDrawerOpen(GravityCompat.END) -> drawer.closeDrawer(GravityCompat.END)
                    web.canGoBack() -> web.goBack()
                    else -> finish()
                }
            }
        })

        store.markRead(article.id)
        visitRow = Visits.get(this).start(article.id, intent.getStringExtra("via") ?: "feed", intent.getStringExtra("detail"))
        val anchor = intent.getStringExtra("anchor")
        web.loadUrl(if (anchor.isNullOrEmpty()) article.url else article.url + "#" + anchor)
    }

    // ---- Find in page ----

    private fun setupFind() {
        val bar = findViewById<View>(R.id.findBar)
        val input = findViewById<EditText>(R.id.findInput)
        val count = findViewById<TextView>(R.id.findCount)
        findViewById<TextView>(R.id.btnFind).setOnClickListener { if (bar.visibility == View.VISIBLE) closeFind() else openFind() }
        findViewById<TextView>(R.id.findClose).setOnClickListener { closeFind() }
        findViewById<TextView>(R.id.findNext).setOnClickListener { web.findNext(true) }
        findViewById<TextView>(R.id.findPrev).setOnClickListener { web.findNext(false) }
        input.addTextChangedListener(object : android.text.TextWatcher {
            override fun beforeTextChanged(s: CharSequence?, a: Int, b: Int, c: Int) {}
            override fun onTextChanged(s: CharSequence?, a: Int, b: Int, c: Int) {}
            override fun afterTextChanged(s: android.text.Editable?) {
                val q = s?.toString().orEmpty()
                if (q.isEmpty()) { web.clearMatches(); count.text = "" } else web.findAllAsync(q)
            }
        })
        input.setOnEditorActionListener { _, id, _ ->
            if (id == EditorInfo.IME_ACTION_SEARCH) { web.findNext(true); true } else false
        }
        web.setFindListener { active, total, done ->
            if (!done) return@setFindListener
            count.text = if (input.text.isNullOrEmpty()) "" else if (total == 0) "0" else "${active + 1}/$total"
        }
    }

    private fun openFind(query: String? = null) {
        findViewById<View>(R.id.findBar).visibility = View.VISIBLE
        val input = findViewById<EditText>(R.id.findInput)
        if (query != null) input.setText(query)
        input.requestFocus()
        (getSystemService(Context.INPUT_METHOD_SERVICE) as InputMethodManager).showSoftInput(input, 0)
    }

    private var pendingMd: String? = null
    private val saveMd = registerForActivityResult(androidx.activity.result.contract.ActivityResultContracts.StartActivityForResult()) { r ->
        val uri = r.data?.data
        val md = pendingMd
        if (r.resultCode == RESULT_OK && uri != null && md != null) {
            val ok = runCatching { contentResolver.openOutputStream(uri, "wt")!!.use { it.write(md.toByteArray()) } }.isSuccess
            android.widget.Toast.makeText(this, if (ok) "Saved Markdown" else "Could not save the file", android.widget.Toast.LENGTH_SHORT).show()
        }
    }

    private var pendingHtml: String? = null
    private val saveHtml = registerForActivityResult(androidx.activity.result.contract.ActivityResultContracts.StartActivityForResult()) { r ->
        val uri = r.data?.data
        val h = pendingHtml
        if (r.resultCode == RESULT_OK && uri != null && h != null) {
            val ok = runCatching { contentResolver.openOutputStream(uri, "wt")!!.use { it.write(h.toByteArray()) } }.isSuccess
            android.widget.Toast.makeText(this, if (ok) "Saved HTML" else "Could not save the file", android.widget.Toast.LENGTH_SHORT).show()
        }
    }

    private fun exportHtml() {
        Export.html(web) { h ->
            if (h == null) { android.widget.Toast.makeText(this, "Could not export this article", android.widget.Toast.LENGTH_SHORT).show(); return@html }
            pendingHtml = h
            androidx.appcompat.app.AlertDialog.Builder(this)
                .setTitle("Export as HTML")
                .setMessage("${article.title}\n${h.length / 1024 + 1} KB, single file")
                .setPositiveButton("Save to device") { _, _ ->
                    saveHtml.launch(Export.createDocument(Export.fileName(article.title, "html"), Export.HTML_MIME))
                }
                .setNeutralButton("Share") { _, _ -> Export.share(this, article.title, h) }
                .setNegativeButton("Cancel", null).show()
        }
    }

    private fun exportMarkdown() {
        Export.markdown(web) { md ->
            if (md == null) { android.widget.Toast.makeText(this, "Could not export this article", android.widget.Toast.LENGTH_SHORT).show(); return@markdown }
            pendingMd = md
            androidx.appcompat.app.AlertDialog.Builder(this)
                .setTitle("Export as Markdown")
                .setMessage("${article.title}\n${md.length / 1024 + 1} KB")
                .setPositiveButton("Save to device") { _, _ ->
                    saveMd.launch(Export.createDocument(Export.fileName(article.title, "md"), Export.MD_MIME))
                }
                .setNeutralButton("Share") { _, _ -> Export.share(this, article.title, md) }
                .setNegativeButton("Cancel", null).show()
        }
    }

    private fun closeFind() {
        val input = findViewById<EditText>(R.id.findInput)
        (getSystemService(Context.INPUT_METHOD_SERVICE) as InputMethodManager).hideSoftInputFromWindow(input.windowToken, 0)
        input.setText("")
        web.clearMatches()
        findViewById<View>(R.id.findBar).visibility = View.GONE
    }

    // ---- Zoomable schematic maps ----

    @Volatile private var zoomOpen = false

    /** Tap a map in an article to open it full screen with pinch / double-tap / pan (assets/wiki/zoommap.js). */
    private fun installZoomMaps() {
        val js = runCatching { assets.open("wiki/zoommap.js").bufferedReader().use { it.readText() } }.getOrNull() ?: return
        web.evaluateJavascript(js, null)
        // Screenshot hook: open the Nth map as a reader would.
        intent.getIntExtra("rh.map", -1).takeIf { it >= 0 }?.let { n ->
            val z = intent.getIntExtra("rh.mapZoom", 0)
            web.postDelayed({ web.evaluateJavascript("window.__rhZoomOpen&&window.__rhZoomOpen($n)", null) }, 1500)
            if (z > 0) web.postDelayed({
                web.evaluateJavascript("(function(){var b=document.querySelector('#rh-zm [data-z=in]');for(var i=0;i<$z;i++)b&&b.click();})()", null)
            }, 2500)
        }
    }

    // ---- Photo viewer ----

    /** Tapping any Commons photo (inline or in the Gallery) opens the full-screen viewer on that photo. */
    private fun installPhotoTap() {
        val js = """(function(){if(window.__rhPhotos)return;window.__rhPhotos=1;
            function info(f){var img=f.querySelector('img');var cap=f.querySelector('figcaption');var cr=cap&&cap.querySelector('.credit');
              var capText='';if(cap){var c=cap.cloneNode(true);var x=c.querySelector('.credit');if(x)x.remove();capText=c.textContent.replace(/\s+/g,' ').trim();}
              var author='',lic='',licUrl='',page='';
              if(cr){var as=cr.querySelectorAll('a');page=as.length?as[as.length-1].href:'';if(as.length>1){lic=as[0].textContent;licUrl=as[0].href;}
                var t=cr.firstChild?cr.firstChild.textContent.replace(/\s+/g,' ').trim():'';
                if(lic){author=t.replace(/\.\s*$/,'');}else{t=t.replace(/\.\s*$/,'');var k=t.lastIndexOf('. ');if(k>0){author=t.slice(0,k);lic=t.slice(k+2);}else{author=t;}}}
              return {src:img.currentSrc||img.src,caption:capText,author:author,licence:lic,licenceUrl:licUrl,page:page};}
            document.addEventListener('click',function(e){var im=e.target.closest&&e.target.closest('figure.photo img');if(!im)return;
              var figs=[].slice.call(document.querySelectorAll('figure.photo')).filter(function(f){return !f.classList.contains('off')&&f.querySelector('img');});
              var f=im.closest('figure.photo');var i=figs.indexOf(f);if(i<0)return;e.preventDefault();
              RHPhotos.open(JSON.stringify(figs.map(info)),i);},true);})()"""
        web.evaluateJavascript(js, null)
    }

    // ---- Contents drawer ----

    private fun loadSections() {
        val js = """(function(){var hs=[].slice.call(document.querySelectorAll('h2,h3')).filter(function(h){
            return !h.closest('.infobox,.toc,figure,table') && h.textContent.trim();});
            return JSON.stringify(hs.map(function(h,i){if(!h.id)h.id='rh-sec-'+i;
            return [h.tagName=='H3'?3:2,h.id,h.textContent.replace(/\s+/g,' ').trim()];}));})()"""
        web.evaluateJavascript(js) { res ->
            val arr = runCatching { JSONArray(JSONTokener(res).nextValue() as String) }.getOrNull() ?: return@evaluateJavascript
            sections = (0 until arr.length()).map { i ->
                val e = arr.getJSONArray(i); Triple(e.getInt(0), e.getString(1), e.getString(2))
            }
            buildContents()
        }
    }

    private fun buildContents() {
        tocList.removeAllViews()
        val btn = findViewById<TextView>(R.id.btnContents)
        if (sections.isEmpty()) { btn.visibility = View.GONE; return }
        btn.visibility = View.VISIBLE
        drawer.setDrawerLockMode(DrawerLayout.LOCK_MODE_UNLOCKED)
        tocList.addView(row(1, "", article.title))
        sections.forEach { (lvl, id, text) -> tocList.addView(row(lvl, id, text)) }
    }

    private fun row(level: Int, id: String, text: String): TextView {
        val dp = resources.displayMetrics.density
        val tv = TextView(this)
        tv.text = text
        tv.tag = id
        tv.gravity = Gravity.CENTER_VERTICAL
        tv.minHeight = (44 * dp).toInt()
        val start = when (level) { 3 -> 36; else -> 20 }
        tv.setPadding((start * dp).toInt(), (8 * dp).toInt(), (20 * dp).toInt(), (8 * dp).toInt())
        tv.textSize = when (level) { 1 -> 17f; 2 -> 16f; else -> 14.5f }
        if (level == 1) tv.typeface = Typeface.SERIF
        tv.setTextColor(getColor(if (level == 3) R.color.ink2 else R.color.ink))
        val out = android.util.TypedValue()
        theme.resolveAttribute(android.R.attr.selectableItemBackground, out, true)
        tv.setBackgroundResource(out.resourceId)
        tv.setOnClickListener {
            drawer.closeDrawer(GravityCompat.END)
            if (id.isEmpty()) web.scrollTo(0, 0)
            else web.evaluateJavascript(Reading.gotoJs(id), null)
        }
        return tv
    }

    private fun openContents() {
        if (sections.isNotEmpty()) drawer.openDrawer(GravityCompat.END)
    }

    /** Marks the section currently at the top of the page. */
    private fun highlightCurrent() {
        val js = """(function(){var c='';var hs=document.querySelectorAll('h2[id],h3[id]');
            for(var i=0;i<hs.length;i++){if(hs[i].getBoundingClientRect().top<140)c=hs[i].id;}return c;})()"""
        web.evaluateJavascript(js) { res ->
            val cur = runCatching { JSONTokener(res).nextValue() as String }.getOrDefault("")
            for (i in 0 until tocList.childCount) {
                val tv = tocList.getChildAt(i) as TextView
                val id = tv.tag as String
                val on = id == cur || (cur.isEmpty() && id.isEmpty())
                tv.setTextColor(getColor(if (on) R.color.accent else if (sections.firstOrNull { it.second == id }?.first == 3) R.color.ink2 else R.color.ink))
                tv.setTypeface(if (id.isEmpty()) Typeface.SERIF else Typeface.DEFAULT, if (on) Typeface.BOLD else Typeface.NORMAL)
                if (on) findViewById<View>(R.id.tocScroll).post { (findViewById<View>(R.id.tocScroll) as android.widget.ScrollView).smoothScrollTo(0, maxOf(0, tv.top - tv.height * 2)) }
            }
        }
    }

    // ---- Screenshot hooks (used by the emulator CI job via MainActivity extras) ----

    private fun screenshotHooks() {
        if (intent.getBooleanExtra("rh.contents", false)) {
            web.postDelayed({
                web.evaluateJavascript("(function(){var h=document.querySelectorAll('h2[id]');if(h[1])h[1].scrollIntoView();})()", null)
                web.postDelayed({ openContents() }, 600)
            }, 800)
        }
        // Contents check: open the drawer and tap row N exactly as a reader would; logs where the heading ended up.
        intent.getIntExtra("rh.tocJump", -1).takeIf { it >= 0 }?.let { n ->
            web.postDelayed({
                openContents()
                web.postDelayed({
                    val row = tocList.getChildAt(n.coerceAtMost(tocList.childCount - 1))
                    val id = row.tag as String
                    row.performClick()
                    web.postDelayed({
                        web.evaluateJavascript("(function(){var e=document.getElementById(" + JSONObject.quote(id) + ");return JSON.stringify([window.pageYOffset,e?Math.round(e.getBoundingClientRect().top):null,document.documentElement.scrollHeight]);})()") {
                            Log.i("RHReader", "tocJump n=$n id=$id [scrollY,headingTop,height]=$it")
                        }
                    }, 1500)
                }, 700)
            }, 1500)
        }
        // Photo viewer check: tap the Nth photo in the article.
        intent.getIntExtra("rh.photo", -1).takeIf { it >= 0 }?.let { n ->
            web.postDelayed({
                web.evaluateJavascript("(function(){var f=document.querySelectorAll('figure.photo img')[$n];if(f){f.scrollIntoView({behavior:'instant',block:'center'});setTimeout(function(){f.click();},400);}})()", null)
            }, 2500)
        }
        intent.getStringExtra("rh.find")?.let { q -> web.postDelayed({ openFind(q) }, 1000) }
        if (intent.getBooleanExtra("rh.listen", false)) web.postDelayed({ listen.toggle() }, 1200)
        if (intent.getBooleanExtra("rh.tapWiki", false)) {
            web.postDelayed({
                web.evaluateJavascript(
                    "(function(){var a=document.querySelector('a[href*=\"wikipedia.org/wiki/\"]');" +
                        "if(!a)return;a.scrollIntoView({block:'center'});a.style.outline='2px solid #c96';" +
                        "setTimeout(function(){a.click();},700);})()", null)
            }, 800)
        }
        if (intent.getBooleanExtra("rh.tapLink", false)) {
            // Scroll to the first in-text article link, mark it, and click it as a reader would.
            web.postDelayed({
                web.evaluateJavascript(
                    "(function(){var a=document.querySelector('.wrap p a.rh')||document.querySelector('a.rh');" +
                        "if(!a)return;a.scrollIntoView({block:'center'});a.style.outline='2px solid #c96';" +
                        "setTimeout(function(){a.click();},700);})()", null)
            }, 800)
        }
    }

    // ---- Reading time ----

    override fun dispatchTouchEvent(ev: MotionEvent): Boolean {
        clock.touch()
        return super.dispatchTouchEvent(ev)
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
            clock.pause()
            Visits.get(this).setSeconds(visitRow, clock.totalMs / 1000)
        }
    }

    override fun onResume() {
        super.onResume()
        if (::web.isInitialized) Reading.apply(web, store)
        if (::web.isInitialized) {
            web.onResume()
            clock.resume()
            updateStar()
        }
    }

    override fun onDestroy() {
        if (::listen.isInitialized) {
            // Leaving the article while it is being read: keep it playing in the background player.
            val carryOn = listen.isOpen && listen.isPlaying && !isChangingConfigurations
            val at = listen.currentIndex
            if (carryOn) listen.keepCardOnClose = true
            listen.shutdown()
            if (carryOn) BackgroundListen.start(this, article.id, at)
        }
        if (::web.isInitialized) web.destroy()
        super.onDestroy()
    }

    private fun showListenQueue() {
        val ids = ListenQueue.ids(this)
        val b = android.app.AlertDialog.Builder(this).setTitle("Listen queue")
        if (ids.isEmpty()) {
            b.setMessage("Empty. Use \"Add to listen queue\" in an article's menu. Queued articles play one after another, even with the screen off.")
                .setPositiveButton("OK", null)
        } else {
            val titles = ids.map { PodcastJobs.title(this, it) }.toTypedArray()
            b.setItems(titles) { _, i -> ListenQueue.remove(this, ids[i]); Toast.makeText(this, "Removed", Toast.LENGTH_SHORT).show() }
                .setPositiveButton("Play now") { _, _ -> listen.close(); BackgroundListen.playNext(this) }
                .setNeutralButton("Clear all") { _, _ -> ListenQueue.clear(this) }
                .setNegativeButton("Close", null)
            b.setTitle("Listen queue · tap one to remove")
        }
        b.show()
    }

    companion object {
        fun open(ctx: Context, id: String, via: String, detail: String? = null, anchor: String? = null, extras: Bundle? = null) {
            val i = Intent(ctx, ReaderActivity::class.java).putExtra("id", id).putExtra("via", via)
            if (detail != null) i.putExtra("detail", detail)
            if (!anchor.isNullOrEmpty()) i.putExtra("anchor", anchor)
            if (extras != null) i.putExtras(extras)
            ctx.startActivity(i)
        }
    }
}
