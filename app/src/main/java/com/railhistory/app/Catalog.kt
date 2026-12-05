package com.railhistory.app

import android.content.Context
import org.json.JSONArray
import org.json.JSONObject

data class Place(val name: String, val lat: Double, val lon: Double, val section: String?)

data class Article(
    val id: String,
    val title: String,
    val blurb: String,
    val region: String,
    val era: String,
    val kind: String,
    val tags: List<String>,
    val sizeKb: Int,
    /** Wikipedia-style one-liner shown under the title ("City-owned freight railroad in Tacoma"). */
    val shortDesc: String? = null,
    /** Set for companion pages (maps, explainers) that belong to a main article. */
    val companionOf: String? = null,
    /** Lead image rendered as a feed thumbnail (asset paths), null for legacy pages. */
    val thumb: String? = null,
    val thumbDark: String? = null,
    /** Centre point for the Places map, null for articles with no single place (fictional or non-spatial). */
    val lat: Double? = null,
    val lon: Double? = null,
    /** Named places inside the article (stations, towns), each with the section it is discussed in. */
    val places: List<Place> = emptyList(),
    /** 720x540 hero images (assets paths) for the Home hero card; null for legacy pages. */
    val hero: String? = null,
    val heroDark: String? = null,
    val leadCaption: String? = null,
    val categories: List<String> = emptyList(),
) {
    val url get() = "file:///android_asset/articles/$id.html"
    /** The grey line under a title: shortDesc, or for pages without one, kind and region. */
    val subtitle: String get() = shortDesc ?: listOf(kind, region).joinToString(" · ")
    val haystack: String =
        (listOf(title, shortDesc ?: "", blurb, region, era, kind) + tags + categories).joinToString(" ").lowercase()
}

object Catalog {
    @Volatile private var cache: List<Article>? = null

    fun load(ctx: Context): List<Article> {
        cache?.let { return it }
        val text = ctx.assets.open("catalog.json").bufferedReader().use { it.readText() }
        val arr = JSONArray(text)
        val out = ArrayList<Article>(arr.length())
        for (i in 0 until arr.length()) {
            val o = arr.getJSONObject(i)
            val tg = o.optJSONArray("tags")
            val tags = ArrayList<String>()
            if (tg != null) for (j in 0 until tg.length()) tags.add(tg.getString(j))
            val lead = o.optJSONObject("leadImage")
            val co = o.optJSONObject("coords")
            val pl = o.optJSONArray("places")
            val places = ArrayList<Place>()
            if (pl != null) for (j in 0 until pl.length()) {
                val p = pl.getJSONObject(j)
                if (p.has("lat") && p.has("lon"))
                    places.add(Place(p.getString("name"), p.getDouble("lat"), p.getDouble("lon"), p.optString("section").takeIf { it.isNotEmpty() }))
            }
            val cg = o.optJSONArray("categories")
            val cats = ArrayList<String>()
            if (cg != null) for (j in 0 until cg.length()) cats.add(cg.getString(j))
            out.add(
                Article(
                    id = o.getString("id"),
                    title = o.getString("title"),
                    blurb = o.getString("blurb"),
                    region = o.getString("region"),
                    era = o.getString("era"),
                    kind = o.getString("kind"),
                    tags = tags,
                    sizeKb = o.optInt("sizeKb", 0),
                    shortDesc = o.optString("shortDesc").takeIf { it.isNotEmpty() },
                    companionOf = o.optString("companionOf").takeIf { it.isNotEmpty() },
                    thumb = lead?.optString("thumb")?.takeIf { it.isNotEmpty() },
                    thumbDark = lead?.optString("thumbDark")?.takeIf { it.isNotEmpty() },
                    lat = co?.optDouble("lat")?.takeIf { !it.isNaN() },
                    lon = co?.optDouble("lon")?.takeIf { !it.isNaN() },
                    places = places,
                    hero = lead?.optString("hero")?.takeIf { it.isNotEmpty() },
                    heroDark = lead?.optString("heroDark")?.takeIf { it.isNotEmpty() },
                    leadCaption = lead?.optString("caption")?.takeIf { it.isNotEmpty() },
                    categories = cats,
                )
            )
        }
        cache = out
        return out
    }

    fun byId(ctx: Context, id: String): Article? = load(ctx).firstOrNull { it.id == id }

    @Volatile private var leads: Map<String, String>? = null

    /** Plain-text lead paragraphs from leads.json (built by tools/leads.py), falling back to the blurb. */
    fun lead(ctx: Context, a: Article): String {
        val m = leads ?: runCatching {
            val o = JSONObject(ctx.assets.open("leads.json").bufferedReader().use { it.readText() })
            o.keys().asSequence().associateWith { o.getString(it) }
        }.getOrDefault(emptyMap()).also { leads = it }
        return m[a.id]?.takeIf { it.isNotBlank() } ?: a.blurb
    }
}
