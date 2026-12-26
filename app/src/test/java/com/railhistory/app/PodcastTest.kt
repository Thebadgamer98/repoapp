package com.railhistory.app

import org.junit.Assert.assertEquals
import org.junit.Assert.assertThrows
import org.junit.Test

class PodcastTest {
    @Test fun readsVoiceStudioJson() {
        val s = Podcast.parseScript("""{"request":"ab12","title":"T","sections":[{"lines":[["E","Hello."],["G","Hi."]]},{"lines":[["E","Bye."]]}]}""")
        assertEquals("T", s.title); assertEquals("ab12", s.request)
        assertEquals(listOf(PLine('E', "Hello."), PLine('G', "Hi."), PLine('E', "Bye.")), s.lines)
    }
    @Test fun readsPlainLines() {
        val s = Podcast.parseScript("title: \"Small Islands\"\n\n## Cold open\n\nA: One.\n\nGeorge: Two: yes.\nemma: Three.")
        assertEquals("Small Islands", s.title)
        assertEquals(listOf(PLine('E', "One."), PLine('G', "Two: yes."), PLine('E', "Three.")), s.lines)
    }
    @Test fun refusesEmptyOrUnknown() {
        assertThrows(java.io.IOException::class.java) { Podcast.parseScript("no speakers here") }
        assertThrows(java.io.IOException::class.java) { Podcast.parseScript("""{"sections":[{"lines":[["X","?"]]}]}""") }
    }
}
