package com.railhistory.app

import android.app.Activity
import android.graphics.Color
import android.graphics.drawable.GradientDrawable
import android.view.LayoutInflater
import android.view.View
import android.widget.FrameLayout
import android.widget.ImageView
import android.widget.TextView
import androidx.core.widget.NestedScrollView
import com.google.android.material.bottomsheet.BottomSheetBehavior
import com.google.android.material.bottomsheet.BottomSheetDialog

/**
 * Link preview for a Wikipedia page: same sheet as ArticleSheet, filled from the live
 * page/summary API. Read more opens the full article in the app (WikiActivity); the
 * second button opens the page in the browser.
 */
object WikiSheet {
    fun show(act: Activity, title: String, thumbHint: String? = null) {
        val dlg = BottomSheetDialog(act)
        val v = LayoutInflater.from(act).inflate(R.layout.sheet_article, null)
        val scroll = NestedScrollView(act); scroll.addView(v)
        dlg.setContentView(scroll)
        dlg.findViewById<FrameLayout>(com.google.android.material.R.id.design_bottom_sheet)?.setBackgroundColor(Color.TRANSPARENT)
        val dp = act.resources.displayMetrics.density

        val tile = v.findViewById<TextView>(R.id.sheetTile)
        val thumb = v.findViewById<ImageView>(R.id.sheetThumb)
        tile.background = GradientDrawable().apply { cornerRadius = 12 * dp; setColor(0xFF54595D.toInt()) }
        tile.text = "W"
        val titleV = v.findViewById<TextView>(R.id.sheetTitle)
        val desc = v.findViewById<TextView>(R.id.sheetDesc)
        val meta = v.findViewById<TextView>(R.id.sheetMeta)
        val lead = v.findViewById<TextView>(R.id.sheetLead)
        val read = v.findViewById<TextView>(R.id.sheetRead)
        val browser = v.findViewById<TextView>(R.id.sheetSave)
        val share = v.findViewById<TextView>(R.id.sheetShare)
        v.findViewById<View>(R.id.sheetList).visibility = View.GONE
        v.findViewById<View>(R.id.sheetFade).visibility = View.GONE
        titleV.text = title
        desc.text = ""; meta.text = "Wikipedia"
        lead.text = "Loading from Wikipedia…"
        read.text = "Read more"
        browser.text = "Browser ↗"
        share.text = "↗ Share"
        val attr = v.findViewById<TextView>(R.id.sheetAttr)
        val credit = v.findViewById<TextView>(R.id.sheetCredit)
        WikiUi.linkify(attr, WikiUi.attribution(title))
        read.alpha = 0.5f

        var page = Wiki.pageUrl(title)
        browser.setOnClickListener { WikiUi.browse(act, page) }
        share.setOnClickListener { shareText(act, title, page) }
        read.setOnClickListener { dlg.dismiss(); WikiActivity.open(act, title) }
        dlg.behavior.peekHeight = (act.resources.displayMetrics.heightPixels * 0.55).toInt()
        dlg.behavior.state = BottomSheetBehavior.STATE_COLLAPSED
        dlg.show()

        Wiki.summary(act, title) { r ->
            if (!dlg.isShowing) return@summary
            when (r) {
                is Wiki.Res.Ok -> {
                    val s = r.v
                    page = s.pageUrl
                    titleV.text = s.title
                    desc.text = s.description ?: ""
                    meta.text = "Wikipedia" + if (r.stale) " · saved copy" else ""
                    lead.text = s.extract
                    read.alpha = 1f
                    WikiUi.linkify(attr, WikiUi.attribution(s.title))
                    read.setOnClickListener { dlg.dismiss(); WikiActivity.open(act, s.title) }
                    s.thumb?.let { u -> Wiki.image(act, u) { b ->
                        if (b != null && dlg.isShowing) { thumb.setImageBitmap(b); thumb.visibility = View.VISIBLE; tile.text = "" }
                    } }
                    (s.original ?: s.thumb)?.let { Wiki.fileOf(it) }?.let { f ->
                        Wiki.credits(act, listOf(f)) { cr ->
                            val c = (cr as? Wiki.Res.Ok)?.v?.firstOrNull()
                                ?: Wiki.Credit(f, "see the file page", "Image details", "https://commons.wikimedia.org/wiki/" + android.net.Uri.encode("File:" + f.replace(' ', '_'), "_(),:'"))
                            WikiUi.linkify(credit, WikiUi.creditLine(c))
                        }
                    }
                }
                Wiki.Res.NotFound -> {
                    lead.text = "Wikipedia has no page called \"$title\"."
                    attr.visibility = View.GONE
                }
                Wiki.Res.Offline -> {
                    lead.text = "You're offline, so this Wikipedia preview isn't available. Pages you have opened before are kept for a day."
                    attr.visibility = View.GONE
                }
            }
        }
    }

    fun shareText(act: Activity, title: String, url: String) {
        val i = android.content.Intent(android.content.Intent.ACTION_SEND).setType("text/plain")
            .putExtra(android.content.Intent.EXTRA_SUBJECT, title).putExtra(android.content.Intent.EXTRA_TEXT, "$title – Wikipedia\n$url")
        act.startActivity(android.content.Intent.createChooser(i, "Share"))
    }
}
