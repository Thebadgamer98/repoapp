package com.railhistory.app

import android.app.Activity
import android.content.Intent
import android.graphics.Color
import android.graphics.Typeface
import android.graphics.drawable.GradientDrawable
import android.text.SpannableString
import android.text.Spanned
import android.text.style.StyleSpan
import android.view.LayoutInflater
import android.view.View
import android.widget.FrameLayout
import android.widget.ImageView
import android.widget.TextView
import androidx.core.widget.NestedScrollView
import com.google.android.material.bottomsheet.BottomSheetBehavior
import com.google.android.material.bottomsheet.BottomSheetDialog

/**
 * The shared article sheet (Gameplan 2, section 3.0): square thumbnail, serif title,
 * short description, meta line, the lead paragraph with the title in bold, and
 * Read / Save / Share. Used for link previews in the reader and long-press in the feed;
 * map pins (P2) will use it too. Half height by default; drag up to read the whole lead.
 */
object ArticleSheet {
    private const val COLLAPSED_LINES = 6

    fun show(act: Activity, a: Article, via: String, detail: String?, anchor: String? = null, onChange: () -> Unit = {}): BottomSheetDialog {
        val dlg = BottomSheetDialog(act)
        val v = LayoutInflater.from(act).inflate(R.layout.sheet_article, null)
        val scroll = NestedScrollView(act)
        scroll.addView(v)
        dlg.setContentView(scroll)
        // Our layout draws its own rounded panel.
        dlg.findViewById<FrameLayout>(com.google.android.material.R.id.design_bottom_sheet)
            ?.setBackgroundColor(Color.TRANSPARENT)
        val expand = bind(act, dlg, v, a, via, detail, anchor, onChange)
        dlg.behavior.peekHeight = (act.resources.displayMetrics.heightPixels * 0.55).toInt()
        dlg.behavior.addBottomSheetCallback(object : BottomSheetBehavior.BottomSheetCallback() {
            override fun onStateChanged(sheet: View, state: Int) {
                if (state == BottomSheetBehavior.STATE_EXPANDED) expand()
            }
            override fun onSlide(sheet: View, offset: Float) {}
        })
        dlg.show()
        return dlg
    }

    /** Fills an inflated sheet_article view for [a]; returns the function that expands the lead. Shared with the swipeable town pager. */
    fun bind(act: Activity, dlg: BottomSheetDialog, v: View, a: Article, via: String, detail: String?, anchor: String?, onChange: () -> Unit): () -> Unit {
        val store = Store(act)
        val dp = act.resources.displayMetrics.density
        val tile = v.findViewById<TextView>(R.id.sheetTile)
        val thumb = v.findViewById<ImageView>(R.id.sheetThumb)
        val bg = GradientDrawable().apply { cornerRadius = 12 * dp; setColor(regionColor(a.region)) }
        tile.background = bg
        tile.text = a.title.firstOrNull { it.isLetterOrDigit() }?.uppercase() ?: "R"
        Thumbs.load(act, a)?.let {
            thumb.setImageBitmap(it)
            thumb.background = GradientDrawable().apply { cornerRadius = 12 * dp; setColor(Color.TRANSPARENT) }
            thumb.clipToOutline = true
            thumb.visibility = View.VISIBLE
            tile.text = ""
        }

        v.findViewById<TextView>(R.id.sheetTitle).text = a.title
        val desc = v.findViewById<TextView>(R.id.sheetDesc)
        desc.text = a.subtitle
        v.findViewById<TextView>(R.id.sheetMeta).text = listOf(a.region, a.era).joinToString(" · ")

        val lead = Catalog.lead(act, a)
        val span = SpannableString(lead)
        val at = lead.indexOf(a.title, ignoreCase = true)
        if (at >= 0) span.setSpan(StyleSpan(Typeface.BOLD), at, at + a.title.length, Spanned.SPAN_EXCLUSIVE_EXCLUSIVE)
        val leadView = v.findViewById<TextView>(R.id.sheetLead)
        val fade = v.findViewById<View>(R.id.sheetFade)
        leadView.text = span
        leadView.maxLines = COLLAPSED_LINES
        leadView.post { fade.visibility = if (lineOverflow(leadView)) View.VISIBLE else View.GONE }
        val expand = { leadView.maxLines = Int.MAX_VALUE; fade.visibility = View.GONE }
        leadView.setOnClickListener { expand() }

        val save = v.findViewById<TextView>(R.id.sheetSave)
        fun paintSave() { save.text = if (store.isBookmarked(a.id)) "★ Saved" else "☆ Save" }
        paintSave()
        save.setOnClickListener { store.toggleBookmark(a.id); paintSave(); onChange() }

        v.findViewById<TextView>(R.id.sheetRead).setOnClickListener {
            dlg.dismiss()
            ReaderActivity.open(act, a.id, via, detail, anchor)
        }
        v.findViewById<TextView>(R.id.sheetList).setOnClickListener { pickLists(act, a.id) { onChange() } }
        v.findViewById<TextView>(R.id.sheetShare).setOnClickListener { shareArticle(act, a) }

        return expand
    }

    private fun lineOverflow(tv: TextView): Boolean {
        val l = tv.layout ?: return false
        return l.lineCount > COLLAPSED_LINES || l.getLineEnd(l.lineCount - 1) < (tv.text?.length ?: 0)
    }
}
