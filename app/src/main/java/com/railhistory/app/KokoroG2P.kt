package com.railhistory.app

/**
 * Text -> phonemes for Kokoro, in plain Kotlin (no Android classes, so it is unit tested on the JVM).
 *
 * Kokoro wants phonemes in misaki's notation, not letters. Words are looked up in misaki's
 * American English gold/silver dictionaries (via [lookup]). Words that are not there (many railway
 * place names and surnames) are tried as stem + suffix, then as two known words joined, and finally
 * pronounced by a small letter-to-sound rule set. That last step is a rough approximation, so
 * unusual names can sound wrong; it is the main quality limit of this voice.
 */
class KokoroG2P(private val lookup: (String) -> String?) {

    fun phonemize(text: String): String {
        val sb = StringBuilder()
        var first = true // start of a sentence, so a capital letter alone says nothing about a proper noun
        for (m in TOKEN.findAll(normalize(text))) {
            val t = m.value
            when {
                t[0].isWhitespace() -> {}
                t[0].isDigit() -> for (w in numberWords(t)) { addWord(sb, word(w, false)); first = false }
                t[0].isLetter() -> { addWord(sb, word(t, first)); first = false }
                else -> {
                    if (KokoroVocab.map.containsKey(t[0])) { while (sb.endsWith(" ")) sb.setLength(sb.length - 1); sb.append(t[0]).append(' ') }
                    if (t[0] in ".!?…") first = true
                }
            }
        }
        return sb.toString().trim()
    }

    private fun addWord(sb: StringBuilder, p: String) { if (p.isNotEmpty()) sb.append(p).append(' ') }

    private fun normalize(s: String) = s
        .replace('’', '\'').replace('‘', '\'').replace('–', '—').replace("--", "—")
        .replace('-', ' ').replace('/', ' ').replace("&", " and ").replace("%", " percent ")
        .replace(Regex("(?<=\\d),(?=\\d{3})"), "")

    // ---- word level -------------------------------------------------------------------------

    fun word(w: String, sentenceStart: Boolean): String {
        val lower = w.lowercase()
        val direct = if (sentenceStart || w == lower) lookup(lower) ?: lookup(w) else lookup(w) ?: lookup(lower)
        if (direct != null) return clean(direct)
        if (lower.endsWith("'s") && lower.length > 2) return word(w.dropLast(2), sentenceStart).let { it + suffix(it, "s") }
        if (lower.endsWith("s'")) return word(w.dropLast(1), sentenceStart)
        if (lower.length <= 5 && lower.none { it in "aeiouy" }) return lower.map { LETTERS[it] ?: "" }.joinToString("") // mph, GWR
        morph(lower)?.let { return it }
        compound(lower)?.let { return it }
        return letterToSound(lower)
    }

    private fun known(s: String): String? = if (s.length < 2) null else lookup(s)?.let { clean(it) }

    private fun clean(p: String) = p.filter { KokoroVocab.map.containsKey(it) }

    private fun morph(w: String): String? {
        fun stem(vararg c: String): String? = c.firstNotNullOfOrNull { known(it) }
        fun undouble(s: String) = if (s.length > 2 && s[s.length - 1] == s[s.length - 2]) s.dropLast(1) else s
        return when {
            w.endsWith("ies") && w.length > 4 -> stem(w.dropLast(3) + "y")?.let { it + suffix(it, "s") }
            w.endsWith("es") && w.length > 3 -> stem(w.dropLast(2), w.dropLast(1))?.let { it + suffix(it, "es") }
            w.endsWith("s") && !w.endsWith("ss") && w.length > 2 -> stem(w.dropLast(1))?.let { it + suffix(it, "s") }
            w.endsWith("ied") && w.length > 4 -> stem(w.dropLast(3) + "y")?.let { it + "d" }
            w.endsWith("ed") && w.length > 3 -> stem(w.dropLast(2), w.dropLast(1), undouble(w.dropLast(2)))?.let { it + suffix(it, "ed") }
            w.endsWith("ing") && w.length > 4 -> stem(w.dropLast(3), w.dropLast(3) + "e", undouble(w.dropLast(3)))?.let { it + "ɪŋ" }
            w.endsWith("ly") && w.length > 4 -> stem(w.dropLast(2), w.dropLast(2) + "e")?.let { it + "li" }
            w.endsWith("er") && w.length > 4 -> stem(w.dropLast(2), w.dropLast(1), undouble(w.dropLast(2)))?.let { it + "ɚ" }
            w.endsWith("ers") && w.length > 5 -> stem(w.dropLast(3), w.dropLast(2))?.let { it + "ɚz" }
            else -> null
        }
    }

