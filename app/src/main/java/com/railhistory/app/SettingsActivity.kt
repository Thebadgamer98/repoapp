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
            when (mode) { 1, 3 -> AppCompatDelegate.MODE_NIGHT_NO; 2, 4 -> AppCompatDelegate.MODE_NIGHT_YES; else -> AppCompatDelegate.MODE_NIGHT_FOLLOW_SYSTEM })
        private val ZOOMS = Reading.SIZES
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
        val scroll = android.widget.HorizontalScrollView(this).apply { isHorizontalScrollBarEnabled = false; addView(row) }
        labels.forEachIndexed { i, l ->
            row.addView(TextView(this).apply {
                text = l; textSize = 14f; gravity = Gravity.CENTER
                setBackgroundResource(if (i == selected) R.drawable.bg_chip_on else R.drawable.bg_chip)
                setTextColor(if (i == selected) 0xFFFFFFFF.toInt() else getColor(R.color.ink))
                setPadding((16 * dp).toInt(), (9 * dp).toInt(), (16 * dp).toInt(), (9 * dp).toInt())
                setOnClickListener { onPick(i) }
            }, LinearLayout.LayoutParams(-2, -2).apply { marginEnd = (8 * dp).toInt() })
        }
        body.addView(scroll)
    }

    private fun note(t: String) = body.addView(TextView(this).apply {
        text = t; textSize = 12.5f; setTextColor(getColor(R.color.muted)); setPadding(0, (6 * dp).toInt(), 0, 0)
    })

    private fun preview() {
        val mode = store.themeMode
        val bg = when (mode) { 3 -> 0xFFF4ECD8.toInt(); 4 -> 0xFF000000.toInt(); else -> getColor(R.color.panel) }
        val ink = when (mode) { 3 -> 0xFF3B2F1E.toInt(); 4 -> 0xFFECEBE6.toInt(); else -> getColor(R.color.ink) }
        val face = when (store.font) { 1 -> "sans-serif"; 2, 3 -> "serif"; 4 -> "sans-serif-condensed"; 5 -> "monospace"; 6 -> "casual"; else -> "serif" }
        body.addView(TextView(this).apply {
            text = "The railway reached the bay in 1864, and within a decade the line carried more freight than the wagon roads it replaced."
            setBackgroundColor(bg); setTextColor(ink); typeface = android.graphics.Typeface.create(face, android.graphics.Typeface.NORMAL)
            textSize = 16f * store.textZoom / 100f
            setLineSpacing(0f, Reading.SPACING[store.lineSpacing].second.toFloat() / 1.2f)
            setPadding((14 * dp).toInt(), (12 * dp).toInt(), (14 * dp).toInt(), (12 * dp).toInt())
            if (store.justify && android.os.Build.VERSION.SDK_INT >= 26) justificationMode = android.text.Layout.JUSTIFICATION_MODE_INTER_WORD
        })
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
        header("Theme")
        chips(Reading.THEMES, store.themeMode) { store.themeMode = it; applyTheme(it); build() }
        note("Sepia is a warm paper look and Black is pure black for OLED screens. Both apply to articles; the rest of the app follows light or dark.")
        header("Font")
        chips(Reading.FONTS.map { it.first }, store.font) { store.font = it; build() }
        note("Only fonts that come with Android can be used, so these are the system families.")
        header("Text size")
        chips(ZOOMS.map { "$it%" }, ZOOMS.indexOf(store.textZoom).coerceAtLeast(1)) { store.textZoom = ZOOMS[it]; build() }
        header("Line spacing")
        chips(Reading.SPACING.map { it.first }, store.lineSpacing) { store.lineSpacing = it; build() }
        header("Page width")
        chips(Reading.WIDTH.map { it.first }, store.pageWidth) { store.pageWidth = it; build() }
        header("Alignment")
        chips(listOf("Left", "Justified"), if (store.justify) 1 else 0) { store.justify = it == 1; build() }
        header("Preview")
        preview()
        header("Your data")
        action("Export saved articles and lists", "Save a small file you can keep or move to another device") {
            startActivityForResult(Intent(Intent.ACTION_CREATE_DOCUMENT).addCategory(Intent.CATEGORY_OPENABLE)
                .setType("application/json").putExtra(Intent.EXTRA_TITLE, "railway-history-saved.json"), EXPORT)
        }
        action("Import saved articles and lists", "Merge a file exported earlier into this device") {
            startActivityForResult(Intent(Intent.ACTION_OPEN_DOCUMENT).addCategory(Intent.CATEGORY_OPENABLE).setType("*/*"), IMPORT)
        }
        header("Map data")
        mapSection()
        header("About")
        body.addView(TextView(this).apply {
            text = "Build ${Updater.installed}. Every article is stored on your device and works offline. Your reading history, saved articles and lists never leave it."
            textSize = 14f; setTextColor(getColor(R.color.ink2))
        })
    }

    private val ui = android.os.Handler(android.os.Looper.getMainLooper())
    private var polling = false
    private val poll = object : Runnable { override fun run() { if (polling) { build(); ui.postDelayed(this, 1500) } } }

    override fun onResume() {
        super.onResume()
        MapDownload.resumeIfNeeded(this)
        // CI hook: --ei rh.mapdlKBps N slows the download to N kB/s so a test can interrupt it.
        if (intent.hasExtra("rh.mapdlKBps")) getSharedPreferences("rh", MODE_PRIVATE).edit().putInt("mapdl_test_kbps", intent.getIntExtra("rh.mapdlKBps", 0)).apply()
        // CI hook: --ez rh.mapdl true starts the download without the dialog.
        if (intent.getBooleanExtra("rh.mapdl", false) && !MapDownload.wanted(this)) { intent.removeExtra("rh.mapdl"); MapDownload.start(this) }
        if (android.os.Build.VERSION.SDK_INT >= 33 && checkSelfPermission(android.Manifest.permission.POST_NOTIFICATIONS) != android.content.pm.PackageManager.PERMISSION_GRANTED)
            requestPermissions(arrayOf(android.Manifest.permission.POST_NOTIFICATIONS), 5)
        polling = true; ui.postDelayed(poll, 1500)
    }
    override fun onPause() { super.onPause(); polling = false; ui.removeCallbacks(poll) }

    private fun mapSection() {
        MapDownload.restoreProgress(this); MapDownload.refresh(this)
        val used = MapTiles.usedBytes(this) / 1048576
        val wanted = MapDownload.wanted(this)
        val paused = MapDownload.paused(this)
        if (wanted && !paused) {
            val total = MapDownload.totalBytes
            val pct = if (total > 0) (MapDownload.doneBytes * 100 / total).toInt() else 0
            action("Downloading all map data… $pct%", (MapDownload.waiting(this) ?: "${MapDownload.mb(MapDownload.doneBytes)} of ${MapDownload.mb(total)} MB. Keeps going when the app is closed. Tap to pause.")) { MapDownload.pause(this); build() }
            action("Cancel download", "Keeps tiles already downloaded") { MapDownload.cancel(this); build() }
        } else {
            val sub = if (wanted) "Paused. Tap to resume." else "All world tiles, about ${MapDownload.APPROX_MB} MB. Skips tiles you already have. Keeps going when the app is closed."
            action(if (wanted) "Resume map download" else "Download all map data", sub) {
                if (wanted) { MapDownload.start(this); MapDownloadUi.askBattery(this); build() } else MapDownloadUi.confirmStart(this) { build() }
            }
            if (wanted) action("Cancel download", "Keeps tiles already downloaded") { MapDownload.cancel(this); build() }
        }
        action("Wi-Fi only: " + if (MapDownload.wifiOnly(this)) "on" else "off", "When on, the download waits for Wi-Fi instead of using mobile data") { MapDownload.setWifiOnly(this, !MapDownload.wifiOnly(this)); build() }
        note("Downloaded so far: $used MB. Stored in: " + MapTiles.where() + ".")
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
