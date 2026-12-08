package com.railhistory.app

import android.content.Context
import android.content.Intent
import android.os.Bundle
import android.speech.RecognizerIntent
import androidx.activity.result.contract.ActivityResultContracts
import android.os.Handler
import android.os.Looper
import android.text.Editable
import android.text.SpannableStringBuilder
import android.text.TextWatcher
import android.text.Spanned
import android.text.style.StyleSpan
import android.graphics.Typeface
import android.view.View
import android.view.inputmethod.EditorInfo
import android.view.inputmethod.InputMethodManager
import android.widget.EditText
import android.widget.TextView
import androidx.appcompat.app.AlertDialog
import androidx.fragment.app.Fragment
import androidx.recyclerview.widget.LinearLayoutManager
import androidx.recyclerview.widget.RecyclerView
import java.time.Instant
import java.time.ZoneId

/**
 * Search: type to find articles by title and description, then by words inside the articles
 * (offline full-text index). With nothing typed it shows recent searches and the reading
 * history grouped by day, each article with its thumbnail and description.
 */
class SearchFragment : Fragment(R.layout.fragment_search) {
    private val act get() = requireActivity() as MainActivity
    private lateinit var adapter: RowAdapter
    private lateinit var input: EditText
    private lateinit var clear: View
    private var query = ""
    private val handler = Handler(Looper.getMainLooper())
    private val run = Runnable { refresh() }
    // Live Wikipedia results for the current query (null while loading), fetched after a short pause in typing.
    private var wikiFor = ""
    private var wiki: Wiki.Res<List<Wiki.Hit>>? = null
    private val wikiRun = Runnable { fetchWiki() }

    override fun onViewCreated(view: View, savedInstanceState: Bundle?) {
        adapter = RowAdapter(
            onClick = { a, via -> remember(); act.openArticle(a, via, if (via == "search") query else null) },
            onLongClick = { a, via -> act.showSheet(a, via, if (via == "search") query else null) { refresh() } },
        )
        view.findViewById<RecyclerView>(R.id.list).apply { layoutManager = LinearLayoutManager(context); adapter = this@SearchFragment.adapter }
        input = view.findViewById(R.id.search)
        clear = view.findViewById(R.id.btnClear)
        input.addTextChangedListener(object : TextWatcher {
            override fun beforeTextChanged(s: CharSequence?, st: Int, c: Int, a: Int) {}
            override fun onTextChanged(s: CharSequence?, st: Int, b: Int, c: Int) {}
            override fun afterTextChanged(s: Editable?) {
                query = s?.toString()?.trim() ?: ""
                clear.visibility = if (query.isEmpty()) View.GONE else View.VISIBLE
                handler.removeCallbacks(run); handler.postDelayed(run, 120)
                handler.removeCallbacks(wikiRun)
                if (query.length >= 3 && query != wikiFor) handler.postDelayed(wikiRun, 500)
            }
        })
        input.setOnEditorActionListener { _, id, _ ->
            if (id == EditorInfo.IME_ACTION_SEARCH) {
                remember()
                (requireContext().getSystemService(Context.INPUT_METHOD_SERVICE) as InputMethodManager).hideSoftInputFromWindow(input.windowToken, 0)
                true
            } else false
        }
        clear.setOnClickListener { input.setText("") }
        // Voice search: only offered when the device has a speech recognizer; asks for offline recognition.
        val micIntent = Intent(RecognizerIntent.ACTION_RECOGNIZE_SPEECH)
            .putExtra(RecognizerIntent.EXTRA_LANGUAGE_MODEL, RecognizerIntent.LANGUAGE_MODEL_FREE_FORM)
            .putExtra(RecognizerIntent.EXTRA_PREFER_OFFLINE, true)
            .putExtra(RecognizerIntent.EXTRA_PROMPT, "Search Railway History")
        val mic = view.findViewById<View>(R.id.btnMic)
        val micOk = requireContext().packageManager.queryIntentActivities(micIntent, 0).isNotEmpty()
        mic.visibility = if (micOk) View.VISIBLE else View.GONE
        val launcher = registerForActivityResult(ActivityResultContracts.StartActivityForResult()) { r ->
            val said = r.data?.getStringArrayListExtra(RecognizerIntent.EXTRA_RESULTS)?.firstOrNull()
            if (!said.isNullOrBlank()) { input.setText(said); input.setSelection(said.length); remember() }
        }
        mic.setOnClickListener { runCatching { launcher.launch(micIntent) } }
        SearchIndex.ensure(requireContext()) { if (view.isAttachedToWindow) refresh() }
    }

