package com.railhistory.app

import org.json.JSONObject
import org.junit.Assert.assertEquals
import org.junit.Assert.assertNull
import org.junit.Test
import java.time.LocalDate

class SettlementsTest {
    private fun near(t: String, m: Double) = Wiki.Near(t, 0.0, 0.0, m)

    @Test fun picksNearestPageWithTheSameName() {
        val l = listOf(near("Arcata Bay", 100.0), near("Arcata, California", 900.0), near("Arcata High School", 50.0), near("Arcata (disambiguation)", 20.0))
        assertEquals("Arcata, California", Settlements.pick("Arcata", l)?.title)
        assertNull(Settlements.pick("Samoa", l))   // never guesses: Samoa is not here
        assertEquals("Zürich", Settlements.pick("Zurich", listOf(near("Zürich", 5.0)))?.title)
    }

    private val claims = JSONObject("""{
      "P1082":[
        {"rank":"normal","mainsnak":{"snaktype":"value","datavalue":{"value":{"amount":"+17231"}}},"qualifiers":{"P585":[{"datavalue":{"value":{"time":"+2010-00-00T00:00:00Z"}}}]}},
        {"rank":"normal","mainsnak":{"snaktype":"value","datavalue":{"value":{"amount":"+18619"}}},"qualifiers":{"P585":[{"datavalue":{"value":{"time":"+2020-00-00T00:00:00Z"}}}]}},
        {"rank":"deprecated","mainsnak":{"snaktype":"value","datavalue":{"value":{"amount":"+99999"}}}}],
      "P2046":[{"rank":"normal","mainsnak":{"snaktype":"value","datavalue":{"value":{"amount":"+4.3","unit":"http://www.wikidata.org/entity/Q232291"}}}}],
      "P571":[{"rank":"normal","mainsnak":{"snaktype":"value","datavalue":{"value":{"time":"+1858-00-00T00:00:00Z","precision":9}}}}]
    }""")

    @Test fun readsWikidataClaims() {
        val f = Settlements.parse(claims)
        assertEquals(18619L, f.population); assertEquals(2020, f.popYear)
        assertEquals(11.14, f.areaKm2!!, 0.01)
        assertEquals("1858", f.founded); assertEquals("Founded", f.foundedLabel)
        assertEquals("18,619", Settlements.populationText(f))
        assertEquals("11.1 km² (4.3 sq mi)", Settlements.areaText(f.areaKm2!!))
    }

    @Test fun emptyClaimsGiveNothing() {
        val f = Settlements.parse(JSONObject("{}"))
        assertNull(f.population); assertNull(f.areaKm2); assertNull(f.founded)
    }

    @Test fun datesUseTheirPrecision() {
        fun d(t: String, p: Int) = Settlements.dateText(JSONObject("""{"time":"$t","precision":$p}"""))
        assertEquals("12 March 1858", d("+1858-03-12T00:00:00Z", 11))
        assertEquals("March 1858", d("+1858-03-00T00:00:00Z", 10))
        assertEquals("1850s", d("+1850-00-00T00:00:00Z", 8))
        assertEquals("19th century", d("+1800-00-00T00:00:00Z", 7))
        assertNull(d("-0500-00-00T00:00:00Z", 9))
    }

    private fun art(id: String, vararg p: Place) = Article(id, id, "", "R", "1900", "k", emptyList(), 1, places = p.toList())

    @Test fun findsOurArticlesAtAPlace() {
        val a = art("a", Place("Arcata", 40.867, -124.083, "s1"), Place("Eureka", 40.8, -124.16, null))
        val b = art("b", Place("Arcata station", 40.868, -124.084, "s2"))
        val c = art("c", Place("Arcata", 10.0, 10.0, null))   // another Arcata far away
        val ms = Settlements.mentions(listOf(a, b, c), "Arcata", 40.866, -124.082)
        assertEquals(listOf("a", "b"), ms.map { it.article.id })
        assertEquals("s2", ms[1].place.section)
        val ev = Settlements.events(listOf(HistEvent(LocalDate.of(1901, 5, 2), "Rail reaches Arcata.", "a"), HistEvent(LocalDate.of(1900, 1, 1), "Nothing here.", "a"),
            HistEvent(LocalDate.of(1902, 1, 1), "Arcata too, other article.", "z")), ms, "Arcata")
        assertEquals(1, ev.size)
    }
}