    private fun suffix(stem: String, kind: String): String {
        val last = stem.lastOrNull { it != 'ˈ' && it != 'ˌ' } ?: return if (kind == "ed") "d" else "z"
        return when (kind) {
            "ed" -> when { last == 't' || last == 'd' -> "ɪd"; last in VOICELESS -> "t"; else -> "d" }
            else -> when { last in SIBILANT -> "ɪz"; last in VOICELESS -> "s"; else -> "z" }
        }
    }

    // Two dictionary words run together ("shildon" has none, but "railway", "trackbed", "waterloo" style names do).
    private fun compound(w: String): String? {
        if (w.length < 6) return null
        for (i in 3..w.length - 3) {
            val a = known(w.substring(0, i)) ?: continue
            val b = known(w.substring(i)) ?: continue
            return a.replace("ˈ", "ˌ") + b
        }
        return null
    }

    // ---- letter-to-sound fallback ------------------------------------------------------------

    fun letterToSound(w0: String): String {
        val w = w0.filter { it in 'a'..'z' }
        if (w.isEmpty()) return ""
        val out = StringBuilder()
        var i = 0
        var stressed = false
        fun isV(c: Char) = c in "aeiouy"
        fun vowel(p: String) { out.append(if (!stressed) "ˈ$p" else p); stressed = true }
        fun at(k: Int) = if (k in w.indices) w[k] else ' '
        while (i < w.length) {
            val rest = w.substring(i)
            val c = w[i]
            fun eat(n: Int, p: String, vow: Boolean = false) { if (vow) vowel(p) else out.append(p); i += n }
            when {
                rest.startsWith("tch") -> eat(3, "ʧ")
                rest.startsWith("dge") -> { eat(2, "ʤ") }
                rest.startsWith("sch") && i == 0 -> eat(3, "sk")
                rest.startsWith("ch") -> eat(2, "ʧ")
                rest.startsWith("sh") -> eat(2, "ʃ")
                rest.startsWith("th") -> eat(2, "θ")
                rest.startsWith("ph") -> eat(2, "f")
                rest.startsWith("ck") -> eat(2, "k")
                rest.startsWith("ng") -> eat(2, "ŋɡ".takeIf { i + 2 < w.length && isV(at(i + 2)) } ?: "ŋ")
                rest.startsWith("wh") -> eat(2, "w")
                rest.startsWith("qu") -> eat(2, "kw")
                rest.startsWith("kn") && i == 0 -> eat(2, "n")
                rest.startsWith("wr") && i == 0 -> eat(2, "ɹ")
                rest.startsWith("gh") -> { if (i > 0 && isV(at(i - 1))) i += 2 else eat(2, "ɡ") }
                rest.startsWith("tion") -> eat(4, "ʃən")
                rest.startsWith("sion") -> eat(4, "ʒən")
                rest.startsWith("ough") -> eat(4, "O", true)
                rest.startsWith("igh") -> eat(3, "I", true)
                rest.startsWith("ai") || rest.startsWith("ay") -> eat(2, "A", true)
                rest.startsWith("ee") || rest.startsWith("ea") -> eat(2, "i", true)
                rest.startsWith("oa") -> eat(2, "O", true)
                rest.startsWith("oo") -> eat(2, "u", true)
                rest.startsWith("ou") || rest.startsWith("ow") && !(i == w.length - 2) -> eat(2, "W", true)
                rest.startsWith("ow") -> eat(2, "O", true)
                rest.startsWith("oi") || rest.startsWith("oy") -> eat(2, "Y", true)
                rest.startsWith("au") || rest.startsWith("aw") -> eat(2, "ɔ", true)
                rest.startsWith("ie") -> eat(2, "i", true)
                rest.startsWith("ar") -> eat(2, "ɑɹ", true)
                rest.startsWith("or") -> eat(2, "ɔɹ", true)
                rest.startsWith("er") || rest.startsWith("ir") || rest.startsWith("ur") -> eat(2, "ɜɹ", true)
                c == 'e' && i == w.length - 1 && i > 1 -> i++ // silent final e
                c in "aeiou" && isV(at(i - 1)).not() && !isV(at(i + 1)) && at(i + 2) == 'e' && i + 3 == w.length ->
                    { vowel(when (c) { 'a' -> "A"; 'e' -> "i"; 'i' -> "I"; 'o' -> "O"; else -> "u" }); i++ }
                c == 'a' -> eat(1, "æ", true)
                c == 'e' -> eat(1, "ɛ", true)
                c == 'i' -> eat(1, "ɪ", true)
                c == 'o' -> eat(1, "ɑ", true)
                c == 'u' -> eat(1, "ʌ", true)
                c == 'y' -> if (i == 0) eat(1, "j") else if (i == w.length - 1) eat(1, "i", true) else eat(1, "ɪ", true)
                c == 'c' -> eat(1, if (at(i + 1) in "eiy") "s" else "k")
                c == 'g' -> eat(1, if (at(i + 1) in "eiy") "ʤ" else "ɡ")
                c == 's' -> eat(1, if (i > 0 && i == w.length - 1 && isV(at(i - 1))) "z" else "s")
                c == 'x' -> eat(1, "ks")
                c == 'j' -> eat(1, "ʤ")
                c == 'q' -> eat(1, "k")
                c == 'r' -> eat(1, "ɹ")
                else -> eat(1, c.toString())
            }
        }
        return clean(out.toString())
    }