    override fun onResume() { super.onResume(); refresh() }
    override fun onDestroyView() { handler.removeCallbacks(run); handler.removeCallbacks(wikiRun); super.onDestroyView() }

    private fun fetchWiki() {
        val q = query
        if (q.length < 3) return
        wikiFor = q; wiki = null
        refresh()
        Wiki.search(requireContext(), q) { r ->
            if (view == null || q != query) return@search
            wiki = r; refresh()
        }
    }

    private fun remember() { if (query.isNotEmpty()) act.store.addSearch(query) }

    private fun refresh() {
        if (view == null) return
        val rows = ArrayList<Row>()
        if (query.isEmpty()) history(rows) else results(rows)
        adapter.submit(rows)
    }

    private fun history(rows: MutableList<Row>) {
        val ctx = requireContext()
        val store = act.store
        val byId = Catalog.load(ctx).associateBy { it.id }
        val recent = store.recentSearches()
        if (recent.isNotEmpty()) {
            rows.add(Row.Header("Recent searches"))
            for (q in recent.take(6)) rows.add(Row.Custom(R.layout.item_query) { v ->
                v.findViewById<TextView>(R.id.queryText).text = q
                v.setOnClickListener { input.setText(q); input.setSelection(q.length) }
            })
        }
        val since = maxOf(store.historyClearedAt, System.currentTimeMillis() - 90L * 24 * 3600 * 1000)
        val visits = Visits.get(ctx).since(since)
        rows.add(Row.Custom(R.layout.item_hist_head) { v ->
            v.findViewById<TextView>(R.id.histTitle).text = "History"
            v.findViewById<View>(R.id.histClear).setOnClickListener {
                AlertDialog.Builder(requireContext()).setMessage("Clear your search history? Your reading statistics are kept.")
                    .setPositiveButton("Clear") { _, _ -> store.historyClearedAt = System.currentTimeMillis(); store.clearSearches(); refresh() }
                    .setNegativeButton("Cancel", null).show()
            }
        })
        if (visits.isEmpty()) { rows.add(Row.Empty("Articles you open will appear here.")); return }
        val zone = ZoneId.systemDefault()
        val seen = HashSet<Pair<java.time.LocalDate, String>>()
        var lastDay: java.time.LocalDate? = null
        for (v in visits) {
            val a = byId[v.article] ?: continue
            val d = Instant.ofEpochMilli(v.openedAt).atZone(zone).toLocalDate()
            if (!seen.add(d to a.id)) continue
            if (d != lastDay) { rows.add(Row.Header(dayLabel(d), small = true)); lastDay = d }
            rows.add(Row.Item(a, "feed"))
        }
    }

