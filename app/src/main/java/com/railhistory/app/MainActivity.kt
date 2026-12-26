package com.railhistory.app

import android.content.Intent
import android.os.Build
import android.os.Bundle
import android.util.Log
import android.view.View
import android.widget.TextView
import android.widget.Toast
import androidx.activity.OnBackPressedCallback
import androidx.appcompat.app.AppCompatActivity
import androidx.fragment.app.Fragment
import com.google.android.material.bottomnavigation.BottomNavigationView

/**
 * Hosts the five tabs (Home, Places, Saved, Search, Activity) and the update banner.
 * Each tab is a fragment; the article sheet and reader are opened through the helpers here.
 */
class MainActivity : AppCompatActivity() {
    lateinit var store: Store
        private set
    private lateinit var nav: BottomNavigationView
    private lateinit var banner: TextView
    private var newerBuild = 0
    private var installing = false
    private var resumeInstall = false
    private var awaitingInstaller = false
    private var leftForInstaller = false

    override fun onCreate(savedInstanceState: Bundle?) {
        SettingsActivity.applyTheme(Store(this).themeMode)
        super.onCreate(savedInstanceState)
        setContentView(R.layout.activity_main)
        store = Store(this)
        nav = findViewById(R.id.nav)
        nav.setOnItemSelectedListener { show(it.itemId); true }
        if (savedInstanceState == null) nav.selectedItemId = R.id.tab_home

        banner = findViewById(R.id.updateBanner)
        banner.setOnClickListener { startUpdate() }

        onBackPressedDispatcher.addCallback(this, object : OnBackPressedCallback(true) {
            override fun handleOnBackPressed() {
                if (nav.selectedItemId != R.id.tab_home) nav.selectedItemId = R.id.tab_home
                else { isEnabled = false; onBackPressedDispatcher.onBackPressed() }
            }
        })
        screenshotHooks(intent)
    }

    private fun show(tab: Int) {
        val f: Fragment = when (tab) {
            R.id.tab_places -> PlacesTab.create()
            R.id.tab_saved -> SavedFragment()
            R.id.tab_search -> SearchFragment()
            R.id.tab_activity -> ActivityFragment()
            else -> HomeFragment()
        }
        supportFragmentManager.beginTransaction().replace(R.id.container, f).commit()
    }

    fun selectTab(id: Int) { nav.selectedItemId = id }

    fun openArticle(a: Article, via: String, detail: String? = null) = ReaderActivity.open(this, a.id, via, detail)

    fun showSheet(a: Article, via: String, detail: String?, onChange: () -> Unit) {
        ArticleSheet.show(this, a, via, detail, null, onChange)
    }

    fun checkForUpdates() {
        Toast.makeText(this, "Checking for updates…", Toast.LENGTH_SHORT).show()
        Updater.check(this, force = true, onLatest = {
            Toast.makeText(this, "You have build ${Updater.installed}. No newer build found.", Toast.LENGTH_SHORT).show()
        }) { showUpdate(it) }
    }

