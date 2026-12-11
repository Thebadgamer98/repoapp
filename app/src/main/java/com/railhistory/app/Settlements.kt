package com.railhistory.app

import org.json.JSONObject
import java.text.Normalizer
import java.util.Locale

/**
 * Pure logic behind the settlement popup on the Places map: choosing the right Wikipedia page for a
 * map label, reading Wikidata claims (population, area, founding date), and finding our own
 * articles and dated events that mention the same place. No Android UI in here, so it is unit tested.
 */
object Settlements {
    fun norm(s: String): String =
        Normalizer.normalize(s, Normalizer.Form.NFD).replace(Regex("\\p{M}+"), "").lowercase(Locale.ROOT).replace(Regex("[^a-z0-9]+"), " ").trim()

    /** "Arcata, California" -> "arcata"; "Paris (Texas)" -> "paris". */
    private fun baseName(title: String) = norm(title.substringBefore(',').replace(Regex("\\s*\\(.*\\)\\s*$"), ""))

    /** The nearest Wikipedia page whose title is the label's name (before any ", State" or "(…)"); null when none, never a guess by name alone. */
    fun pick(name: String, near: List<Wiki.Near>): Wiki.Near? {
        val n = norm(name)
        val sorted = near.sortedBy { it.metres }
        return sorted.firstOrNull { baseName(it.title) == n && !it.title.contains("disambiguation", true) }
    }

    class Facts(val population: Long?, val popYear: Int?, val areaKm2: Double?, val founded: String?, val foundedLabel: String,
                val history: List<Pair<Int, Long>> = emptyList())

    private const val KM2 = "Q712226"; private const val SQMI = "Q232291"; private const val HA = "Q35852"
    private const val M2 = "Q25343"; private const val ACRE = "Q81292"

    private fun statements(claims: JSONObject, prop: String) =
        claims.optJSONArray(prop)?.let { a -> (0 until a.length()).map { a.getJSONObject(it) } } ?: emptyList()

    /** Preferred rank wins; otherwise the statement with the latest "point in time" qualifier; otherwise the last listed. */
    private fun best(list: List<JSONObject>): JSONObject? {
        val ok = list.filter { it.optString("rank") != "deprecated" && it.optJSONObject("mainsnak")?.optString("snaktype") == "value" }
        ok.firstOrNull { it.optString("rank") == "preferred" }?.let { return it }
        fun year(s: JSONObject): Int = s.optJSONObject("qualifiers")?.optJSONArray("P585")?.optJSONObject(0)
            ?.optJSONObject("datavalue")?.optJSONObject("value")?.optString("time")?.let { yearOf(it) } ?: Int.MIN_VALUE
        return ok.withIndex().maxWithOrNull(compareBy({ year(it.value) }, { it.index }))?.value
    }

    private fun yearOf(t: String): Int? = Regex("^([+-])(\\d+)-").find(t)?.let { (if (it.groupValues[1] == "-") -1 else 1) * it.groupValues[2].toInt() }

    private fun value(s: JSONObject) = s.getJSONObject("mainsnak").getJSONObject("datavalue").getJSONObject("value")

    fun parse(claims: JSONObject): Facts {
        val pop = best(statements(claims, "P1082"))
        var population: Long? = null; var popYear: Int? = null
        if (pop != null) runCatching {
            population = value(pop).getString("amount").toDouble().toLong()
            popYear = pop.optJSONObject("qualifiers")?.optJSONArray("P585")?.optJSONObject(0)?.optJSONObject("datavalue")?.optJSONObject("value")?.optString("time")?.let { yearOf(it) }
        }
        val ar = best(statements(claims, "P2046"))
        var area: Double? = null
        if (ar != null) runCatching {
            val v = value(ar); val amt = v.getString("amount").toDouble()
            area = when (v.optString("unit").substringAfterLast('/')) {
                KM2 -> amt; SQMI -> amt * 2.589988; HA -> amt / 100; M2 -> amt / 1e6; ACRE -> amt * 0.00404686; else -> null
            }
        }
        var founded: String? = null; var label = "Founded"
        for ((prop, lab) in listOf("P571" to "Founded", "P1249" to "First recorded")) {
            val st = best(statements(claims, prop)) ?: continue
            val f = runCatching { dateText(value(st)) }.getOrNull() ?: continue
            founded = f; label = lab; break
        }
        return Facts(population, popYear, area, founded, label, historyOf(claims))
    }

    /** Every dated population statement (census series etc.), one value per year, oldest first. */
    fun historyOf(claims: JSONObject): List<Pair<Int, Long>> {
        val m = java.util.TreeMap<Int, Long>()
        for (st in statements(claims, "P1082")) {
            if (st.optString("rank") == "deprecated") continue
            runCatching {
                val y = st.getJSONObject("qualifiers").getJSONArray("P585").getJSONObject(0).getJSONObject("datavalue").getJSONObject("value").getString("time").let { yearOf(it) } ?: return@runCatching
                m[y] = value(st).getString("amount").toDouble().toLong()
            }
        }
        return m.map { it.key to it.value }
    }

