package com.railhistory.app

import org.junit.Assert.assertEquals
import org.junit.Assert.assertNull
import org.junit.Test

class SearchIndexTest {
    @Test fun stripsTagsScriptsAndEntities() {
        val html = "<html><script>var x=1;</script><style>p{}</style><p>Tram&amp;way &#233;lan</p><b>Line</b></html>"
        assertEquals("Tram&way élan Line", SearchIndex.plainText(html))
    }

    @Test fun buildsPrefixQuery() {
        assertEquals("light* railways*", SearchIndex.ftsQuery("Light, railways"))
        assertNull(SearchIndex.ftsQuery("  !! "))
    }
}
