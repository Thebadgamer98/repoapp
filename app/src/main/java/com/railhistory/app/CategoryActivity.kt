package com.railhistory.app

import android.content.Context
import android.content.Intent
import android.os.Bundle
import android.widget.TextView
import androidx.appcompat.app.AppCompatActivity
import androidx.recyclerview.widget.LinearLayoutManager
import androidx.recyclerview.widget.RecyclerView

/** Browse by category: the list of categories with counts, or the articles in one category. */
class CategoryActivity : AppCompatActivity() {
    private var cat: String? = null
    private lateinit var adapter: RowAdapter

    override fun onCreate(savedInstanceState: Bundle?) {
        super.onCreate(savedInstanceState)
        setContentView(R.layout.activity_category)
        cat = intent.getStringExtra("cat")
        findViewById<android.view.View>(R.id.btnBack).setOnClickListener { finish() }
        findViewById<TextView>(R.id.catTitle).text = cat ?: "Categories"
        adapter = RowAdapter(
            onClick = { a, via -> ReaderActivity.open(this, a.id, via) },
            onLongClick = { a, via -> ArticleSheet.show(this, a, via, null) { refresh() } },
        )
        findViewById<RecyclerView>(R.id.list).apply { layoutManager = LinearLayoutManager(context); adapter = this@CategoryActivity.adapter }
    }

    override fun onResume() { super.onResume(); refresh() }

    private fun refresh() {
        val all = Catalog.load(this)
        val rows = ArrayList<Row>()
        val c = cat
        if (c != null) {
            val hits = all.filter { it.categories.contains(c) }.sortedBy { it.title.lowercase() }
            rows.add(Row.Header("${hits.size} article" + if (hits.size == 1) "" else "s", small = true))
            hits.forEach { rows.add(Row.Item(it)) }
        } else {
            val groups = all.flatMap { a -> a.categories.map { it to a } }.groupBy({ it.first }, { it.second })
            if (groups.isEmpty()) rows.add(Row.Empty("No categories yet."))
            for ((name, list) in groups.entries.sortedBy { it.key.lowercase() }) {
                rows.add(Row.Custom(R.layout.item_list) { v ->
                    v.findViewById<TextView>(R.id.listName).text = name
                    v.findViewById<TextView>(R.id.listCount).text = "${list.size} article" + if (list.size == 1) "" else "s"
                    bindMosaic(v.findViewById(R.id.listMosaic), list)
                    v.setOnClickListener { open(this, name) }
                })
            }
            val none = all.count { it.categories.isEmpty() }
            if (none > 0) rows.add(Row.Empty("$none older article" + (if (none == 1) " has" else "s have") + " no categories yet."))
        }
        adapter.submit(rows)
    }

    companion object {
        fun open(ctx: Context, cat: String?) {
            val i = Intent(ctx, CategoryActivity::class.java)
            if (cat != null) i.putExtra("cat", cat)
            ctx.startActivity(i)
        }
    }
}
