package com.railhistory.app

import android.webkit.WebView

/** Reading options for articles: theme (incl. sepia and black), font, size, line spacing, page width. */
object Reading {
    val THEMES = listOf("System", "Light", "Dark", "Sepia", "Black")
    /** Android ships only a few fonts, so these are the real system families; "Article default" keeps each article's own look. */
    val FONTS = listOf(
        "Article default" to "",
        "Sans (Roboto)" to "Roboto,sans-serif",
        "Serif (Noto Serif)" to "'Noto Serif',serif",
        "Georgia-style serif" to "Georgia,'Noto Serif',serif",
        "Condensed (Roboto Condensed)" to "'Roboto Condensed','sans-serif-condensed',sans-serif",
        "Monospace (Droid Sans Mono)" to "'Droid Sans Mono',monospace",
        "Casual (Comic-style)" to "'Comic Sans MS','Coming Soon',casual,sans-serif")
    val SIZES = intArrayOf(85, 100, 115, 130, 150, 175, 200)
    val SPACING = listOf("Tight" to 1.4, "Normal" to 1.62, "Relaxed" to 1.85, "Loose" to 2.1)
    val WIDTH = listOf("Narrow" to "560px", "Normal" to "", "Wide" to "none")

    fun isSepia(mode: Int) = mode == 3
    fun isBlack(mode: Int) = mode == 4

    /** Page background colour for the web view while loading, or 0 to keep the default. */
    fun background(mode: Int) = when (mode) { 3 -> 0xFFF4ECD8.toInt(); 4 -> 0xFF000000.toInt(); else -> 0 }

    private fun themeVars(mode: Int) = when (mode) {
        3 -> "--bg:#f4ecd8;--panel:#faf3e0;--ink:#3b2f1e;--ink2:#5b4a33;--muted:#85704f;--rule:#d8c9a8;--wiki:#ece1c8;--accent:#8a3b12;--hot:#a3261e;--link:#7a4a1a;--land:#e8dcc0;--water:#cfdcd6;--river:#7e9d9a;"
        4 -> "--bg:#000;--panel:#0a0a0a;--ink:#ecebe6;--ink2:#bdbab1;--muted:#8d897f;--rule:#2b2a27;--wiki:#111;--accent:#e0905a;--hot:#ff8a80;--link:#8fb8ee;--land:#12110f;--water:#0a1418;--river:#4f7a90;"
        else -> ""
    }

    fun css(store: Store): String {
        val sb = StringBuilder(":root{")
        sb.append(themeVars(store.themeMode))
        val f = FONTS[store.font.coerceIn(FONTS.indices)].second
        if (f.isNotEmpty()) sb.append("--sans:").append(f).append(";--serif:").append(f).append(";")
        sb.append("}")
        if (store.themeMode == 3) sb.append("html{color-scheme:light}")
        if (store.themeMode == 4) sb.append("html{color-scheme:dark}")
        sb.append("body{line-height:").append(SPACING[store.lineSpacing.coerceIn(SPACING.indices)].second).append("}")
        val w = WIDTH[store.pageWidth.coerceIn(WIDTH.indices)].second
        if (w.isNotEmpty()) sb.append(".wrap{max-width:").append(w).append("!important}p,ul,ol{max-width:none!important}")
        if (store.justify) sb.append("p,li{text-align:justify;hyphens:auto}")
        if (store.themeMode == 4) sb.append(".infobox .ib-title{color:#101010}")
        return sb.toString()
    }

    fun apply(web: WebView, store: Store) {
        val bg = background(store.themeMode)
        if (bg != 0) web.setBackgroundColor(bg)
        web.settings.textZoom = store.textZoom
        val js = "(function(){var s=document.getElementById('rh-read');if(!s){s=document.createElement('style');s.id='rh-read';(document.head||document.documentElement).appendChild(s);}s.textContent=" +
            org.json.JSONObject.quote(css(store)) + ";})()"
        web.evaluateJavascript(js, null)
    }

    /**
     * JS that jumps straight to a heading. The article stylesheet sets html{scroll-behavior:smooth}; scrollIntoView() then
     * starts an animation that the following scrollBy() cancels, so the page only twitched. This scrolls instantly to an
     * absolute position, and re-checks once after lazy images above the heading have had a chance to change the layout.
     */
    fun gotoJs(id: String) = "(function(){var e=document.getElementById(" + org.json.JSONObject.quote(id) + ");if(!e)return;" +
        "var d=document.documentElement;var go=function(){var y=Math.max(0,e.getBoundingClientRect().top+window.pageYOffset-8);" +
        "d.style.scrollBehavior='auto';window.scrollTo(0,y);};go();" +
        "setTimeout(function(){if(Math.abs(e.getBoundingClientRect().top-8)>4)go();},350);})()"
}
