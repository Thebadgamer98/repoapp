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

    /** Text actually sent to the model: headings and fragments get a closing full stop so very short pieces end cleanly. */
    fun speakable(t: String): String {
        val x = t.trim()
        return if (x.isNotEmpty() && x.last().isLetterOrDigit()) "$x." else x
    }

    /**
     * Splits the first sentence of a read into a short opening chunk plus the rest, so the first audio
     * starts after synthesising ~a clause, not a whole 280-character sentence.
     */
    fun quickStart(p: String, r: IntRange, target: Int = 70): List<IntRange> {
        val len = r.last + 1 - r.first
        if (len <= target * 5 / 3) return listOf(r)
        val seg = p.substring(r.first, r.first + len)
        var cut = seg.indexOfAny(charArrayOf(',', ';', ':', '—'), target / 2).let { if (it in 1..target * 3 / 2) it + 1 else -1 }
        if (cut < 0) cut = seg.lastIndexOf(' ', target).let { if (it > 10) it else -1 }
        if (cut < 0) return listOf(r)
        var next = cut; while (next < seg.length && seg[next] == ' ') next++
        if (next >= seg.length) return listOf(r)
        return listOf(r.first until r.first + cut, r.first + next..r.last)
    }
}