    /** First and last year mentioned in era strings such as "1855–1998", "1890s–present", "c. 1860"; null when there are none. */
    fun eraRange(eras: List<String>, nowYear: Int = java.time.Year.now().value): Pair<Int, Int>? {
        var lo = Int.MAX_VALUE; var hi = Int.MIN_VALUE
        for (e in eras) {
            if (e.contains("BC")) continue
            val ys = Regex("(?<![0-9])(1[0-9]{3}|20[0-9]{2})(?![0-9])").findAll(e).map { it.value.toInt() }.toList()
            if (ys.isEmpty()) continue
            lo = minOf(lo, ys.min()); hi = maxOf(hi, if (e.contains("present") || e.trimEnd().endsWith("–")) nowYear else ys.max())
        }
        return if (lo > hi) null else lo to hi
    }

    /** Up to [max] population points that bracket the years an article covers: those inside the range (padded by a census gap), else the nearest either side. */
    fun relevantHistory(h: List<Pair<Int, Long>>, range: Pair<Int, Int>, max: Int = 6): List<Pair<Int, Long>> {
        if (h.isEmpty()) return h
        val (lo, hi) = range
        var pts = h.filter { it.first in (lo - 5)..(hi + 10) }
        if (pts.isEmpty()) pts = listOfNotNull(h.lastOrNull { it.first < lo }, h.firstOrNull { it.first > hi })
        if (pts.size > max) pts = (0 until max).map { pts[Math.round(it * (pts.size - 1) / (max - 1).toDouble()).toInt()] }.distinct()
        return pts
    }

    // ---- Wikipedia infobox fallback (when Wikidata lacks a value) ----

    private fun field(wt: String, name: String): String? {
        val m = Regex("(?m)^\\s*\\|\\s*" + Regex.escape(name) + "\\s*=([^\\n]*)").find(wt) ?: return null
        return m.groupValues[1].replace(Regex("<ref[^>]*/>|<ref[^>]*>.*?</ref>|<!--.*?-->"), "").trim().ifBlank { null }
    }

    private fun firstNumber(s: String): Double? =
        Regex("(\\d[\\d,]*\\.?\\d*)").find(s.replace(Regex("\\{\\{[Cc]onvert\\|"), ""))?.value?.replace(",", "")?.toDoubleOrNull()

    /** Population, area and founding from an infobox settlement; any field it lacks stays null. */
    fun infobox(wt: String): Facts {
        val pop = field(wt, "population_total")?.let { firstNumber(it) }?.toLong()?.takeIf { it > 0 }
        val popYear = field(wt, "population_as_of")?.let { Regex("(1[0-9]{3}|20[0-9]{2})").find(it)?.value?.toInt() }
        var area: Double? = null
        for ((f, k) in listOf("area_total_km2" to 1.0, "area_total_sq_mi" to 2.589988, "area_km2" to 1.0, "area_total_ha" to 0.01, "area_total_acre" to 0.00404686)) {
            val n = field(wt, f)?.let { firstNumber(it) }
            if (n != null && n > 0) { area = n * k; break }
        }
        var founded: String? = null; var label = "Founded"
        for (suffix in listOf("", "1", "2", "3", "4")) {
            val title = field(wt, "established_title$suffix")?.lowercase() ?: continue
            val date = field(wt, "established_date$suffix") ?: continue
            if (!Regex("found|settl|establish|laid out|platted").containsMatchIn(title) || title.contains("incorporat")) continue
            val txt = date.replace(Regex("\\{\\{[^|}]*\\|([^}]*)}}"), "$1").replace(Regex("\\[\\[(?:[^|\\]]*\\|)?([^\\]]*)]]"), "$1").replace(Regex("[|]"), " ").trim()
            val y = Regex("(1[0-9]{3}|20[0-9]{2})").find(txt)?.value ?: continue
            founded = Regex("\\d{1,2} [A-Z][a-z]+ $y|[A-Z][a-z]+ \\d{1,2}, $y|[A-Z][a-z]+ $y").find(txt)?.value ?: y
            label = if (title.contains("settl")) "Settled" else "Founded"
            break
        }
        if (founded == null) for (suffix in listOf("", "1", "2", "3", "4")) {     // last resort: the incorporation date
            val title = field(wt, "established_title$suffix")?.lowercase() ?: continue
            val txt = field(wt, "established_date$suffix") ?: continue
            if (!title.contains("incorporat")) continue
            val y = Regex("(1[0-9]{3}|20[0-9]{2})").find(txt)?.value ?: continue
            founded = Regex("\\d{1,2} [A-Z][a-z]+ $y|[A-Z][a-z]+ \\d{1,2}, $y|[A-Z][a-z]+ $y").find(txt)?.value ?: y
            label = "Incorporated"; break
        }
        return Facts(pop, popYear, area, founded, label)
    }

