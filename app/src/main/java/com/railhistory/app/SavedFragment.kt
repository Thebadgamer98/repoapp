package com.railhistory.app

import android.graphics.Typeface
import android.os.Bundle
import android.view.View
import android.widget.TextView
import androidx.appcompat.app.AlertDialog
import androidx.fragment.app.Fragment
import androidx.recyclerview.widget.LinearLayoutManager
import androidx.recyclerview.widget.RecyclerView

/** Saved: All articles (with reading-list tags) and Reading lists. */
class SavedFragment : Fragment(R.layout.fragment_saved) {
    private val act get() = requireActivity() as MainActivity
    private lateinit var adapter: RowAdapter
    private lateinit var tabAll: TextView
    private lateinit var tabLists: TextView
    private var tab = 0
    private var azSort = false
    private var openList: String? = null

    override fun onViewCreated(view: View, savedInstanceState: Bundle?) {
        adapter = RowAdapter(
            onClick = { a, _ -> act.openArticle(a, "saved") },
            onLongClick = { a, _ -> act.showSheet(a, "saved", null) { refresh() } },
        )
        view.findViewById<RecyclerView>(R.id.list).apply { layoutManager = LinearLayoutManager(context); adapter = this@SavedFragment.adapter }
        tabAll = view.findViewById(R.id.tabAll)
        tabLists = view.findViewById(R.id.tabLists)
        tabAll.setOnClickListener { tab = 0; refresh() }
        tabLists.setOnClickListener { tab = 1; openList = null; refresh() }
        view.findViewById<View>(R.id.btnSort).setOnClickListener {
            azSort = !azSort
            android.widget.Toast.makeText(requireContext(), if (azSort) "Sorted A to Z" else "Sorted by recently saved", android.widget.Toast.LENGTH_SHORT).show()
            refresh()
        }
    }

    override fun onResume() { super.onResume(); refresh() }

    private fun refresh() {
        if (view == null) return
        val ctx = requireContext()
        for ((tv, on) in listOf(tabAll to (tab == 0), tabLists to (tab == 1))) {
            tv.setTextColor(ctx.getColor(if (on) R.color.accent else R.color.muted))
            tv.setTypeface(null, if (on) Typeface.BOLD else Typeface.NORMAL)
            tv.setBackgroundResource(if (on) R.drawable.bg_tab_on else 0)
        }
        val all = Catalog.load(ctx)
        val byId = all.associateBy { it.id }
        val lists = Lists(ctx)
        val rows = ArrayList<Row>()
        if (tab == 0) {
            var saved = act.store.bookmarks().mapNotNull { byId[it] }
            saved = if (azSort) saved.sortedBy { it.title.lowercase() }
            else saved.sortedWith(compareByDescending<Article> { act.store.savedAt(it.id) }.thenBy { it.title.lowercase() })
            if (saved.isEmpty()) rows.add(Row.Empty("No saved articles yet. Tap the bookmark on an article, or long-press one in a list."))
            else {
                val tags = lists.all()
                saved.forEach { a ->
                    rows.add(Row.Item(a, "saved", tags = tags.filter { it.value.contains(a.id) }.keys.joinToString(" · ").ifEmpty { null }))
                }
            }
        } else {
            val name = openList
            val all2 = lists.all()
            if (name != null && all2.containsKey(name)) {
                rows.add(action("‹ All reading lists") { openList = null; refresh() })
                rows.add(Row.Header(name))
                val items = all2[name]!!.mapNotNull { byId[it] }
                if (items.isEmpty()) rows.add(Row.Empty("This list is empty. Long-press an article and tap ＋ List."))
                items.forEach { a -> rows.add(Row.Item(a, "saved", tags = lists.listsOf(a.id).joinToString(" · "))) }
            } else {
                openList = null
                rows.add(action("＋ New reading list") { newListDialog(requireContext(), null) { refresh() } })
                if (all2.isEmpty()) rows.add(Row.Empty("Reading lists group articles you want to keep together, like a topic or a trip."))
                for ((n, ids) in all2) {
                    val arts = ids.mapNotNull { byId[it] }
                    rows.add(Row.Custom(R.layout.item_list) { v ->
                        v.findViewById<TextView>(R.id.listName).text = n
                        v.findViewById<TextView>(R.id.listCount).text = "${arts.size} article" + if (arts.size == 1) "" else "s"
                        bindMosaic(v.findViewById(R.id.listMosaic), arts)
                        v.setOnClickListener { openList = n; refresh() }
                        v.setOnLongClickListener { listOptions(n); true }
                    })
                }
            }
        }
        adapter.submit(rows)
    }

    private fun listOptions(name: String) {
        AlertDialog.Builder(requireContext()).setTitle(name)
            .setItems(arrayOf("Rename", "Delete")) { _, w ->
                if (w == 1) AlertDialog.Builder(requireContext()).setMessage("Delete the list \"$name\"? The articles stay saved.")
                    .setPositiveButton("Delete") { _, _ -> Lists(requireContext()).delete(name); refresh() }
                    .setNegativeButton("Cancel", null).show()
                else {
                    val input = android.widget.EditText(requireContext()).apply { setText(name); setSingleLine() }
                    AlertDialog.Builder(requireContext()).setTitle("Rename list").setView(input)
                        .setPositiveButton("Rename") { _, _ -> Lists(requireContext()).rename(name, input.text.toString()); refresh() }
                        .setNegativeButton("Cancel", null).show()
                }
            }.show()
    }
}
