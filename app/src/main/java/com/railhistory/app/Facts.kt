package com.railhistory.app

import android.content.Context
import org.json.JSONArray

data class Fact(val text: String, val article: String)

/** "Did you know" facts from assets/facts.json (built by tools/events.py from each article's own text). */
object Facts {
    @Volatile private var cache: List<Fact>? = null

    fun load(ctx: Context): List<Fact> {
        cache?.let { return it }
        val out = ArrayList<Fact>()
        runCatching {
            val arr = JSONArray(ctx.assets.open("facts.json").bufferedReader().use { it.readText() })
            for (i in 0 until arr.length()) {
                val o = arr.getJSONObject(i)
                out.add(Fact(o.getString("text"), o.getString("article")))
            }
        }
        cache = out
        return out
    }

    /** Three facts for the day, from different articles where possible, rotating with the date. */
    fun forDay(ctx: Context, epochDay: Long, n: Int = 3): List<Fact> {
        val all = load(ctx)
        if (all.isEmpty()) return emptyList()
        val start = Math.floorMod(epochDay * n, all.size.toLong()).toInt()
        val picked = ArrayList<Fact>()
        for (i in all.indices) {
            val f = all[(start + i) % all.size]
            if (picked.none { it.article == f.article }) picked.add(f)
            if (picked.size == n) break
        }
        return picked
    }
}
