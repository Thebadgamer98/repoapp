package com.railhistory.app

import android.content.Intent
import android.graphics.Color
import android.graphics.Typeface
import android.os.Bundle
import android.view.View
import android.view.ViewGroup
import android.widget.ImageView
import android.widget.LinearLayout
import android.widget.TextView
import androidx.appcompat.app.AlertDialog
import androidx.appcompat.widget.PopupMenu
import androidx.fragment.app.Fragment
import androidx.recyclerview.widget.LinearLayoutManager
import androidx.recyclerview.widget.RecyclerView
import java.time.LocalDate
import java.time.format.DateTimeFormatter
import java.util.Random

/** Home: Community (featured article, on this day, picture of the day) and For you, with category chips. */
class HomeFragment : Fragment(R.layout.fragment_home) {
    private val act get() = requireActivity() as MainActivity
    private lateinit var adapter: RowAdapter
    private lateinit var chips: LinearLayout
    private lateinit var tabCommunity: TextView
    private lateinit var tabForYou: TextView
    private var tab = 0
    private var cat: String? = null
    private var cats: List<String?> = emptyList()

    override fun onViewCreated(view: View, savedInstanceState: Bundle?) {
        adapter = RowAdapter(
            onClick = { a, via -> act.openArticle(a, via) },
            onLongClick = { a, via -> act.showSheet(a, via, null) { refresh() } },
        )
        view.findViewById<RecyclerView>(R.id.list).apply { layoutManager = LinearLayoutManager(context); adapter = this@HomeFragment.adapter }
        chips = view.findViewById(R.id.chips)
        tabCommunity = view.findViewById(R.id.tabCommunity)
        tabForYou = view.findViewById(R.id.tabForYou)
        tabCommunity.setOnClickListener { tab = 0; cat = null; refresh() }
        tabForYou.setOnClickListener { tab = 1; cat = null; refresh() }
        view.findViewById<View>(R.id.btnMenu).setOnClickListener { showMenu(it) }
        view.findViewById<View>(R.id.appTitle).setOnLongClickListener { act.checkForUpdates(); true }
        buildChips()
    }

    override fun onResume() {
        super.onResume()
        refresh()
    }

    private fun showMenu(anchor: View) {
        val m = PopupMenu(requireContext(), anchor)
        listOf("Street map test (San Francisco)", "Settings", "Categories", "Random article", "Timeline", "Check for updates", "Send feedback", "Request an article", "About").forEachIndexed { i, t -> m.menu.add(0, i, i, t) }
        m.setOnMenuItemClickListener {
            when (it.itemId) {
                0 -> startActivity(Intent(requireContext(), PlacesActivity::class.java).putExtra("street", true).putExtra("focus", "sf-street-railway"))
                1 -> SettingsActivity.open(requireContext())
                2 -> CategoryActivity.open(requireContext(), null)
                3 -> {
                    val all = Catalog.load(requireContext())
                    val pool = all.filter { a -> a.id != act.store.last() }.ifEmpty { all }
                    act.openArticle(pool.random(), "random")
                }
                4 -> act.selectTab(R.id.tab_activity)
                5 -> act.checkForUpdates()
                6 -> FeedbackActivity.open(requireContext())
                7 -> ArticleRequestActivity.open(requireContext())
                else -> AlertDialog.Builder(requireContext())
                    .setTitle("Railway History")
                    .setMessage("Build ${Updater.installed}.\n\nEvery article is stored on your device and works offline. Your reading history, saved articles and lists never leave it.")
                    .setPositiveButton("OK", null).show()
            }
            true
        }
        m.show()
    }

    private fun buildChips() {
        val all = Catalog.load(requireContext())
        val counts = all.flatMap { it.categories }.groupingBy { it }.eachCount()
        cats = listOf<String?>(null) + counts.entries.sortedWith(compareByDescending<Map.Entry<String, Int>> { it.value }.thenBy { it.key })
            .take(14).map { it.key }
        chips.removeAllViews()
        val dp = resources.displayMetrics.density
        for (c in cats) {
            val tv = TextView(requireContext())
            tv.text = c ?: "All"
            tv.textSize = 13f
            tv.setPadding((14 * dp).toInt(), (7 * dp).toInt(), (14 * dp).toInt(), (7 * dp).toInt())
            val lp = LinearLayout.LayoutParams(ViewGroup.LayoutParams.WRAP_CONTENT, ViewGroup.LayoutParams.WRAP_CONTENT)
            lp.marginEnd = (8 * dp).toInt()
            tv.layoutParams = lp
            tv.setOnClickListener { cat = c; refresh() }
            chips.addView(tv)
        }
    }