    /** "was first founded in 1850 as Union" in the Wikipedia lead; null when the lead says nothing like it. */
    fun foundedFromText(extract: String): Facts? {
        val m = Regex("\\b(founded|settled|established|laid out)\\b[^.]{0,40}?\\b(?:in|by|around|about) (?:c\\. )?(1[0-9]{3}|20[0-9]{2})").find(extract) ?: return null
        return Facts(null, null, null, m.groupValues[2], if (m.groupValues[1] == "settled") "Settled" else "Founded")
    }

    /** Wikidata, then the infobox, then the lead sentence; an incorporation date is used only when nothing says when the place was founded. */
    fun combine(wd: Facts?, ib: Facts?, lead: Facts?): Facts {
        val b = merge(wd, ib)
        if (lead?.founded != null && (b.founded == null || b.foundedLabel == "Incorporated"))
            return Facts(b.population, b.popYear, b.areaKm2, lead.founded, lead.foundedLabel, b.history)
        return b
    }

    /** Wikidata first; the infobox only fills what it left empty. */
    fun merge(primary: Facts?, fallback: Facts?): Facts {
        if (primary == null) return fallback ?: Facts(null, null, null, null, "Founded")
        if (fallback == null) return primary
        return Facts(primary.population ?: fallback.population, if (primary.population != null) primary.popYear else fallback.popYear,
            primary.areaKm2 ?: fallback.areaKm2, primary.founded ?: fallback.founded, if (primary.founded != null) primary.foundedLabel else fallback.foundedLabel, primary.history)
    }

    private val months = listOf("January", "February", "March", "April", "May", "June", "July", "August", "September", "October", "November", "December")

    /** Wikidata time value to text at the precision it carries; BC dates are skipped (not meaningful for settlements here). */
    fun dateText(v: JSONObject): String? {
        val t = v.getString("time"); val prec = v.optInt("precision", 9)
        val m = Regex("^\\+(\\d+)-(\\d\\d)-(\\d\\d)").find(t) ?: return null
        val y = m.groupValues[1].toInt(); val mo = m.groupValues[2].toInt(); val d = m.groupValues[3].toInt()
        return when {
            prec >= 11 && mo in 1..12 && d > 0 -> "$d ${months[mo - 1]} $y"
            prec == 10 && mo in 1..12 -> "${months[mo - 1]} $y"
            prec == 9 -> "$y"
            prec == 8 -> "${y / 10 * 10}s"
            prec == 7 -> "${y / 100 + 1}${suffix(y / 100 + 1)} century"   // Wikidata stores the 19th century as 1800
            else -> null
        }
    }

    private fun suffix(n: Int) = if (n % 100 in 11..13) "th" else when (n % 10) { 1 -> "st"; 2 -> "nd"; 3 -> "rd"; else -> "th" }

    fun populationText(f: Facts): String? = f.population?.let { String.format(Locale.US, "%,d", it) }
    fun popNote(f: Facts): String? = f.popYear?.let { "$it" }

    /** "11.2 km² (4.3 sq mi)"; small areas keep a decimal. */
    fun areaText(km2: Double): String {
        val km = if (km2 >= 100) String.format(Locale.US, "%,.0f", km2) else String.format(Locale.US, "%.1f", km2)
        val mi = km2 / 2.589988
        val mis = if (mi >= 100) String.format(Locale.US, "%,.0f", mi) else String.format(Locale.US, "%.1f", mi)
        return "$km km² ($mis sq mi)"
    }

    // ---- our own articles ----

    class Mention(val article: Article, val place: Place)

    /** Articles whose Places pin this settlement: same name (or "Name station" etc. within 2 km) and within 8 km of the label. */
    fun mentions(articles: List<Article>, name: String, lat: Double, lon: Double): List<Mention> {
        val n = norm(name)
        val out = ArrayList<Mention>()
        for (a in articles) {
            if (a.companionOf != null) continue
            var bestPlace: Place? = null; var bestD = Double.MAX_VALUE
            for (p in a.places) {
                val pn = norm(p.name)
                val d = distanceKm(lat, lon, p.lat, p.lon)
                val exact = pn == n && d <= 8.0
                val loose = pn.startsWith("$n ") && d <= 2.0
                if ((exact || loose) && d < bestD) { bestD = d; bestPlace = p }
            }
            bestPlace?.let { out.add(Mention(a, it)) }
        }
        return out.sortedBy { it.article.title.lowercase() }
    }

    /** Dated events from the mentioning articles whose text names the settlement, oldest first. */
    fun events(all: List<HistEvent>, ms: List<Mention>, name: String, max: Int = 4): List<HistEvent> {
        val ids = ms.map { it.article.id }.toSet()
        val re = Regex("\\b" + Regex.escape(name) + "\\b", RegexOption.IGNORE_CASE)
        return all.filter { it.article in ids && re.containsMatchIn(it.text) }.sortedBy { it.date }.take(max)
    }
}
