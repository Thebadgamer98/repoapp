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

    class Facts(val population: Long?, val popYear: Int?, val areaKm2: Double?, val founded: String?, val foundedLabel: String)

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
        return Facts(population, popYear, area, founded, label)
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