    private fun style() {
        for (i in 0 until chips.childCount) {
            val tv = chips.getChildAt(i) as TextView
            val on = cats[i] == cat
            tv.setBackgroundResource(if (on) R.drawable.bg_chip_on else R.drawable.bg_chip)
            tv.setTextColor(if (on) Color.WHITE else requireContext().getColor(R.color.ink))
        }
        for ((tv, on) in listOf(tabCommunity to (tab == 0), tabForYou to (tab == 1))) {
            tv.setTextColor(requireContext().getColor(if (on) R.color.accent else R.color.muted))
            tv.setTypeface(null, if (on) Typeface.BOLD else Typeface.NORMAL)
            tv.setBackgroundResource(if (on) R.drawable.bg_tab_on else 0)
        }
    }

    private fun refresh() {
        if (view == null) return
        style()
        val ctx = requireContext()
        val all = Catalog.load(ctx)
        val rows = ArrayList<Row>()
        val c = cat
        if (c != null) {
            val hits = all.filter { it.categories.contains(c) }.sortedBy { it.title.lowercase() }
            rows.add(Row.Header("$c (${hits.size})"))
            hits.forEach { rows.add(Row.Item(it)) }
        } else if (tab == 0) community(rows, all) else forYou(rows, all)
        adapter.submit(rows)
    }

    private fun community(rows: MutableList<Row>, all: List<Article>) {
        val ctx = requireContext()
        val today = LocalDate.now()
        rows.add(Row.Header("Today – " + today.format(DateTimeFormatter.ofPattern("MMM dd, yyyy")), small = true))

        val pool = all.filter { it.hero != null && it.companionOf == null }.ifEmpty { all.filter { it.thumb != null } }.ifEmpty { all }
        val day = today.toEpochDay().toInt()
        val featured = pool[Math.floorMod(day, pool.size)]
        rows.add(Row.Custom(R.layout.item_hero) { v -> bindHero(v, featured, "Featured article", true, featured.subtitle) })

        val (events, exact) = Events.forDay(ctx, today)
        if (events.isNotEmpty()) {
            rows.add(Row.Header(if (exact) "On this day" else "Around this time of year"))
            for (e in events) {
                val a = Catalog.byId(ctx, e.article) ?: continue
                rows.add(Row.Custom(R.layout.item_event) { v ->
                    v.findViewById<TextView>(R.id.evYear).text = e.date.year.toString()
                    v.findViewById<TextView>(R.id.evText).text = e.text
                    v.findViewById<TextView>(R.id.evArticle).text =
                        (if (exact) "" else e.date.format(DateTimeFormatter.ofPattern("MMM d")) + " · ") + a.title
                    v.setOnClickListener { act.openArticle(a, "feed") }
                })
            }
        }

        val facts = Facts.forDay(ctx, day.toLong())
        if (facts.isNotEmpty()) {
            rows.add(Row.Header("Did you know"))
            for (f in facts) {
                val a = Catalog.byId(ctx, f.article) ?: continue
                rows.add(Row.Custom(R.layout.item_event) { v ->
                    v.findViewById<TextView>(R.id.evYear).text = "…"
                    v.findViewById<TextView>(R.id.evText).text = "that " + f.text
                    v.findViewById<TextView>(R.id.evArticle).text = a.title
                    v.setOnClickListener { act.openArticle(a, "feed") }
                })
            }
        }

        val picPool = pool.filter { it.leadCaption != null && it.id != featured.id }
        if (picPool.isNotEmpty()) {
            val pic = picPool[Math.floorMod(day * 31 + 7, picPool.size)]
            rows.add(Row.Header("Picture of the day"))
            rows.add(Row.Custom(R.layout.item_hero) { v -> bindHero(v, pic, "", false, pic.leadCaption) })
        }

        rows.add(Row.Custom(R.layout.item_promo) { v ->
            v.findViewById<TextView>(R.id.promoTitle).text = "Places"
            v.findViewById<TextView>(R.id.promoText).text = "Browse railway history on the map"
            v.setOnClickListener { act.selectTab(R.id.tab_places) }
        })

        rows.add(Row.Header("All articles (${all.size})"))
        all.sortedBy { it.title.lowercase() }.forEach { rows.add(Row.Item(it)) }
    }

