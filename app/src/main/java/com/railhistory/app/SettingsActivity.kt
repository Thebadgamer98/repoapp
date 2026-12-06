package com.railhistory.app

import android.app.Activity
import android.content.Context
import android.content.Intent
import android.view.Gravity
import android.view.View
import android.widget.LinearLayout
import android.widget.ScrollView
import android.widget.TextView
import android.widget.Toast
import android.os.Bundle
import androidx.appcompat.app.AppCompatActivity
import androidx.appcompat.app.AppCompatDelegate
import org.json.JSONArray
import org.json.JSONObject

/** Settings: appearance, text size, and export / import of saved articles and reading lists. */
class SettingsActivity : AppCompatActivity() {
    private lateinit var store: Store
    private lateinit var body: LinearLayout
    private val dp get() = resources.displayMetrics.density

    companion object {
        private const val EXPORT = 11
        private const val IMPORT = 12
        fun open(ctx: Context) = ctx.startActivity(Intent(ctx, SettingsActivity::class.java))
        fun applyTheme(mode: Int) = AppCompatDelegate.setDefaultNightMode(
            when (mode) { 1 -> AppCompatDelegate.MODE_NIGHT_NO; 2 -> AppCompatDelegate.MODE_NIGHT_YES; else -> AppCompatDelegate.MODE_NIGHT_FOLLOW_SYSTEM })
        private val ZOOMS = intArrayOf(100, 115, 130, 150)
    }

    override fun onCreate(savedInstanceState: Bundle?) {
        store = Store(this)
        applyTheme(store.themeMode)
        super.onCreate(savedInstanceState)
        val root = LinearLayout(this).apply { orientation = LinearLayout.VERTICAL; setBackgroundColor(getColor(R.color.bg)) }
        val bar = TextView(this).apply {
            text = "‹  Settings"; textSize = 20f; typeface = android.graphics.Typeface.SERIF
            setTextColor(getColor(R.color.ink)); setPadding((16 * dp).toInt(), (18 * dp).toInt(), (16 * dp).toInt(), (12 * dp).toInt())
            setOnClickListener { finish() }
        }
        root.addView(bar)
        body = LinearLayout(this).apply { orientation = LinearLayout.VERTICAL; setPadding((16 * dp).toInt(), 0, (16 * dp).toInt(), (24 * dp).toInt()) }
        root.addView(ScrollView(this).apply { addView(body) }, LinearLayout.LayoutParams(-1, 0, 1f))
        setContentView(root)
        build()
    }

    private fun header(t: String) = body.addView(TextView(this).apply {
        text = t.uppercase(); textSize = 12f; letterSpacing = 0.08f; setTextColor(getColor(R.color.accent))
        typeface = android.graphics.Typeface.DEFAULT_BOLD; setPadding(0, (22 * dp).toInt(), 0, (8 * dp).toInt())
    })

    private fun chips(labels: List<String>, selected: Int, onPick: (Int) -> Unit) {
        val row = LinearLayout(this).apply { orientation = LinearLayout.HORIZONTAL }
        labels.forEachIndexed { i, l ->
            row.addView(TextView(this).apply {
                text = l; textSize = 14f; gravity = Gravity.CENTER
                setBackgroundResource(if (i == selected) R.drawable.bg_chip_on else R.drawable.bg_chip)
                setTextColor(if (i == selected) 0xFFFFFFFF.toInt() else getColor(R.color.ink))
                setPadding((16 * dp).toInt(), (9 * dp).toInt(), (16 * dp).toInt(), (9 * dp).toInt())
                setOnClickListener { onPick(i) }
            }, LinearLayout.LayoutParams(-2, -2).apply { marginEnd = (8 * dp).toInt() })
        }
        body.addView(row)
    }

    private fun action(title: String, sub: String, onClick: () -> Unit) {
        body.addView(LinearLayout(this).apply {
            orientation = LinearLayout.VERTICAL; setPadding(0, (10 * dp).toInt(), 0, (10 * dp).toInt())
            setBackgroundResource(android.R.drawable.list_selector_background)
            addView(TextView(context).apply { text = title; textSize = 16f; setTextColor(getColor(R.color.ink)) })
            addView(TextView(context).apply { text = sub; textSize = 13f; setTextColor(getColor(R.color.muted)) })
            setOnClickListener { onClick() }
        })
    }

    private fun build() {
        body.removeAllViews()
        header("Appearance")
        chips(listOf("System", "Light", "Dark"), store.themeMode) { store.themeMode = it; applyTheme(it) }
        header("Article text size")
        chips(ZOOMS.map { "$it%" }, ZOOMS.indexOf(store.textZoom).coerceAtLeast(0)) { store.textZoom = ZOOMS[it]; build() }
        header("Your data")
        action("Export saved articles and lists", "Save a small file you can keep or move to another device") {
            startActivityForResult(Intent(Intent.ACTION_CREATE_DOCUMENT).addCategory(Intent.CATEGORY_OPENABLE)
                .setType("application/json").putExtra(Intent.EXTRA_TITLE, "railway-history-saved.json"), EXPORT)
        }
        action("Import saved articles and lists", "Merge a file exported earlier into this device") {
            startActivityForResult(Intent(Intent.ACTION_OPEN_DOCUMENT).addCategory(Intent.CATEGORY_OPENABLE).setType("*/*"), IMPORT)
        }
        header("About")
        body.addView(TextView(this).apply {
            text = "Build ${Updater.installed}. Every article is stored on your device and works offline. Your reading history, saved articles and lists never leave it."
            textSize = 14f; setTextColor(getColor(R.color.ink2))
        })
    }

    @Deprecated("Deprecated in Java")
    override fun onActivityResult(requestCode: Int, resultCode: Int, data: Intent?) {
        super.onActivityResult(requestCode, resultCode, data)
        val uri = data?.data ?: return
        if (resultCode != Activity.RESULT_OK) return
        runCatching {
            if (requestCode == EXPORT) {
                val o = JSONObject().put("app", "railway-history").put("version", 1)
                    .put("saved", JSONArray(store.bookmarks().toList()))
                val ls = JSONObject()
                for ((k, v) in Lists(this).all()) ls.put(k, JSONArray(v))
                o.put("lists", ls)
                contentResolver.openOutputStream(uri)!!.use { it.write(o.toString(1).toByteArray()) }
                toast("Exported ${store.bookmarks().size} saved articles and ${Lists(this).all().size} lists")
            } else if (requestCode == IMPORT) {
                val o = JSONObject(contentResolver.openInputStream(uri)!!.bufferedReader().use { it.readText() })
                require(o.optString("app") == "railway-history") { "not an export" }
                val known = Catalog.load(this).map { it.id }.toSet()
                val saved = o.optJSONArray("saved")?.let { a -> (0 until a.length()).map { a.getString(it) } }.orEmpty().filter { it in known }
                store.setBookmarks(store.bookmarks() + saved)
                val lists = Lists(this)
                val ls = o.optJSONObject("lists")
                var n = 0
                if (ls != null) for (k in ls.keys()) {
                    lists.create(k)
                    val a = ls.getJSONArray(k)
                    for (i in 0 until a.length()) if (a.getString(i) in known) lists.add(k, a.getString(i))
                    n++
                }
                toast("Imported ${saved.size} saved articles and $n lists")
            }
        }.onFailure { toast("That file could not be used") }
    }

    private fun toast(t: String) = Toast.makeText(this, t, Toast.LENGTH_LONG).show()
}
