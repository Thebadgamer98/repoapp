package com.railhistory.app

import android.content.Context
import android.content.Intent
import android.net.Uri
import android.text.SpannableStringBuilder
import android.text.Spanned
import android.text.method.LinkMovementMethod
import android.text.style.URLSpan
import android.widget.TextView

/** Shared bits for showing Wikipedia content: the CC BY-SA attribution line and credit lines. */
object WikiUi {
    const val LICENSE_URL = "https://creativecommons.org/licenses/by-sa/4.0/"

    private fun link(b: SpannableStringBuilder, text: String, url: String) {
        val s = b.length; b.append(text); b.setSpan(URLSpan(url), s, b.length, Spanned.SPAN_EXCLUSIVE_EXCLUSIVE)
    }

    /** "From Wikipedia, CC BY-SA 4.0 · Article · History", every part linked to the original. */
    fun attribution(title: String): CharSequence {
        val b = SpannableStringBuilder("From Wikipedia, ")
        link(b, "CC BY-SA 4.0", LICENSE_URL)
        b.append(" · "); link(b, "Original page", Wiki.pageUrl(title))
        b.append(" · "); link(b, "History", Wiki.historyUrl(title))
        return b
    }

    fun creditLine(c: Wiki.Credit): CharSequence {
        val b = SpannableStringBuilder("Image: ${c.artist} · ")
        link(b, c.license, c.url)
        return b
    }

    fun linkify(tv: TextView, text: CharSequence) { tv.text = text; tv.movementMethod = LinkMovementMethod.getInstance(); tv.visibility = android.view.View.VISIBLE }

    fun browse(ctx: Context, url: String) { try { ctx.startActivity(Intent(Intent.ACTION_VIEW, Uri.parse(url))) } catch (_: Exception) {} }
}
