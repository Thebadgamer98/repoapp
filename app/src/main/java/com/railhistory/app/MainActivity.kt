package com.railhistory.app

import android.content.Intent
import android.graphics.Color
import android.graphics.drawable.GradientDrawable
import android.os.Build
import android.os.Bundle
import android.util.Log
import android.text.Editable
import android.text.TextWatcher
import android.view.LayoutInflater
import android.view.View
import android.view.ViewGroup
import android.widget.EditText
import android.widget.ImageView
import android.widget.LinearLayout
import android.widget.ProgressBar
import android.widget.TextView
import android.widget.Toast
import androidx.appcompat.app.AppCompatActivity
import androidx.recyclerview.widget.LinearLayoutManager
import androidx.recyclerview.widget.RecyclerView
import java.time.LocalDate

sealed class Row {
    data class Header(val text: String) : Row()
    data class Card(val a: Article, val pct: Int = 0, val showProgress: Boolean = false, val via: String = "feed") : Row()
    data class Empty(val text: String) : Row()
}

private val PALETTE = intArrayOf(
    0xFF8A3B12.toInt(), 0xFF2F5F8A.toInt(), 0xFF4D7C4F.toInt(), 0xFF7A4F8A.toInt(),
    0xFFB5651D.toInt(), 0xFF3F6E73.toInt(), 0xFF8C6D1F.toInt(), 0xFF9A3B4F.toInt(),
)

fun regionColor(region: String): Int = PALETTE[Math.floorMod(region.hashCode(), PALETTE.size)]

class MainActivity : AppCompatActivity() {
    private lateinit var store: Store
    private lateinit var all: List<Article>
    private lateinit var adapter: ArticleAdapter
    private lateinit var chips: LinearLayout
    private var query = ""
    private var region: String? = null
    private var savedOnly = false
    private lateinit var banner: TextView
    private var newerBuild = 0
    private var installing = false
    private var resumeInstall = false
    private var awaitingInstaller = false
    private var leftForInstaller = false

    override fun onCreate(savedInstanceState: Bundle?) {
        super.onCreate(savedInstanceState)
        setContentView(R.layout.activity_main)
        store = Store(this)
        all = Catalog.load(this)

        adapter = ArticleAdapter(
            onClick = { a, via -> open(a, via) },
            onLongClick = { a, via -> ArticleSheet.show(this, a, via, detailFor(via)) { refresh() } },
        )
        val list = findViewById<RecyclerView>(R.id.list)
        list.layoutManager = LinearLayoutManager(this)
        list.adapter = adapter

        chips = findViewById(R.id.chips)
        buildChips()

        findViewById<EditText>(R.id.search).addTextChangedListener(object : TextWatcher {
            override fun beforeTextChanged(s: CharSequence?, st: Int, c: Int, a: Int) {}
            override fun onTextChanged(s: CharSequence?, st: Int, b: Int, c: Int) {}
            override fun afterTextChanged(s: Editable?) {
                query = s?.toString()?.trim()?.lowercase() ?: ""
                refresh()
            }
        })

        findViewById<TextView>(R.id.btnRandom).setOnClickListener {
            val pool = all.filter { it.id != store.last() }.ifEmpty { all }
            open(pool.random(), "random")
        }
        findViewById<TextView>(R.id.btnFeedback).setOnClickListener { FeedbackActivity.open(this) }
        banner = findViewById(R.id.updateBanner)
        banner.setOnClickListener { startUpdate() }
        findViewById<TextView>(R.id.appTitle).setOnLongClickListener {
            Toast.makeText(this, "Checking for updates…", Toast.LENGTH_SHORT).show()
            Updater.check(this, force = true, onLatest = {
                Toast.makeText(this, "You have build ${Updater.installed}. No newer build found.", Toast.LENGTH_SHORT).show()
            }) { showUpdate(it) }
            true
        }
        screenshotHooks(intent)
        findViewById<TextView>(R.id.btnSaved).setOnClickListener {
            savedOnly = !savedOnly
            (it as TextView).text = if (savedOnly) "★" else "☆"
            refresh()
        }
    }

    override fun onResume() {
        super.onResume()
        refresh()
        if (leftForInstaller) {
            // Back from the system prompt without updating (cancelled or failed): allow a retry.
            leftForInstaller = false; awaitingInstaller = false; installing = false
            if (newerBuild > 0) showUpdate(newerBuild)
        }
        Updater.check(this) { showUpdate(it) }
        if (resumeInstall && (Build.VERSION.SDK_INT < 26 || packageManager.canRequestPackageInstalls())) {
            resumeInstall = false
            startUpdate()
        }
    }

    override fun onPause() {
        super.onPause()
        if (awaitingInstaller) leftForInstaller = true
    }

