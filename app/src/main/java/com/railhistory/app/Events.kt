package com.railhistory.app

import android.content.Context
import org.json.JSONArray
import java.time.LocalDate

data class HistEvent(val date: LocalDate, val text: String, val article: String)

/** Dated events from assets/events.json (built by tools/events.py) for "On this day". */
object Events {
    @Volatile private var cache: List<HistEvent>? = null

    fun load(ctx: Context): List<HistEvent> {
        cache?.let { return it }
        val out = ArrayList<HistEvent>()
        runCatching {
            val arr = JSONArray(ctx.assets.open("events.json").bufferedReader().use { it.readText() })
            for (i in 0 until arr.length()) {
                val o = arr.getJSONObject(i)
                runCatching { out.add(HistEvent(LocalDate.parse(o.getString("date")), o.getString("text"), o.getString("article"))) }
            }
        }
        cache = out
        return out
    }

    /**
     * Events falling on today's month and day; when there are none, the next few events later
     * in the year (wrapping round), with exact = false so the screen can say so.
     * Events dated 1 January are treated as "year only" and skipped.
     */
    fun forDay(ctx: Context, today: LocalDate, max: Int = 3): Pair<List<HistEvent>, Boolean> {
        val all = load(ctx).filter { !(it.date.monthValue == 1 && it.date.dayOfMonth == 1) }
        val exact = all.filter { it.date.monthValue == today.monthValue && it.date.dayOfMonth == today.dayOfMonth }
        if (exact.isNotEmpty()) return exact.take(max) to true
        fun dist(e: HistEvent): Int {
            val d = e.date.withYear(today.year).let { if (it.isBefore(today)) it.plusYears(1) else it }
            return (d.toEpochDay() - today.toEpochDay()).toInt()
        }
        return all.sortedBy { dist(it) }.take(max) to false
    }
}
