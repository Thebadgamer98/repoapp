package com.railhistory.app

import android.app.Activity
import android.graphics.Color
import android.graphics.Typeface
import android.graphics.drawable.GradientDrawable
import android.view.LayoutInflater
import android.view.View
import android.view.ViewGroup
import android.widget.FrameLayout
import android.widget.ImageView
import android.widget.LinearLayout
import android.widget.TextView
import androidx.core.widget.NestedScrollView
import com.google.android.material.bottomsheet.BottomSheetBehavior
import com.google.android.material.bottomsheet.BottomSheetDialog
import java.time.format.DateTimeFormatter
import java.util.Locale

/**
 * Popup for a town or city name tapped on the Places map. Same sheet as articles; filled from
 * Wikipedia (summary) and Wikidata (population, area, founding), both cached on the device with
 * an offline fallback in [Wiki]. The "In this app" part is local and always works offline.
 */
object SettlementSheet {
    /**
     * Opens the town popup. When our own articles pin the same place the sheet becomes a small pager:
     * the town page first, then one page per article, swiped left and right (or picked from the chips on top).
     */
    fun show(act: Activity, name: String, lat: Double, lon: Double, articles: List<Article>, startPage: Int = 0): BottomSheetDialog {
        val dlg = BottomSheetDialog(act)
        val ms = Settlements.mentions(articles, name, lat, lon)
        val pager = SwipePages(act)
        val scroll = NestedScrollView(act); scroll.addView(pager)
        dlg.setContentView(scroll)
        dlg.findViewById<FrameLayout>(com.google.android.material.R.id.design_bottom_sheet)?.setBackgroundColor(Color.TRANSPARENT)
        val inflater = LayoutInflater.from(act)
        val townPage = inflater.inflate(R.layout.sheet_article, null)
        pager.add(townPage)
        bindTown(act, dlg, townPage, name, lat, lon, ms)
        val expands = ArrayList<() -> Unit>()
        val pages = arrayListOf(townPage)
        for (m in ms) {
            val pv = inflater.inflate(R.layout.sheet_article, null)
            pager.add(pv); pages.add(pv)
            expands.add(ArticleSheet.bind(act, dlg, pv, m.article, "places", name, m.place.section) {})
        }
        if (pages.size > 1) {
            val labels = listOf(name) + ms.map { it.article.title }
            pages.forEachIndexed { pi, pv -> tabs(act, pv, labels, pi) { pager.goTo(it) } }
        }
        dlg.behavior.peekHeight = (act.resources.displayMetrics.heightPixels * 0.55).toInt()
        dlg.behavior.state = BottomSheetBehavior.STATE_COLLAPSED
        dlg.behavior.addBottomSheetCallback(object : BottomSheetBehavior.BottomSheetCallback() {
            override fun onStateChanged(sheet: View, state: Int) { if (state == BottomSheetBehavior.STATE_EXPANDED) expands.forEach { it() } }
            override fun onSlide(sheet: View, offset: Float) {}
        })
        dlg.window?.let { w ->
            val orig = w.callback
            w.callback = object : android.view.Window.Callback by orig {
                override fun dispatchTouchEvent(event: android.view.MotionEvent): Boolean { pager.windowTouch(event); return orig.dispatchTouchEvent(event) }
            }
        }
        dlg.show()
        if (startPage in 1 until pager.count) pager.goTo(startPage, false)
        return dlg
    }

    /** Chips along the top of a page: the town and each article, the current one filled. Tapping a chip jumps there. */
    private fun tabs(act: Activity, page: View, labels: List<String>, current: Int, go: (Int) -> Unit) {
        val dp = act.resources.displayMetrics.density
        page.findViewById<View>(R.id.sheetTabsScroll).visibility = View.VISIBLE
        val row = page.findViewById<LinearLayout>(R.id.sheetTabs)
        labels.forEachIndexed { i, l ->
            val t = TextView(act).apply {
                text = if (l.length > 24) l.take(23) + "…" else l
                textSize = 13f; maxLines = 1
                setPadding((14 * dp).toInt(), (6 * dp).toInt(), (14 * dp).toInt(), (6 * dp).toInt())
                setBackgroundResource(if (i == current) R.drawable.bg_chip_on else R.drawable.bg_chip)
                setTextColor(if (i == current) Color.WHITE else act.getColor(R.color.ink))
                setOnClickListener { go(i) }
            }
            row.addView(t, LinearLayout.LayoutParams(ViewGroup.LayoutParams.WRAP_CONTENT, ViewGroup.LayoutParams.WRAP_CONTENT).apply { if (i > 0) marginStart = (8 * dp).toInt() })
        }
    }