    override fun onResume() {
        super.onResume()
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

    override fun onNewIntent(intent: Intent) {
        super.onNewIntent(intent)
        setIntent(intent)
        screenshotHooks(intent)
    }

    /**
     * Hooks for the emulator screenshot job (ci/screens.sh), e.g.
     * adb shell am start -n <pkg>/com.railhistory.app.MainActivity --es rh.tab saved
     * They only open screens a reader can reach by tapping; rh.seed adds sample reading
     * history to an empty log so the Activity tab has something to show in the pictures.
     */
    private fun screenshotHooks(i: Intent) {
        if (i.getBooleanExtra("rh.seed", false)) {
            val ids = Catalog.load(this).filter { it.leadCaption != null }.map { it.id }
            if (store.bookmarks().isEmpty() && ids.size >= 3) {
                ids.take(3).forEach { store.toggleBookmark(it) }
                Lists(this).apply { create("Plymouth trip"); add("Plymouth trip", ids[0]); add("Plymouth trip", ids[1]) }
            }
            Visits.get(this).seedSample(ids)
        }
        i.getStringExtra("rh.tab")?.let { t ->
            nav.selectedItemId = when (t) {
                "places" -> R.id.tab_places; "saved" -> R.id.tab_saved; "search" -> R.id.tab_search
                "activity" -> R.id.tab_activity; else -> R.id.tab_home
            }
        }
        // CI hook: "id1,id2,..." starts the background player on the first article and queues the rest.
        i.getStringExtra("rh.bgListen")?.let { csv ->
            val ids = csv.split(",").filter { it.isNotBlank() }
            ListenQueue.clear(this); ids.drop(1).forEach { ListenQueue.add(this, it) }
            ids.firstOrNull()?.let { BackgroundListen.start(this, it) }
        }
        // CI hook: makes a 20-second tone episode with the real encoder, then plays it through the background player.
        if (i.getBooleanExtra("rh.podcastTest", false)) Thread {
            runCatching {
                val pcm = java.io.File(cacheDir, "tone.pcm")
                java.io.FileOutputStream(pcm).use { o ->
                    val b = java.nio.ByteBuffer.allocate(2).order(java.nio.ByteOrder.LITTLE_ENDIAN)
                    for (n in 0 until Podcast.RATE * 20) { b.clear(); b.putShort((Math.sin(n * 2 * Math.PI * 330 / Podcast.RATE) * 6000).toInt().toShort()); o.write(b.array()) }
                }
                val out = Podcast.audio(this, "podcast-test"); PodcastRender.encodeAac(pcm, out)
                java.io.File(Podcast.dir(this), "podcast-test.json").writeText(org.json.JSONObject().put("title", "Test tone").put("secs", 20).put("created", "2026-01-01").put("voices", "none").toString())
                runOnUiThread { ListenQueue.clear(this); ListenQueue.add(this, "tacoma-rail"); BackgroundListen.startEpisode(this, "podcast-test") }
            }.onFailure { android.util.Log.e("RHListen", "podcast test failed", it) }
        }.start()
        i.getStringExtra("rh.open")?.let { id ->
            val b = Bundle()
            b.putBoolean("rh.contents", i.getBooleanExtra("rh.contents", false))
            b.putBoolean("rh.tapLink", i.getBooleanExtra("rh.tapLink", false))
            b.putBoolean("rh.listen", i.getBooleanExtra("rh.listen", false))
            i.getStringExtra("rh.find")?.let { b.putString("rh.find", it) }
            b.putBoolean("rh.tapWiki", i.getBooleanExtra("rh.tapWiki", false))
            b.putInt("rh.tocJump", i.getIntExtra("rh.tocJump", -1))
            b.putInt("rh.photo", i.getIntExtra("rh.photo", -1))
            b.putInt("rh.map", i.getIntExtra("rh.map", -1))
            b.putInt("rh.mapZoom", i.getIntExtra("rh.mapZoom", 0))
            ReaderActivity.open(this, id, i.getStringExtra("rh.via") ?: "feed", null, null, b)
        }
        i.getStringExtra("rh.sheet")?.let { id -> Catalog.byId(this, id)?.let { ArticleSheet.show(this, it, "feed", null) } }
        i.getStringExtra("rh.wikiSheet")?.let { WikiSheet.show(this, it) }
        i.getStringExtra("rh.wikiOpen")?.let { startActivity(Intent(this, WikiActivity::class.java).putExtra("title", it).putExtra("rh.wikiContents", i.getBooleanExtra("rh.wikiContents", false))) }
        if (i.getBooleanExtra("rh.logVisits", false)) {
            val v = Visits.get(this)
            val week = System.currentTimeMillis() - 7L * 24 * 3600 * 1000
            Log.i("RHVisits", "seconds this week: ${v.secondsSince(week)}")
            v.recent(20).forEach { Log.i("RHVisits", "${it.openedAt} ${it.article} ${it.seconds}s via=${it.via} detail=${it.detail ?: ""}") }
        }
        if (i.getBooleanExtra("rh.kokoroSmoke", false)) KokoroSmoke.run(this)
        if (i.getBooleanExtra("rh.piperSmoke", false)) PiperSmoke.run(this)
        for (k in listOf("rh.open", "rh.bgListen", "rh.podcastTest", "rh.sheet", "rh.logVisits", "rh.tab", "rh.seed", "rh.kokoroSmoke", "rh.piperSmoke", "rh.wikiSheet", "rh.wikiOpen", "rh.wikiContents")) i.removeExtra(k)
    }
}