    private fun showUpdate(build: Int) {
        if (installing) return
        newerBuild = build
        banner.text = "Update available: build $build (you have ${Updater.installed}). Tap to install."
        banner.visibility = View.VISIBLE
    }

    private fun startUpdate() {
        if (installing || newerBuild == 0) return
        installing = true
        banner.text = "Downloading update…"
        val started = Updater.install(this,
            onProgress = { pct ->
                banner.text = if (pct >= 100) "Opening installer…" else "Downloading update… $pct%"
                if (pct >= 100) awaitingInstaller = true
            },
            onError = { msg ->
                installing = false
                banner.text = "Update failed ($msg). Tap to retry."
            })
        if (!started) {
            installing = false
            resumeInstall = true
            showUpdate(newerBuild)
        }
    }

    private fun detailFor(via: String) = if (via == "search") query else null

    private fun open(a: Article, via: String) = ReaderActivity.open(this, a.id, via, detailFor(via))

    override fun onNewIntent(intent: Intent) {
        super.onNewIntent(intent)
        setIntent(intent)
        screenshotHooks(intent)
    }

    /**
     * Hooks for the emulator screenshot job (.github/workflows/screens.yml), e.g.
     * adb shell am start -n <pkg>/com.railhistory.app.MainActivity --es rh.open waverley-route --ez rh.contents true
     * They only open screens a reader can reach by tapping; nothing is changed.
     */
    private fun screenshotHooks(i: Intent) {
        i.getStringExtra("rh.open")?.let { id ->
            val b = Bundle()
            b.putBoolean("rh.contents", i.getBooleanExtra("rh.contents", false))
            b.putBoolean("rh.tapLink", i.getBooleanExtra("rh.tapLink", false))
            ReaderActivity.open(this, id, i.getStringExtra("rh.via") ?: "feed", null, null, b)
        }
        i.getStringExtra("rh.sheet")?.let { id -> Catalog.byId(this, id)?.let { ArticleSheet.show(this, it, "feed", null) } }
        if (i.getBooleanExtra("rh.logVisits", false)) {
            val v = Visits.get(this)
            val week = System.currentTimeMillis() - 7L * 24 * 3600 * 1000
            Log.i("RHVisits", "seconds this week: ${v.secondsSince(week)}")
            v.recent(20).forEach { Log.i("RHVisits", "${it.openedAt} ${it.article} ${it.seconds}s via=${it.via} detail=${it.detail ?: ""}") }
        }
        i.removeExtra("rh.open"); i.removeExtra("rh.sheet"); i.removeExtra("rh.logVisits")
    }

    private fun buildChips() {
        chips.removeAllViews()
        val regions = listOf<String?>(null) + all.map { it.region }.distinct().sorted()
        val dp = resources.displayMetrics.density
        for (r in regions) {
            val tv = TextView(this)
            tv.text = r ?: "All"
            tv.textSize = 13f
            tv.setPadding((14 * dp).toInt(), (7 * dp).toInt(), (14 * dp).toInt(), (7 * dp).toInt())
            val lp = LinearLayout.LayoutParams(ViewGroup.LayoutParams.WRAP_CONTENT, ViewGroup.LayoutParams.WRAP_CONTENT)
            lp.marginEnd = (8 * dp).toInt()
            tv.layoutParams = lp
            tv.setOnClickListener { region = r; styleChips(); refresh() }
            chips.addView(tv)
        }
        styleChips()
    }

    private fun styleChips() {
        val regions = listOf<String?>(null) + all.map { it.region }.distinct().sorted()
        for (i in 0 until chips.childCount) {
            val tv = chips.getChildAt(i) as TextView
            val on = regions[i] == region
            tv.setBackgroundResource(if (on) R.drawable.bg_chip_on else R.drawable.bg_chip)
            tv.setTextColor(if (on) Color.WHITE else getColor(R.color.ink))
        }
    }

    private fun refresh() {
        val rows = ArrayList<Row>()
        val filtering = query.isNotEmpty() || region != null || savedOnly
        val saved = store.bookmarks()
        if (!filtering) {
            val featured = all[(LocalDate.now().toEpochDay() % all.size).toInt()]
            rows.add(Row.Header("Featured article"))
            rows.add(Row.Card(featured))
            val last = store.last()?.let { id -> all.firstOrNull { it.id == id } }
            if (last != null) {
                rows.add(Row.Header("Continue reading"))
                rows.add(Row.Card(last, (store.scrollPct(last.id) * 100).toInt(), true, "continue"))
            }
            rows.add(Row.Header("All articles (${all.size})"))
            all.sortedBy { it.title.lowercase() }.forEach { rows.add(Row.Card(it)) }
        } else {
            val hits = all.filter { a ->
                (region == null || a.region == region) &&
                    (!savedOnly || saved.contains(a.id)) &&
                    (query.isEmpty() || query.split(" ").all { a.haystack.contains(it) })
            }.sortedBy { it.title.lowercase() }
            if (hits.isEmpty()) {
                rows.add(Row.Empty(if (savedOnly && query.isEmpty() && region == null)
                    "No saved articles yet. Tap ☆ while reading." else "No matching articles."))
            } else {
                rows.add(Row.Header(if (savedOnly) "Saved (${hits.size})" else "${hits.size} result" + if (hits.size == 1) "" else "s"))
                val via = if (query.isNotEmpty()) "search" else if (savedOnly) "saved" else "feed"
                hits.forEach { rows.add(Row.Card(it, via = via)) }
            }
        }
        adapter.submit(rows, saved, store.readSet())
    }
}

