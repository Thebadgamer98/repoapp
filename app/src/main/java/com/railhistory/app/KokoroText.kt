package com.railhistory.app

/** Splits article text into speakable pieces for Kokoro. Pure Kotlin, unit tested. */
object KokoroText {
    /** Longest piece we hand the model; ~280 characters is comfortably under its 510-token limit. */
    const val MAX_CHARS = 280

    /**
     * Sentence-sized ranges of [p] (start inclusive, end exclusive, offsets into [p] itself) so the
     * reader can highlight the sentence being spoken. Very long sentences are cut at , ; : and then at spaces.
     */
    fun pieces(p: String): List<IntRange> {
        val out = ArrayList<IntRange>()
        var start = 0
        val breaker = Regex("(?<=[.!?…][\"”')]?)\\s+(?=[\"“'(]?[A-Z0-9])")
        val cuts = breaker.findAll(p).map { it.range.first }.toMutableList() // position of the space
        cuts.add(p.length)
        for (c in cuts) {
            if (c <= start) continue
            splitLong(p, start, c, out)
            start = (c + 1).coerceAtMost(p.length)
        }
        return out.filter { p.substring(it.first, it.last + 1).any { ch -> ch.isLetterOrDigit() } }
    }

    private fun splitLong(p: String, s: Int, e: Int, out: MutableList<IntRange>) {
        var a = s
        while (e - a > MAX_CHARS) {
            val window = p.substring(a, a + MAX_CHARS)
            var cut = window.lastIndexOfAny(charArrayOf(',', ';', ':')).let { if (it > MAX_CHARS / 3) it + 1 else -1 }
            if (cut < 0) cut = window.lastIndexOf(' ').let { if (it > 0) it else MAX_CHARS }
            out.add(a until a + cut)
            a += cut
            while (a < e && p[a] == ' ') a++
        }
        if (a < e) out.add(a until e)
    }
}
