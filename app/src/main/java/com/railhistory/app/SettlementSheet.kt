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
    fun show(act: Activity, name: String, lat: Double, lon: Double, articles: List<Article>): BottomSheetDialog {
        val dlg = BottomSheetDialog(act)
        val v = LayoutInflater.from(act).inflate(R.layout.sheet_article, null)
        val scroll = NestedScrollView(act); scroll.addView(v)
        dlg.setContentView(scroll)
        dlg.findViewById<FrameLayout>(com.google.android.material.R.id.design_bottom_sheet)?.setBackgroundColor(Color.TRANSPARENT)
        val dp = act.resources.displayMetrics.density

        val tile = v.findViewById<TextView>(R.id.sheetTile)
        val thumb = v.findViewById<ImageView>(R.id.sheetThumb)
        tile.background = GradientDrawable().apply { cornerRadius = 12 * dp; setColor(0xFF54595D.toInt()) }
        tile.text = name.firstOrNull { it.isLetterOrDigit() }?.uppercase() ?: "•"
        val titleV = v.findViewById<TextView>(R.id.sheetTitle)
        val desc = v.findViewById<TextView>(R.id.sheetDesc)
        val meta = v.findViewById<TextView>(R.id.sheetMeta)
        val lead = v.findViewById<TextView>(R.id.sheetLead)
        val read = v.findViewById<TextView>(R.id.sheetRead)
        val browser = v.findViewById<TextView>(R.id.sheetSave)
        val share = v.findViewById<TextView>(R.id.sheetShare)
        val attr = v.findViewById<TextView>(R.id.sheetAttr)
        val facts = v.findViewById<LinearLayout>(R.id.sheetFacts)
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

        // Our own articles and dated events at this place (local, instant, offline).
        val ms = Settlements.mentions(articles, name, lat, lon)
        if (ms.isNotEmpty()) {
            extra.visibility = View.VISIBLE
            extra.addView(header(act, "In this app"))
            for (m in ms) extra.addView(articleRow(act, m, name, dlg))
            val ev = Settlements.events(Events.load(act), ms, name)
            if (ev.isNotEmpty()) {
                extra.addView(header(act, "Dated events"))
                val f = DateTimeFormatter.ofPattern("d MMM yyyy", Locale.ENGLISH)
                for (e in ev) {
                    val d = if (e.date.monthValue == 1 && e.date.dayOfMonth == 1) "${e.date.year}" else e.date.format(f)
                    extra.addView(text(act, "$d · ${e.text}", 14f, R.color.ink2).apply { setPadding(0, (4 * dp).toInt(), 0, (4 * dp).toInt()) })
                }
            }
        }

        dlg.behavior.peekHeight = (act.resources.displayMetrics.heightPixels * 0.55).toInt()
        dlg.behavior.state = BottomSheetBehavior.STATE_COLLAPSED
        dlg.show()

        fun noPage(msg: String) {
            lead.text = msg
            if (ms.isNotEmpty()) lead.text = msg + " What our articles say about " + name + " is below."
        }

        Wiki.near(act, lat, lon, 10000) { nr ->
            if (!dlg.isShowing) return@near
            when (nr) {
                is Wiki.Res.Ok -> {
                    val hit = Settlements.pick(name, nr.v)
                    if (hit == null) { noPage("No Wikipedia page for \"$name\" was found at this spot."); return@near }
                    loadSummary(act, dlg, hit.title, ms.isNotEmpty(), v, ::noPage) { s, stale ->
                        wikiTitle = s.title; page = s.pageUrl
                    }
                }
                Wiki.Res.NotFound -> noPage("No Wikipedia page for \"$name\" was found at this spot.")
                Wiki.Res.Offline -> noPage("You're offline, so Wikipedia details for this place aren't available. Places you have looked at before are kept for a day.")
            }
        }
        return dlg
    }

    private fun loadSummary(act: Activity, dlg: BottomSheetDialog, title: String, hasLocal: Boolean, v: View,
                            fail: (String) -> Unit, got: (Wiki.Summary, Boolean) -> Unit) {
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
                    got(s, r.stale)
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
                    s.qid?.let { q -> Wiki.wikidataClaims(act, q) { cr ->
                        if (cr is Wiki.Res.Ok && dlg.isShowing) fillFacts(act, facts, Settlements.parse(cr.v))
                    } }
                }
                Wiki.Res.NotFound -> fail("Wikipedia has no page called \"$title\".")
                Wiki.Res.Offline -> fail("You're offline, so Wikipedia details for this place aren't available. Places you have looked at before are kept for a day.")
            }
        }
    }

    private fun fillFacts(act: Activity, row: LinearLayout, f: Settlements.Facts) {
        val cells = ArrayList<Triple<String, String, String?>>()   // value, label, small note
        Settlements.populationText(f)?.let { cells.add(Triple(it, "Population", Settlements.popNote(f))) }
        f.areaKm2?.let { cells.add(Triple(Settlements.areaText(it), "Area", null)) }
        f.founded?.let { cells.add(Triple(it, f.foundedLabel, null)) }
        if (cells.isEmpty()) return
        val dp = act.resources.displayMetrics.density
        row.removeAllViews()
        cells.forEachIndexed { i, (value, label, note) ->
            val col = LinearLayout(act).apply { orientation = LinearLayout.VERTICAL }
            col.layoutParams = LinearLayout.LayoutParams(0, ViewGroup.LayoutParams.WRAP_CONTENT, 1f).apply { if (i > 0) marginStart = (14 * dp).toInt() }
            col.addView(text(act, value, 16f, R.color.ink).apply { typeface = Typeface.SERIF })
            col.addView(text(act, if (note != null) "$label ($note)" else label, 12f, R.color.muted))
            row.addView(col)
        }
        row.visibility = View.VISIBLE
    }

    private fun header(act: Activity, s: String) = text(act, s.uppercase(Locale.ROOT), 12f, R.color.accent).apply {
        typeface = Typeface.DEFAULT_BOLD; letterSpacing = 0.06f
        setPadding(0, (10 * act.resources.displayMetrics.density).toInt(), 0, (4 * act.resources.displayMetrics.density).toInt())
    }

    private fun articleRow(act: Activity, m: Settlements.Mention, name: String, dlg: BottomSheetDialog): View {
        val dp = act.resources.displayMetrics.density
        val a = m.article
        return LinearLayout(act).apply {
            orientation = LinearLayout.VERTICAL
            setPadding(0, (6 * dp).toInt(), 0, (6 * dp).toInt())
            addView(text(act, a.title, 16f, R.color.ink).apply { typeface = Typeface.SERIF })
            addView(text(act, listOf(a.subtitle, a.era).filter { it.isNotBlank() }.joinToString(" · "), 13f, R.color.muted))
            addView(text(act, "Open the part about " + name + " ›", 13f, R.color.accent))
            setOnClickListener { dlg.dismiss(); ReaderActivity.open(act, a.id, "places", name, m.place.section) }
        }
    }

    private fun text(act: Activity, s: String, sp: Float, color: Int) = TextView(act).apply {
        text = s; textSize = sp; setTextColor(act.getColor(color))
    }
}