    // ---- numbers -----------------------------------------------------------------------------

    private val ones = arrayOf("zero", "one", "two", "three", "four", "five", "six", "seven", "eight", "nine", "ten",
        "eleven", "twelve", "thirteen", "fourteen", "fifteen", "sixteen", "seventeen", "eighteen", "nineteen")
    private val tens = arrayOf("", "", "twenty", "thirty", "forty", "fifty", "sixty", "seventy", "eighty", "ninety")

    private fun below1000(n: Int): List<String> {
        val o = ArrayList<String>()
        if (n >= 100) { o += ones[n / 100]; o += "hundred" }
        val r = n % 100
        if (r >= 20) { o += tens[r / 10]; if (r % 10 > 0) o += ones[r % 10] } else if (r > 0 || n == 0) o += ones[r]
        return o
    }

    fun cardinal(n: Long): List<String> {
        if (n < 1000) return below1000(n.toInt())
        val o = ArrayList<String>()
        var rest = n
        for ((unit, name) in listOf(1_000_000_000L to "billion", 1_000_000L to "million", 1000L to "thousand")) {
            if (rest >= unit) { o += below1000((rest / unit).toInt()); o += name; rest %= unit }
        }
        if (rest > 0) o += below1000(rest.toInt())
        return o
    }

    private fun year(n: Int): List<String> {
        val hi = n / 100; val lo = n % 100
        return when {
            n in 2000..2009 -> cardinal(n.toLong())
            lo == 0 -> below1000(hi) + "hundred"
            lo < 10 -> below1000(hi) + "oh" + ones[lo]
            else -> below1000(hi) + below1000(lo)
        }
    }

    fun numberWords(t: String): List<String> {
        val ord = Regex("(\\d+)(st|nd|rd|th)").matchEntire(t)
        if (ord != null) {
            val w = cardinal(ord.groupValues[1].toLong()).toMutableList()
            w[w.lastIndex] = ordinal(w.last()); return w
        }
        if (t.contains('.')) {
            val (a, b) = t.split('.', limit = 2)
            return cardinal(a.toLong()) + "point" + b.map { ones[it - '0'] }
        }
        if (t.length > 15) return t.map { ones[it - '0'] }
        val n = t.toLong()
        return if (t.length == 4 && n in 1100..2099) year(n.toInt()) else cardinal(n)
    }

    private fun ordinal(w: String) = when (w) {
        "one" -> "first"; "two" -> "second"; "three" -> "third"; "five" -> "fifth"; "eight" -> "eighth"
        "nine" -> "ninth"; "twelve" -> "twelfth"
        else -> if (w.endsWith("y")) w.dropLast(1) + "ieth" else w + "th"
    }

    companion object {
        private val TOKEN = Regex("\\d+(?:st|nd|rd|th)\\b|\\d+(?:\\.\\d+)?|[A-Za-z]+(?:'[A-Za-z]+)*|\\s+|.", RegexOption.DOT_MATCHES_ALL)
        private val LETTERS = mapOf('a' to "ˈA", 'b' to "bˈi", 'c' to "sˈi", 'd' to "dˈi", 'e' to "ˈi", 'f' to "ˈɛf", 'g' to "ʤˈi",
            'h' to "ˈAʧ", 'i' to "ˈI", 'j' to "ʤˈA", 'k' to "kˈA", 'l' to "ˈɛl", 'm' to "ˈɛm", 'n' to "ˈɛn", 'o' to "ˈO", 'p' to "pˈi",
            'q' to "kjˈu", 'r' to "ˈɑɹ", 's' to "ˈɛs", 't' to "tˈi", 'u' to "jˈu", 'v' to "vˈi", 'w' to "dˈʌbᵊlju", 'x' to "ˈɛks",
            'y' to "wˈI", 'z' to "zˈi")
        private const val VOICELESS = "ptkfθsʃʧ"
        private const val SIBILANT = "szʃʒʧʤ"
    }
}
