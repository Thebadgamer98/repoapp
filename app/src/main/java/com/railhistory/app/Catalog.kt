package com.railhistory.app

import android.content.Context
import org.json.JSONArray
import org.json.JSONObject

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
) {
    val url get() = "file:///android_asset/articles/$id.html"
    /** The grey line under a title: shortDesc, or for pages without one, kind and region. */
    val subtitle: String get() = shortDesc ?: listOf(kind, region).joinToString(" · ")
    val haystack: String =
        (listOf(title, shortDesc ?: "", blurb, region, era, kind) + tags).joinToString(" ").lowercase()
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