class SettlementsHistoryTest {
    @Test fun eraRanges() {
        assertEquals(1855 to 1998, Settlements.eraRange(listOf("1855–1998")))
        assertEquals(1860 to 1998, Settlements.eraRange(listOf("c. 1860", "1900–1998")))
        assertEquals(1890 to 2030, Settlements.eraRange(listOf("1890s–present"), 2030))
        assertNull(Settlements.eraRange(listOf("c. 3800 BC–1825")))
    }

    @Test fun picksHistoryInsideTheArticleYears() {
        val h = (1850..2020 step 10).map { it to (it * 10L) }
        val r = Settlements.relevantHistory(h, 1890 to 1930)
        assertEquals(listOf(1890, 1900, 1910, 1920, 1930, 1940), r.map { it.first })
        assertEquals(listOf(1900 to 19000L, 1910 to 19100L), Settlements.relevantHistory(listOf(1900 to 19000L, 1910 to 19100L, 2000 to 1L), 1903 to 1905))
        assertEquals(6, Settlements.relevantHistory(h, 1850 to 2020).size)
    }

    @Test fun readsAllCensusYearsFromWikidata() {
        val c = org.json.JSONObject("""{"P1082":[
          {"rank":"normal","mainsnak":{"snaktype":"value","datavalue":{"value":{"amount":"+1200"}}},"qualifiers":{"P585":[{"datavalue":{"value":{"time":"+1900-00-00T00:00:00Z"}}}]}},
          {"rank":"normal","mainsnak":{"snaktype":"value","datavalue":{"value":{"amount":"+900"}}},"qualifiers":{"P585":[{"datavalue":{"value":{"time":"+1890-00-00T00:00:00Z"}}}]}},
          {"rank":"normal","mainsnak":{"snaktype":"value","datavalue":{"value":{"amount":"+5"}}}}]}""")
        assertEquals(listOf(1890 to 900L, 1900 to 1200L), Settlements.historyOf(c))
    }

    @Test fun infoboxFallback() {
        val wt = """{{Infobox settlement
| name = Arcata
| established_title = Founded
| established_date = {{start date|1850}}
| established_title1 = [[Municipal corporation|Incorporated]]
| established_date1 = 1903
| area_total_sq_mi = 11.0<ref name="a">x</ref>
| area_total_km2 = 28.5
| population_total = 18,857
| population_as_of = [[2020 United States census|2020]]
}}"""
        val f = Settlements.infobox(wt)
        assertEquals(18857L, f.population); assertEquals(2020, f.popYear)
        assertEquals(28.5, f.areaKm2!!, 0.01)
        assertEquals("1850", f.founded)
        val m = Settlements.merge(Settlements.Facts(null, null, 30.0, null, "Founded"), f)
        assertEquals(18857L, m.population); assertEquals(30.0, m.areaKm2!!, 0.01); assertEquals("1850", m.founded)
    }
}

class SettlementsFoundedTest {
    @Test fun foundedFromTheLead() {
        val f = Settlements.foundedFromText("Arcata was first founded in 1850 as Union, was officially established in 1858.")!!
        assertEquals("1850", f.founded); assertEquals("Founded", f.foundedLabel)
        assertNull(Settlements.foundedFromText("A city in Texas."))
    }

    @Test fun incorporationIsTheLastResort() {
        val f = Settlements.infobox("{{Infobox settlement\n| established_title2 = [[Municipal corporation|Incorporated]]\n| established_date2 = February 2, 1858<ref>{{Cite web\n |url=x\n}}</ref>\n}}")
        assertEquals("February 2, 1858", f.founded); assertEquals("Incorporated", f.foundedLabel)
    }
}

class SettlementsCombineTest {
    @Test fun leadBeatsIncorporation() {
        val ib = Settlements.Facts(18857, 2020, 29.6, "February 2, 1858", "Incorporated")
        val lead = Settlements.Facts(null, null, null, "1850", "Founded")
        val c = Settlements.combine(null, ib, lead)
        assertEquals("1850", c.founded); assertEquals(18857L, c.population)
        assertEquals("February 2, 1858", Settlements.combine(null, ib, null).founded)
    }
}