    private fun bindTown(act: Activity, dlg: BottomSheetDialog, v: View, name: String, lat: Double, lon: Double, ms: List<Settlements.Mention>) {
        val dp = act.resources.displayMetrics.density
        val tile = v.findViewById<TextView>(R.id.sheetTile)
        tile.background = GradientDrawable().apply { cornerRadius = 12 * dp; setColor(0xFF54595D.toInt()) }
        tile.text = name.firstOrNull { it.isLetterOrDigit() }?.uppercase() ?: "•"
        val titleV = v.findViewById<TextView>(R.id.sheetTitle)
        val desc = v.findViewById<TextView>(R.id.sheetDesc)
        val meta = v.findViewById<TextView>(R.id.sheetMeta)
        val lead = v.findViewById<TextView>(R.id.sheetLead)
        val read = v.findViewById<TextView>(R.id.sheetRead)
        val browser = v.findViewById<TextView>(R.id.sheetSave)
        val share = v.findViewById<TextView>(R.id.sheetShare)
        val extra = v.findViewById<LinearLayout>(R.id.sheetExtra)
        v.findViewById<View>(R.id.sheetList).visibility = View.GONE
        v.findViewById<View>(R.id.sheetFade).visibility = View.GONE
        titleV.text = name
        desc.text = ""; meta.text = "Town or city · Wikipedia"
        lead.text = "Looking up " + name + " on Wikipedia…"
        read.text = "Read more"; browser.text = "Browser ↗"; share.text = "↗ Share"
        read.alpha = 0.5f

        var page: String? = null
        var wikiTitle: String? = null
        browser.setOnClickListener { page?.let { WikiUi.browse(act, it) } }
        share.setOnClickListener { page?.let { WikiSheet.shareText(act, wikiTitle ?: name, it) } }
        read.setOnClickListener { wikiTitle?.let { t -> dlg.dismiss(); WikiActivity.open(act, t) } }

        // Dated events from the articles pinned here (local, instant, offline). The articles themselves are the other pages.
        if (ms.isNotEmpty()) {
            val ev = Settlements.events(Events.load(act), ms, name)
            extra.visibility = View.VISIBLE
            extra.addView(header(act, "Swipe for our articles"))
            extra.addView(text(act, ms.joinToString(" · ") { it.article.title }, 14f, R.color.ink2))
            if (ev.isNotEmpty()) {
                extra.addView(header(act, "Dated events"))
                val f = DateTimeFormatter.ofPattern("d MMM yyyy", Locale.ENGLISH)
                for (e in ev) {
                    val d = if (e.date.monthValue == 1 && e.date.dayOfMonth == 1) "${e.date.year}" else e.date.format(f)
                    extra.addView(text(act, "$d · ${e.text}", 14f, R.color.ink2).apply { setPadding(0, (4 * dp).toInt(), 0, (4 * dp).toInt()) })
                }
            }
        }
        val range = Settlements.eraRange(ms.map { it.article.era })

        fun noPage(msg: String) { lead.text = msg + if (ms.isNotEmpty()) " Swipe for what our articles say about " + name + "." else "" }

        Wiki.near(act, lat, lon, 10000) { nr ->
            if (!dlg.isShowing) return@near
            when (nr) {
                is Wiki.Res.Ok -> {
                    val hit = Settlements.pick(name, nr.v)
                    if (hit == null) { noPage("No Wikipedia page for \"$name\" was found at this spot."); return@near }
                    loadSummary(act, dlg, hit.title, v, range, ::noPage) { s -> wikiTitle = s.title; page = s.pageUrl }
                }
                Wiki.Res.NotFound -> noPage("No Wikipedia page for \"$name\" was found at this spot.")
                Wiki.Res.Offline -> noPage("You're offline, so Wikipedia details for this place aren't available. Places you have looked at before are kept for a day.")
            }
        }
    }