class ArticleAdapter(
    private val onClick: (Article, String) -> Unit,
    private val onLongClick: (Article, String) -> Unit,
) : RecyclerView.Adapter<RecyclerView.ViewHolder>() {
    private var rows: List<Row> = emptyList()
    private var saved: Set<String> = emptySet()
    private var read: Set<String> = emptySet()

    fun submit(r: List<Row>, s: Set<String>, rd: Set<String>) {
        rows = r; saved = s; read = rd
        notifyDataSetChanged()
    }

    override fun getItemCount() = rows.size

    override fun getItemViewType(position: Int) = when (rows[position]) {
        is Row.Header -> 0
        is Row.Card -> 1
        is Row.Empty -> 2
    }

    override fun onCreateViewHolder(parent: ViewGroup, viewType: Int): RecyclerView.ViewHolder {
        val inf = LayoutInflater.from(parent.context)
        return when (viewType) {
            1 -> CardVH(inf.inflate(R.layout.item_article, parent, false))
            else -> TextVH(inf.inflate(R.layout.item_header, parent, false))
        }
    }

    override fun onBindViewHolder(holder: RecyclerView.ViewHolder, position: Int) {
        when (val row = rows[position]) {
            is Row.Header -> (holder as TextVH).bind(row.text, false)
            is Row.Empty -> (holder as TextVH).bind(row.text, true)
            is Row.Card -> (holder as CardVH).bind(row, saved.contains(row.a.id), read.contains(row.a.id), onClick, onLongClick)
        }
    }

    class TextVH(v: View) : RecyclerView.ViewHolder(v) {
        fun bind(t: String, small: Boolean) {
            val tv = itemView as TextView
            tv.text = t
            tv.textSize = if (small) 15f else 19f
        }
    }

    class CardVH(v: View) : RecyclerView.ViewHolder(v) {
        private val tile = v.findViewById<TextView>(R.id.tile)
        private val thumb = v.findViewById<ImageView>(R.id.thumb)
        private val title = v.findViewById<TextView>(R.id.title)
        private val desc = v.findViewById<TextView>(R.id.desc)
        private val blurb = v.findViewById<TextView>(R.id.blurb)
        private val meta = v.findViewById<TextView>(R.id.meta)
        private val star = v.findViewById<TextView>(R.id.star)
        private val progress = v.findViewById<ProgressBar>(R.id.progress)

        fun bind(row: Row.Card, isSaved: Boolean, isRead: Boolean, onClick: (Article, String) -> Unit, onLongClick: (Article, String) -> Unit) {
            val a = row.a
            val bg = GradientDrawable()
            bg.cornerRadius = 10f * itemView.resources.displayMetrics.density
            bg.setColor(regionColor(a.region))
            tile.background = bg
            tile.text = a.title.firstOrNull { it.isLetterOrDigit() }?.uppercase() ?: "R"
            val bmp = Thumbs.load(itemView.context, a)
            if (bmp != null) {
                val clip = GradientDrawable()
                clip.cornerRadius = bg.cornerRadius
                clip.setColor(Color.TRANSPARENT)
                thumb.background = clip
                thumb.clipToOutline = true
                thumb.setImageBitmap(bmp)
                thumb.visibility = View.VISIBLE
                tile.text = ""
            } else {
                thumb.setImageDrawable(null)
                thumb.visibility = View.GONE
            }
            title.text = a.title
            desc.text = a.subtitle
            blurb.text = a.blurb
            val size = if (a.sizeKb >= 1024) "%.1f MB".format(a.sizeKb / 1024f) else "${a.sizeKb} KB"
            // shortDesc already names the kind of article; the meta line keeps region, era and size.
            meta.text = listOf(a.region, a.era, size).joinToString(" · ") + if (isRead) " · read" else ""
            star.visibility = if (isSaved) View.VISIBLE else View.GONE
            if (row.showProgress && row.pct > 0) {
                progress.visibility = View.VISIBLE
                progress.progress = row.pct
            } else progress.visibility = View.GONE
            itemView.setOnClickListener { onClick(a, row.via) }
            itemView.setOnLongClickListener { onLongClick(a, row.via); true }
        }
    }
}
