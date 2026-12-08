package com.railhistory.app

import org.junit.Assert.*
import org.junit.Test

class KokoroTextTest {
    private val dict = mapOf("the" to "ðə", "train" to "tɹˈAn", "ran" to "ɹˈæn", "stop" to "stˈɑp", "railway" to "ɹˈAlwˌA",
        "open" to "ˈOpən", "one" to "wˈʌn", "eight" to "ˈAt", "sixty" to "sˈɪksti", "nine" to "nˈIn", "eighteen" to "ˈAtˈin",
        "hundred" to "hˈʌndɹəd", "oh" to "ˈO", "five" to "fˈIv", "two" to "tˈu", "thousand" to "θˈWzᵊnd")
    private val g = KokoroG2P { dict[it] }

    @Test fun lookupsAndPunctuation() {
        assertEquals("ðə tɹˈAn ɹˈæn, stˈɑp.", g.phonemize("The train ran, stop."))
    }

    @Test fun suffixesAndPossessives() {
        assertEquals("tɹˈAnz", g.word("trains", false))
        assertEquals("ˈOpənd", g.word("opened", false))
        assertEquals("ɹˈAlwˌAz", g.word("railway's", false))
        assertEquals("ɹˈæn", g.word("Ran", true))
    }

    @Test fun yearsAndNumbers() {
        assertEquals(listOf("eighteen", "sixty", "nine"), g.numberWords("1869"))
        assertEquals(listOf("nineteen", "oh", "five"), g.numberWords("1905"))
        assertEquals(listOf("two", "thousand"), g.numberWords("2000"))
        assertEquals(listOf("one", "thousand", "two", "hundred", "five"), g.cardinal(1205))
        assertEquals(listOf("nineteenth"), g.numberWords("19th"))
    }

    @Test fun unknownWordsStillGetAnInVocabularyPronunciation() {
        for (w in listOf("shildon", "darlington", "stockton", "xyzzy", "llanfairpwll", "gotthard")) {
            val p = g.letterToSound(w)
            assertTrue("$w -> '$p'", p.isNotEmpty() && p.all { KokoroVocab.map.containsKey(it) })
            assertTrue("$w has a stressed vowel", p.contains('ˈ'))
        }
    }

    @Test fun vowelessAbbreviationsAreSpelledOut() {
        assertEquals("ˈɛmpˈiˈɛf".length, g.word("mpf", false).length)
        assertTrue(g.word("mph", false).startsWith("ˈɛm"))
    }

    @Test fun outputUsesOnlyVocabularySymbols() {
        val p = g.phonemize("In 1869 the “Shildon” line (5 miles) opened – quickly!")
        assertTrue(p.all { KokoroVocab.map.containsKey(it) })
    }

    @Test fun sentencePiecesCoverTheTextWithOffsets() {
        val t = "The line opened in 1869. It ran from A to B! Was it busy? Yes."
        val ps = KokoroText.pieces(t).map { t.substring(it.first, it.last + 1) }
        assertEquals(listOf("The line opened in 1869.", "It ran from A to B!", "Was it busy?", "Yes."), ps)
    }

    @Test fun longSentencesAreCutUnderTheLimit() {
        val t = (1..120).joinToString(", ") { "word$it" } + "."
        val ps = KokoroText.pieces(t)
        assertTrue(ps.size > 1)
        assertTrue(ps.all { it.last + 1 - it.first <= KokoroText.MAX_CHARS })
        assertEquals(t.replace(" ", ""), ps.joinToString("") { t.substring(it.first, it.last + 1) }.replace(" ", ""))
    }

    @Test fun quickStartSplitsLongFirstSentenceOnly() {
        val t = "The Stockton and Darlington Railway, which opened in 1825 between Shildon and Stockton-on-Tees, was the first public railway to use steam locomotives."
        val r = 0 until t.length
        val parts = KokoroText.quickStart(t, r)
        assertEquals(2, parts.size)
        assertTrue(parts[0].last + 1 - parts[0].first < 100)
        assertEquals(t.replace(" ", ""), parts.joinToString("") { t.substring(it.first, it.last + 1) }.replace(" ", ""))
        assertEquals(listOf(0 until 20), KokoroText.quickStart("Short sentence here.", 0 until 20))
    }

    @Test fun headingsGetAClosingStop() {
        assertEquals("Early history.", KokoroText.speakable("Early history"))
        assertEquals("Done!", KokoroText.speakable("Done!"))
    }
}