    private fun loadSummary(act: Activity, dlg: BottomSheetDialog, title: String, v: View, range: Pair<Int, Int>?,
                            fail: (String) -> Unit, got: (Wiki.Summary) -> Unit) {
        val titleV = v.findViewById<TextView>(R.id.sheetTitle)
        val desc = v.findViewById<TextView>(R.id.sheetDesc)
        val meta = v.findViewById<TextView>(R.id.sheetMeta)
        val lead = v.findViewById<TextView>(R.id.sheetLead)
        val read = v.findViewById<TextView>(R.id.sheetRead)
        val attr = v.findViewById<TextView>(R.id.sheetAttr)
        val credit = v.findViewById<TextView>(R.id.sheetCredit)
        val thumb = v.findViewById<ImageView>(R.id.sheetThumb)
        val tile = v.findViewById<TextView>(R.id.sheetTile)
        val facts = v.findViewById<LinearLayout>(R.id.sheetFacts)
        Wiki.summary(act, title) { r ->
            if (!dlg.isShowing) return@summary
            when (r) {
                is Wiki.Res.Ok -> {
                    val s = r.v
                    got(s)
                    titleV.text = s.title
                    desc.text = s.description ?: ""
                    meta.text = "Wikipedia" + if (r.stale) " · saved copy" else ""
                    lead.text = s.extract
                    read.alpha = 1f
                    attr.visibility = View.VISIBLE
                    WikiUi.linkify(attr, WikiUi.attribution(s.title))
                    s.thumb?.let { u -> Wiki.image(act, u) { b ->
                        if (b != null && dlg.isShowing) { thumb.setImageBitmap(b); thumb.visibility = View.VISIBLE; tile.text = "" }
                    } }
                    (s.original ?: s.thumb)?.let { Wiki.fileOf(it) }?.let { f ->
                        Wiki.credits(act, listOf(f)) { cr ->
                            val c = (cr as? Wiki.Res.Ok)?.v?.firstOrNull()
                                ?: Wiki.Credit(f, "see the file page", "Image details", "https://commons.wikimedia.org/wiki/" + android.net.Uri.encode("File:" + f.replace(' ', '_'), "_(),:'"))
                            credit.visibility = View.VISIBLE
                            WikiUi.linkify(credit, WikiUi.creditLine(c))
                        }
                    }
                    // Wikidata (with census history) and the infobox (fills gaps) are asked together; the sheet fills when both answer.
                    var wd: Settlements.Facts? = null; var ib: Settlements.Facts? = null
                    var pending = if (s.qid != null) 2 else 1
                    fun one() { if (--pending == 0 && dlg.isShowing) fillFacts(act, facts, Settlements.combine(wd, ib, Settlements.foundedFromText(s.extract)), range) }
                    s.qid?.let { q -> Wiki.wikidataClaims(act, q) { cr -> (cr as? Wiki.Res.Ok)?.let { wd = runCatching { Settlements.parse(it.v) }.getOrNull() }; one() } }
                    Wiki.leadWikitext(act, s.title) { wr -> (wr as? Wiki.Res.Ok)?.let { ib = runCatching { Settlements.infobox(it.v) }.getOrNull() }; one() }
                }
                Wiki.Res.NotFound -> fail("Wikipedia has no page called \"$title\".")
                Wiki.Res.Offline -> fail("You're offline, so Wikipedia details for this place aren't available. Places you have looked at before are kept for a day.")
            }
        }
    }

    private fun fillFacts(act: Activity, box: LinearLayout, f: Settlements.Facts, range: Pair<Int, Int>?) {
        val dp = act.resources.displayMetrics.density
        fun row(cells: List<Triple<String, String, String?>>, serif: Boolean = true): LinearLayout {
            val row = LinearLayout(act).apply { orientation = LinearLayout.HORIZONTAL }
            cells.forEachIndexed { i, (value, label, note) ->
                val col = LinearLayout(act).apply { orientation = LinearLayout.VERTICAL }
                col.layoutParams = LinearLayout.LayoutParams(0, ViewGroup.LayoutParams.WRAP_CONTENT, 1f).apply { if (i > 0) marginStart = (12 * dp).toInt() }
                col.addView(text(act, value, if (serif) 16f else 14f, R.color.ink).apply { typeface = Typeface.SERIF })
                col.addView(text(act, if (note != null) "$label ($note)" else label, 12f, R.color.muted))
                row.addView(col)
            }
            return row
        }
        val cells = ArrayList<Triple<String, String, String?>>()   // value, label, small note
        Settlements.populationText(f)?.let { cells.add(Triple(it, "Population", Settlements.popNote(f))) }
        f.areaKm2?.let { cells.add(Triple(Settlements.areaText(it), "Area", null)) }
        f.founded?.let { cells.add(Triple(it, f.foundedLabel, null)) }
        val hist = if (range != null) Settlements.relevantHistory(f.history, range) else emptyList()
        if (cells.isEmpty() && hist.isEmpty()) return
        box.removeAllViews()
        if (cells.isNotEmpty()) box.addView(row(cells))
        if (hist.isNotEmpty()) {
            box.addView(text(act, "Population in the years of our article (" + range!!.first + "–" + (if (range.second >= java.time.Year.now().value) "present" else "" + range.second) + ")", 12f, R.color.muted)
                .apply { setPadding(0, (14 * dp).toInt(), 0, (4 * dp).toInt()) })
            box.addView(row(hist.map { Triple(String.format(Locale.US, "%,d", it.second), "" + it.first, null) }, serif = false))
        } else if (range != null) {
            box.addView(text(act, "No earlier population figures were found for this place.", 12f, R.color.muted).apply { setPadding(0, (10 * dp).toInt(), 0, 0) })
        }
        box.visibility = View.VISIBLE
    }

    private fun header(act: Activity, s: String) = text(act, s.uppercase(Locale.ROOT), 12f, R.color.accent).apply {
        typeface = Typeface.DEFAULT_BOLD; letterSpacing = 0.06f
        setPadding(0, (10 * act.resources.displayMetrics.density).toInt(), 0, (4 * act.resources.displayMetrics.density).toInt())
    }

    private fun text(act: Activity, s: String, sp: Float, color: Int) = TextView(act).apply {
        text = s; textSize = sp; setTextColor(act.getColor(color))
    }
}