    private fun forYou(rows: MutableList<Row>, all: List<Article>) {
        val ctx = requireContext()
        val store = act.store
        val byId = all.associateBy { it.id }
        val last = store.last()?.let { byId[it] }
        val seen = HashSet<String>()
        if (last != null) {
            seen.add(last.id)
            rows.add(Row.Header("Continue reading"))
            rows.add(Row.Item(last, "continue", pct = (store.scrollPct(last.id) * 100).toInt()))
            val related = all.filter { it.id != last.id && it.categories.any { c -> last.categories.contains(c) } }
                .sortedByDescending { a -> a.categories.count { c -> last.categories.contains(c) } }.take(3)
            if (related.isNotEmpty()) {
                rows.add(Row.Header("Because you read ${last.title}"))
                related.forEach { rows.add(Row.Item(it)); seen.add(it.id) }
            }
        }
        val most = Visits.get(ctx).mostRead(4).mapNotNull { byId[it] }.filter { it.id !in seen }.take(3)
        if (most.isNotEmpty()) {
            rows.add(Row.Header("Most read"))
            most.forEach { rows.add(Row.Item(it)); seen.add(it.id) }
        }
        val rnd = all.filter { it.id !in seen }.shuffled(Random(LocalDate.now().toEpochDay())).take(3)
        rows.add(Row.Header("Random picks"))
        rnd.forEach { rows.add(Row.Item(it)) }
        if (last == null) rows.add(Row.Empty("Read a few articles and suggestions based on them appear here."))
    }

    private fun bindHero(v: View, a: Article, kicker: String, full: Boolean, desc: String?) {
        val ctx = requireContext()
        v.clipToOutline = true
        val bmp = Thumbs.hero(ctx, a)
        val img = v.findViewById<ImageView>(R.id.heroImage)
        val tile = v.findViewById<TextView>(R.id.heroTile)
        if (bmp != null) {
            img.setImageBitmap(bmp); img.visibility = View.VISIBLE; tile.visibility = View.GONE
        } else {
            img.visibility = View.GONE; tile.visibility = View.VISIBLE
            tile.setBackgroundColor(regionColor(a.region))
            tile.text = a.title.firstOrNull { it.isLetterOrDigit() }?.uppercase() ?: "R"
        }
        v.findViewById<TextView>(R.id.heroKicker).apply { text = kicker.uppercase(); visibility = if (kicker.isEmpty()) View.GONE else View.VISIBLE }
        v.findViewById<TextView>(R.id.heroTitle).text = a.title
        v.findViewById<TextView>(R.id.heroDesc).text = desc
        val lead = v.findViewById<TextView>(R.id.heroLead)
        lead.text = Catalog.lead(ctx, a)
        lead.visibility = if (full) View.VISIBLE else View.GONE
        v.findViewById<View>(R.id.heroActions).visibility = if (full) View.VISIBLE else View.GONE
        val save = v.findViewById<ImageView>(R.id.heroSave)
        fun paint() { if (act.store.isBookmarked(a.id)) save.setColorFilter(0xFFFFC857.toInt()) else save.setColorFilter(Color.WHITE) }
        paint()
        save.setOnClickListener { act.store.toggleBookmark(a.id); paint() }
        v.findViewById<View>(R.id.heroShare).setOnClickListener { shareArticle(requireActivity(), a) }
        v.setOnClickListener { act.openArticle(a, "feed") }
        v.setOnLongClickListener { act.showSheet(a, "feed", null) { refresh() }; true }
    }
}
