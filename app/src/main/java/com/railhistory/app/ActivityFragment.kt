package com.railhistory.app

import android.graphics.Color
import android.os.Bundle
import android.view.View
import android.widget.LinearLayout
import android.widget.TextView
import androidx.fragment.app.Fragment
import androidx.recyclerview.widget.LinearLayoutManager
import androidx.recyclerview.widget.RecyclerView
import java.time.Instant
import java.time.LocalDate
import java.time.ZoneId

/** Activity: local reading statistics and the timeline, all from the on-device reading log. */
class ActivityFragment : Fragment(R.layout.fragment_activity) {
    private val act get() = requireActivity() as MainActivity
    private lateinit var adapter: RowAdapter

    override fun onViewCreated(view: View, savedInstanceState: Bundle?) {
        adapter = RowAdapter(
            onClick = { a, via -> act.openArticle(a, via) },
            onLongClick = { a, via -> act.showSheet(a, via, null) { refresh() } },
        )
        view.findViewById<RecyclerView>(R.id.list).apply { layoutManager = LinearLayoutManager(context); adapter = this@ActivityFragment.adapter }
    }

    override fun onResume() { super.onResume(); refresh() }

    private fun refresh() {
        if (view == null) return
        val ctx = requireContext()
        val zone = ZoneId.systemDefault()
        val today = LocalDate.now()
        val byId = Catalog.load(ctx).associateBy { it.id }
        val visits = Visits.get(ctx)
        val now = System.currentTimeMillis()

        val weekFrom = now - 7L * 24 * 3600 * 1000
        val weekVisits = visits.since(weekFrom)
        val weekSec = weekVisits.sumOf { it.seconds }
        val monthStart = today.withDayOfMonth(1)
        val monthVisits = visits.since(monthStart.atStartOfDay(zone).toInstant().toEpochMilli())
        val readIds = monthVisits.map { it.article }.toSet()
        val savedThisMonth = act.store.bookmarks().count { act.store.savedAt(it) >= monthStart.atStartOfDay(zone).toInstant().toEpochMilli() }
        // Articles read per week of the month (days 1-7, 8-14, ...).
        val buckets = IntArray(5)
        monthVisits.groupBy { Instant.ofEpochMilli(it.openedAt).atZone(zone).toLocalDate().let { d -> (d.dayOfMonth - 1) / 7 } }
            .forEach { (b, vs) -> buckets[b] = vs.map { it.article }.toSet().size }
        val weeksSoFar = (today.dayOfMonth - 1) / 7 + 1

        // Categories of what was read this month, by number of visits.
        val catCounts = HashMap<String, Int>()
        monthVisits.forEach { v -> byId[v.article]?.categories?.forEach { catCounts.merge(it, 1, Int::plus) } }
        val topCats = catCounts.entries.sortedWith(compareByDescending<Map.Entry<String, Int>> { it.value }.thenBy { it.key }).take(5)

        val rows = ArrayList<Row>()
        rows.add(Row.Custom(R.layout.item_stat_week) { v ->
            v.findViewById<TextView>(R.id.statWeek).text = formatDuration(weekSec).let { if (weekSec < 60) "0m" else it }
            v.findViewById<TextView>(R.id.statWeekSub).text =
                "${weekVisits.map { it.article }.toSet().size} articles in the last 7 days"
        })
        rows.add(Row.Custom(R.layout.item_stat_month) { v ->
            v.findViewById<TextView>(R.id.statRead).text = readIds.size.toString()
            v.findViewById<TextView>(R.id.statSaved).text = savedThisMonth.toString()
            v.findViewById<BarChartView>(R.id.statBars).values = buckets.take(weeksSoFar)
        })
        rows.add(Row.Custom(R.layout.item_stat_cats) { v ->
            val box = v.findViewById<LinearLayout>(R.id.statCats)
            box.removeAllViews()
            val dp = resources.displayMetrics.density
            if (topCats.isEmpty()) {
                box.addView(TextView(ctx).apply {
                    text = "Categories appear here once you read articles that have them."
                    setTextColor(ctx.getColor(R.color.muted)); textSize = 14f
                })
            }
            val max = topCats.firstOrNull()?.value ?: 1
            for ((name, n) in topCats) {
                val row = LinearLayout(ctx).apply { orientation = LinearLayout.VERTICAL; setPadding(0, (4 * dp).toInt(), 0, (4 * dp).toInt()) }
                row.addView(TextView(ctx).apply {
                    text = "$name · $n"; setTextColor(ctx.getColor(R.color.ink)); textSize = 14.5f
                })
                row.addView(View(ctx).apply {
                    setBackgroundColor(ctx.getColor(R.color.accent))
                    layoutParams = LinearLayout.LayoutParams(0, (4 * dp).toInt()).also { it.topMargin = (3 * dp).toInt() }
                })
                box.addView(row)
                // Bar widths are set after layout so they scale with the card.
                box.post {
                    val bar = row.getChildAt(1)
                    bar.layoutParams = (bar.layoutParams as LinearLayout.LayoutParams).also { it.width = (box.width * n / max.toFloat()).toInt().coerceAtLeast((8 * dp).toInt()) }
                }
            }
        })

        rows.add(Row.Header("Timeline"))
        val log = visits.recent(150)
        if (log.isEmpty()) rows.add(Row.Empty("Articles you read show up here, newest first, with how you reached them."))
        var lastDay: LocalDate? = null
        for (vis in log) {
            val a = byId[vis.article] ?: continue
            val d = Instant.ofEpochMilli(vis.openedAt).atZone(zone).toLocalDate()
            if (d != lastDay) { rows.add(Row.Header(dayLabel(d), small = true)); lastDay = d }
            val icon = when (vis.via) { "search" -> R.drawable.ic_search; "link" -> R.drawable.ic_link; else -> 0 }
            rows.add(Row.Item(a, "feed", tags = if (vis.seconds >= 30) "Read for ${formatDuration(vis.seconds)}" else null, viaIcon = icon))
        }
        adapter.submit(rows)
    }
}