    private fun results(rows: MutableList<Row>) {
        val ctx = requireContext()
        val all = Catalog.load(ctx)
        val words = query.lowercase().split(Regex("\\s+")).filter { it.isNotEmpty() }
        fun score(a: Article): Int {
            if (!words.all { a.haystack.contains(it) }) return 0
            val t = a.title.lowercase(); val d = (a.shortDesc ?: "").lowercase()
            return 1 + (if (words.all { t.contains(it) }) 6 else 0) + (if (words.all { d.contains(it) }) 2 else 0)
        }
        val title = all.map { it to score(it) }.filter { it.second > 0 }.sortedWith(compareByDescending<Pair<Article, Int>> { it.second }.thenBy { it.first.title })
        val shown = HashSet<String>()
        if (title.isNotEmpty()) {
            rows.add(Row.Header("${title.size} matching article" + if (title.size == 1) "" else "s"))
            title.forEach { rows.add(Row.Item(it.first, "search")); shown.add(it.first.id) }
        }
        if (!SearchIndex.ready) {
            rows.add(Row.Empty("Indexing article text for full-text search…"))
        } else {
            val byId = all.associateBy { it.id }
            val hits = SearchIndex.search(query).filter { it.id !in shown && byId.containsKey(it.id) }
            if (hits.isNotEmpty()) {
                rows.add(Row.Header("Found in article text"))
                hits.forEach { rows.add(Row.Item(byId[it.id]!!, "search", extra = highlight(it.snippet))) }
            }
        }
        wikiSection(rows)
        if (rows.isEmpty()) rows.add(Row.Empty("No articles match \"$query\"."))
    }

    /** "Wikipedia" results below our own: live, cached for a day, each with the CC BY-SA line. */
    private fun wikiSection(rows: MutableList<Row>) {
        if (query.length < 3 || wikiFor != query) return
        val ctx = requireContext()
        rows.add(Row.Header("From Wikipedia"))
        when (val r = wiki) {
            null -> rows.add(Row.Empty("Searching Wikipedia…"))
            Wiki.Res.Offline -> rows.add(Row.Empty("Wikipedia search needs a connection."))
            Wiki.Res.NotFound -> rows.add(Row.Empty("No Wikipedia pages found."))
            is Wiki.Res.Ok -> {
                if (r.v.isEmpty()) rows.add(Row.Empty("No Wikipedia pages found."))
                for (h in r.v) rows.add(Row.Custom(R.layout.item_row) { v ->
                    v.findViewById<TextView>(R.id.title).text = h.title
                    v.findViewById<TextView>(R.id.desc).text = h.description ?: ""
                    val tile = v.findViewById<TextView>(R.id.tile)
                    val thumb = v.findViewById<android.widget.ImageView>(R.id.thumb)
                    tile.text = "W"; tile.background = android.graphics.drawable.GradientDrawable().apply { setColor(0xFF54595D.toInt()); cornerRadius = 8 * resources.displayMetrics.density }
                    thumb.background = android.graphics.drawable.GradientDrawable().apply { cornerRadius = 8 * resources.displayMetrics.density; setColor(android.graphics.Color.TRANSPARENT) }
                    thumb.clipToOutline = true
                    thumb.visibility = View.GONE
                    thumb.tag = h.thumb
                    h.thumb?.let { u -> Wiki.image(ctx, u) { b -> if (b != null && thumb.tag == u) { thumb.setImageBitmap(b); thumb.visibility = View.VISIBLE; tile.text = "" } } }
                    v.findViewById<View>(R.id.rowRoot).setOnClickListener { remember(); WikiSheet.show(act, h.title) }
                    v.findViewById<View>(R.id.rowRoot).setOnLongClickListener { WikiActivity.open(act, h.title); true }
                })
                rows.add(Row.Custom(R.layout.item_header) { v ->
                    (v as TextView).apply {
                        textSize = 12f; setTextColor(ctx.getColor(R.color.muted))
                        text = "Wikipedia text is available under CC BY-SA 4.0. Tap a result for the preview and the link to the original page."
                    }
                })
            }
        }
    }

    /** Turns the \u0001 and \u0002 markers the index puts round matches into bold text. */
    private fun highlight(s: String): CharSequence {
        val b = SpannableStringBuilder()
        var start = -1
        for (ch in s) when (ch) {
            '\u0001' -> start = b.length
            '\u0002' -> { if (start >= 0) b.setSpan(StyleSpan(Typeface.BOLD), start, b.length, Spanned.SPAN_EXCLUSIVE_EXCLUSIVE); start = -1 }
            else -> b.append(ch)
        }
        return b
    }
}
