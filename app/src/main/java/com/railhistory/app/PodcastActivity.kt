package com.railhistory.app

import android.app.AlertDialog
import android.content.ClipData
import android.content.ClipboardManager
import android.content.Context
import android.content.Intent
import android.net.Uri
import android.os.Build
import android.os.Bundle
import android.os.Handler
import android.os.Looper
import android.text.InputType
import android.view.Gravity
import android.view.View
import android.widget.AdapterView
import android.widget.ArrayAdapter
import android.widget.EditText
import android.widget.HorizontalScrollView
import android.widget.LinearLayout
import android.widget.ProgressBar
import android.widget.ScrollView
import android.widget.Spinner
import android.widget.TextView
import android.widget.Toast
import androidx.appcompat.app.AppCompatActivity
import java.util.UUID

/**
 * Makes and plays podcast episodes. One tap asks a Claude routine for a two-host script; [PodcastWorker] waits for it,
 * voices it with Google Chirp 3 HD and saves the episode. Opened for an article, or without one for any subject.
 */
class PodcastActivity : AppCompatActivity() {
    private lateinit var body: LinearLayout
    private val dp get() = resources.displayMetrics.density
    private var id: String? = null
    private var status: TextView? = null
    private var bar: ProgressBar? = null
    private var shown = ""
    private var sending = false
    private var showSetup = false
    private var subjectText = ""; private var focusText = ""
    private val main = Handler(Looper.getMainLooper())
    private var lastKick = 0L
    private val prefs get() = PodcastJobs.prefs(this)

    companion object {
        private const val ROUTINES = "https://claude.ai/code/routines"
        private const val GOOGLE_KEYS = "https://console.cloud.google.com/apis/credentials"
        private val MINUTES = listOf(5, 10, 15, 20)
        private val STYLES = listOf("briefing", "deep dive", "quick")
        fun intent(ctx: Context, id: String?): Intent = Intent(ctx, PodcastActivity::class.java).apply { if (id != null) putExtra("id", id) }
        fun open(ctx: Context, id: String?) = ctx.startActivity(intent(ctx, id))
    }

    override fun onCreate(savedInstanceState: Bundle?) {
        super.onCreate(savedInstanceState)
        id = (savedInstanceState?.getString("id") ?: intent.getStringExtra("id"))?.takeIf { it.matches(Regex("[\\w-]+")) } // used in file names
        subjectText = savedInstanceState?.getString("subject") ?: ""; focusText = savedInstanceState?.getString("focus") ?: ""
        val root = LinearLayout(this).apply { orientation = LinearLayout.VERTICAL; setBackgroundColor(getColor(R.color.bg)) }
        root.addView(TextView(this).apply {
            text = "‹  Podcasts"; textSize = 20f; typeface = android.graphics.Typeface.SERIF
            setTextColor(getColor(R.color.ink)); setPadding(px(16), px(18), px(16), px(12)); setOnClickListener { finish() }
        })
        body = LinearLayout(this).apply { orientation = LinearLayout.VERTICAL; setPadding(px(16), 0, px(16), px(32)) }
        root.addView(ScrollView(this).apply { addView(body) }, LinearLayout.LayoutParams(-1, 0, 1f))
        setContentView(root)
        rebuild()
    }

    override fun onNewIntent(intent: Intent) {
        super.onNewIntent(intent); setIntent(intent)
        id = intent.getStringExtra("id")?.takeIf { it.matches(Regex("[\\w-]+")) }; rebuild()
    }
    override fun onSaveInstanceState(out: Bundle) { super.onSaveInstanceState(out); out.putString("id", id); out.putString("subject", subjectText); out.putString("focus", focusText) }
    override fun onResume() { super.onResume(); lastKick = 0; main.post(ticker) }
    override fun onPause() { super.onPause(); main.removeCallbacks(ticker) }

    /** While the screen is open: refresh progress every second and look for a waiting script every 30 seconds. */
    private val ticker = object : Runnable {
        override fun run() {
            if (key() != shown) rebuild() else updateStatus()
            val now = System.currentTimeMillis()
            if (now - lastKick > 30_000) {
                lastKick = now
                PodcastJobs.open(this@PodcastActivity).filter { PodcastJobs.state(this@PodcastActivity, it) == PodcastJobs.WRITING }.forEach { PodcastJobs.enqueue(this@PodcastActivity, it) }
            }
            main.postDelayed(this, 1000)
        }
    }
    private fun key() = PodcastJobs.open(this).joinToString { it + PodcastJobs.state(this, it) } + "|" + Podcast.episodes(this).size + "|" + (id?.let { Podcast.scriptFile(this, it).lastModified() } ?: 0)

    private fun updateStatus() {
        val i = id ?: return; val l = PodcastJobs.live[i]
        when (PodcastJobs.state(this, i)) {
            PodcastJobs.WRITING -> {
                val mins = (System.currentTimeMillis() - prefs.getLong("sent_$i", System.currentTimeMillis())) / 60_000
                status?.text = "Step 1 of 2: Claude is researching and writing the script ($mins min so far). You can leave this screen; a notification tells you when the episode is ready."
                bar?.isIndeterminate = true
            }
            PodcastJobs.VOICING -> { status?.text = "Step 2 of 2: " + (l?.second ?: "Starting the voices…"); bar?.isIndeterminate = l == null; l?.let { bar?.progress = it.first } }
        }
    }

    // ---- view helpers ----
    private fun px(n: Int) = (n * dp).toInt()
    private fun toast(t: String) = Toast.makeText(this, t, Toast.LENGTH_LONG).show()
    private fun ui(f: () -> Unit) = runOnUiThread { if (!isDestroyed) f() }
    private fun web(url: String) { try { startActivity(Intent(Intent.ACTION_VIEW, Uri.parse(url))) } catch (_: Exception) { toast("No browser found") } }

    private fun header(t: String) = body.addView(TextView(this).apply {
        text = t.uppercase(); textSize = 12f; letterSpacing = 0.08f; setTextColor(getColor(R.color.accent))
        typeface = android.graphics.Typeface.DEFAULT_BOLD; setPadding(0, px(24), 0, px(6))
    })
    private fun note(t: String, size: Float = 14f): TextView = TextView(this).apply {
        text = t; textSize = size; setTextColor(getColor(R.color.ink)); setPadding(0, px(5), 0, px(5))
    }.also { body.addView(it) }
    private fun button(label: String, primary: Boolean = true, onTap: () -> Unit) {
        body.addView(TextView(this).apply {
            text = label; textSize = 15f; gravity = Gravity.CENTER
            setBackgroundResource(if (primary) R.drawable.bg_chip_on else R.drawable.bg_chip)
            setTextColor(if (primary) 0xFFFFFFFF.toInt() else getColor(R.color.ink))
            setPadding(px(16), px(12), px(16), px(12)); setOnClickListener { onTap() }
        }, LinearLayout.LayoutParams(-1, -2).apply { topMargin = px(8) })
    }
    private fun field(hintText: String, value: String = "", secret: Boolean = false, onChange: (String) -> Unit = {}): EditText = EditText(this).apply {
        hint = hintText; textSize = 15f; setTextColor(getColor(R.color.ink)); setHintTextColor(getColor(R.color.muted))
        inputType = InputType.TYPE_CLASS_TEXT or if (secret) InputType.TYPE_TEXT_VARIATION_PASSWORD else InputType.TYPE_TEXT_FLAG_CAP_SENTENCES
        setText(value)
        addTextChangedListener(object : android.text.TextWatcher {
            override fun afterTextChanged(s: android.text.Editable?) { onChange(s?.toString() ?: "") }
            override fun beforeTextChanged(s: CharSequence?, a: Int, b: Int, c: Int) {}
            override fun onTextChanged(s: CharSequence?, a: Int, b: Int, c: Int) {}
        })
    }.also { body.addView(it, LinearLayout.LayoutParams(-1, -2)) }
    private fun chips(labels: List<String>, selected: Int, onPick: (Int) -> Unit) {
        val row = LinearLayout(this)
        labels.forEachIndexed { i, l ->
            row.addView(TextView(this).apply {
                text = l; textSize = 14f
                setBackgroundResource(if (i == selected) R.drawable.bg_chip_on else R.drawable.bg_chip)
                setTextColor(if (i == selected) 0xFFFFFFFF.toInt() else getColor(R.color.ink))
                setPadding(px(14), px(9), px(14), px(9)); setOnClickListener { onPick(i); rebuild() }
            }, LinearLayout.LayoutParams(-2, -2).apply { marginEnd = px(8); topMargin = px(6) })
        }
        body.addView(HorizontalScrollView(this).apply { isHorizontalScrollBarEnabled = false; addView(row) })
    }

    // ---- screen ----
    private fun haveKey() = Secrets.get(this, "google") != null
    private fun haveRoutine() = Secrets.get(this, "routineId") != null && Secrets.get(this, "routineToken") != null

    private fun rebuild() {
        shown = key(); body.removeAllViews(); status = null; bar = null
        val ready = haveKey() && haveRoutine()
        if (!ready) setupSection()
        currentSection()
        episodesSection()
        if (ready) { if (showSetup) setupSection() else { header("Setup"); button("Change keys", false) { showSetup = true; rebuild() } } }
        updateStatus()
    }

    private fun currentSection() {
        val i = id
        header(if (i == null) "New podcast" else "This podcast")
        if (i != null) note(PodcastJobs.title(this, i), 18f)
        if (i != null && PodcastJobs.busy(this, i)) {
            status = note("")
            bar = ProgressBar(this, null, android.R.attr.progressBarStyleHorizontal).apply { max = 100 }.also { body.addView(it, LinearLayout.LayoutParams(-1, -2)) }
            if (PodcastJobs.state(this, i) == PodcastJobs.WRITING) PodcastJobs.session(this, i)?.takeIf { it.startsWith("https://claude.ai/") }?.let { u -> button("Watch Claude write it", false) { web(u) } }
            button("Cancel", false) { PodcastJobs.cancel(this, i); rebuild() }
            return
        }
        if (i != null && PodcastJobs.state(this, i) == PodcastJobs.FAILED) {
            note("It stopped: " + PodcastJobs.error(this, i))
            PodcastJobs.session(this, i)?.takeIf { it.startsWith("https://claude.ai/") }?.let { u -> button("Open the Claude session", false) { web(u) } }
        }
        if (i != null && Podcast.exists(this, i)) {
            button("▶  Play episode (${Podcast.fmtTime(Podcast.meta(this, i)?.optInt("secs") ?: 0)})") { play(i) }
            button("Add to listen queue", false) { queue(i) }
        }
        if (i == null) field("What should it be about?", subjectText) { subjectText = it }
        field("Focus on anything in particular? (optional)", focusText) { focusText = it }
        note("Length")
        chips(MINUTES.map { "$it min" }, MINUTES.indexOf(prefs.getInt("minutes", 10))) { prefs.edit().putInt("minutes", MINUTES[it]).apply() }
        note("Style")
        chips(STYLES.map { it.replaceFirstChar(Char::uppercase) }, STYLES.indexOf(prefs.getString("style", STYLES[0]))) { prefs.edit().putString("style", STYLES[it]).apply() }
        voice("Emma's voice", "voiceE", Podcast.DEFAULT_E); voice("George's voice", "voiceG", Podcast.DEFAULT_G)
        button(if (sending) "Asking Claude…" else if (i != null && Podcast.exists(this, i)) "Make a new version" else "Make podcast") { if (!sending) make() }
        if (i != null && Podcast.loadScript(this, i) != null) {
            button("Read the script", false) { readScript(i) }
            button(if (Podcast.exists(this, i)) "Voice this script again" else "Voice this script", false) { voiceNow(i) }
        }
        button("Paste my own script", false) { pasteScript() }
    }

    private fun voice(label: String, pref: String, def: String) {
        note(label)
        val s = Spinner(this); s.adapter = ArrayAdapter(this, android.R.layout.simple_spinner_dropdown_item, Podcast.VOICES)
        s.setSelection(Podcast.VOICES.indexOfFirst { it.substringBefore(" (") == prefs.getString(pref, def) }.coerceAtLeast(0), false)
        s.onItemSelectedListener = object : AdapterView.OnItemSelectedListener {
            override fun onItemSelected(p: AdapterView<*>?, v: View?, pos: Int, i: Long) { prefs.edit().putString(pref, Podcast.VOICES[pos].substringBefore(" (")).apply() }
            override fun onNothingSelected(p: AdapterView<*>?) {}
        }
        body.addView(s)
    }

    private fun episodesSection() {
        val jobs = PodcastJobs.open(this).filter { it != id }
        val eps = Podcast.episodes(this)
        header("My episodes (${eps.size})")
        if (eps.isEmpty() && jobs.isEmpty()) note("None yet.")
        jobs.forEach { j ->
            note(PodcastJobs.title(this, j) + "\n" + when (PodcastJobs.state(this, j)) { PodcastJobs.WRITING -> "Claude is writing it…"; PodcastJobs.VOICING -> "Voicing…"; else -> "Stopped. Tap to see why." })
                .setOnClickListener { id = j; rebuild() }
        }
        eps.forEach { e ->
            val m = Podcast.meta(this, e)
            note((m?.optString("title") ?: e) + "\n" + Podcast.fmtTime(m?.optInt("secs") ?: 0) + "  ·  " + m?.optString("voices").orEmpty(), 15f)
            val row = LinearLayout(this)
            fun act(l: String, f: () -> Unit) = row.addView(TextView(this).apply { text = l; textSize = 15f; setTextColor(getColor(R.color.accent)); setPadding(0, px(6), px(26), px(12)); setOnClickListener { f() } })
            act("▶ Play") { play(e) }; act("Queue") { queue(e) }; act("Open") { id = e; rebuild() }
            act("Delete") {
                AlertDialog.Builder(this).setTitle("Delete this episode?").setMessage("Removes its audio and script from this phone.")
                    .setPositiveButton("Delete") { _, _ -> if (BackgroundListen.currentId == e) BackgroundListen.stop(); Podcast.delete(this, e); rebuild() }.setNegativeButton("Cancel", null).show()
            }
            body.addView(row)
        }
        if (id != null) button("New podcast on any subject", false) { id = null; subjectText = ""; focusText = ""; rebuild() }
    }

    private fun setupSection() {
        header("Setup")
        note("1. Google key (the voices): " + if (haveKey()) "saved ✓" else "not set yet", 15f)
        val k = field("Paste the Google key from Voice Studio", secret = true)
        button("Save and test key", !haveKey()) {
            val v = k.text.toString().trim()
            if (v.isEmpty()) toast("Paste the key first.") else {
                toast("Testing the key…")
                Thread {
                    val r = runCatching { PodcastRender.testKey(v) }
                    ui {
                        val n = r.getOrDefault(0)
                        if (n > 0) { Secrets.put(this, "google", v); toast("The key works. Saved."); rebuild() }
                        else toast(r.exceptionOrNull()?.message ?: "The key works, but it has no Chirp 3 HD voices.")
                    }
                }.start()
            }
        }
        button("Open my Google keys", false) { web(GOOGLE_KEYS) }
        note("2. Claude routine (the script writer): " + if (haveRoutine()) "saved ✓" else "not set yet", 15f)
        note("Copy the prompt, open Claude, tap New task and paste it. Set the trigger to API and the repository to repoapp, then Create. Copy the token and the Fire URL into the boxes below. Claude calls these scheduled tasks or routines.", 13f)
        button("Copy the prompt", false) {
            val t = assets.open("podcast-routine.txt").bufferedReader().use { it.readText() }
            (getSystemService(Context.CLIPBOARD_SERVICE) as ClipboardManager).setPrimaryClip(ClipData.newPlainText("Routine prompt", t)); toast("Copied. Paste it into the new task.")
        }
        button("Open Claude scheduled tasks", false) { web(ROUTINES) }
        val u = field("Paste the Fire URL (it contains trig_)"); val t = field("Paste the token (starts with sk-ant-)", secret = true)
        button("Save routine", !haveRoutine()) {
            val rid = Regex("trig_[A-Za-z0-9_-]+").find(u.text)?.value; val tok = Regex("sk-ant-[A-Za-z0-9_-]+").find(t.text)?.value
            if (rid == null) toast("The Fire URL should contain trig_.") else if (tok == null) toast("The token should start with sk-ant-.")
            else { Secrets.put(this, "routineId", rid); Secrets.put(this, "routineToken", tok); showSetup = false; toast("Routine saved."); rebuild() }
        }
    }

    // ---- actions ----
    private fun play(e: String) { if (BackgroundListen.startEpisode(this, e)) toast("Playing. It carries on with the screen off.") else toast("This episode could not be played.") }
    private fun queue(e: String) = toast(if (ListenQueue.add(this, e)) "Added to the listen queue." else "Already in the queue.")
    private fun askNotifications() {
        if (Build.VERSION.SDK_INT >= 33 && checkSelfPermission(android.Manifest.permission.POST_NOTIFICATIONS) != android.content.pm.PackageManager.PERMISSION_GRANTED)
            requestPermissions(arrayOf(android.Manifest.permission.POST_NOTIFICATIONS), 78)
    }

    /** The open podcast, or a new id for a typed subject (null when nothing is typed). */
    private fun target(fallback: String? = null): Pair<String, String>? {
        id?.let { return it to PodcastJobs.title(this, it) }
        val s = subjectText.trim().ifEmpty { fallback ?: return null }
        val slug = s.lowercase().replace(Regex("[^a-z0-9]+"), "-").trim('-').take(40).trim('-')
        return "topic-" + (if (slug.isEmpty()) "" else "$slug-") + UUID.randomUUID().toString().take(6) to s
    }

    private fun make() {
        if (!haveKey() || !haveRoutine()) { toast("Finish Setup at the top of this screen first."); return }
        val (i, title) = target() ?: run { toast("Type what it should be about."); return }
        askNotifications()
        val mins = prefs.getInt("minutes", 10); val style = prefs.getString("style", STYLES[0])!!; val focus = focusText
        sending = true; rebuild()
        Thread {
            val r = runCatching { PodcastJobs.request(applicationContext, i, title, mins, style, focus) }
            ui { sending = false; r.onSuccess { id = i }.onFailure { toast(it.message ?: "Could not reach Claude.") }; rebuild() }
        }.start()
    }

    private fun voiceNow(i: String) {
        if (!haveKey()) { toast("Add your Google key under Setup first."); return }
        askNotifications(); PodcastJobs.voice(this, i, PodcastJobs.title(this, i)); rebuild()
    }

    private fun readScript(i: String) {
        val s = Podcast.loadScript(this, i) ?: return
        AlertDialog.Builder(this).setTitle(s.title ?: "Script").setMessage(s.lines.joinToString("\n\n") { (if (it.spk == 'E') "Emma: " else "George: ") + it.text }).setPositiveButton("Close", null).show()
    }

    private fun pasteScript() {
        val et = EditText(this).apply { hint = "Emma: Welcome…\nGeorge: Today…"; minLines = 6; maxLines = 12; gravity = Gravity.TOP; inputType = InputType.TYPE_CLASS_TEXT or InputType.TYPE_TEXT_FLAG_MULTI_LINE }
        AlertDialog.Builder(this).setTitle("Paste a script").setMessage("Start each line with Emma: or George:. Voice Studio scripts work too.").setView(et)
            .setPositiveButton("Save") { _, _ ->
                try {
                    val s = Podcast.parseScript(et.text.toString())
                    val (i, title) = target(s.title ?: "My script")!!
                    prefs.edit().putString("title_$i", title).apply(); Podcast.saveScript(this, i, s); id = i; rebuild(); toast("Saved: ${s.lines.size} lines. Tap Voice this script.")
                } catch (e: Exception) { toast(e.message ?: "That script could not be read.") }
            }.setNegativeButton("Cancel", null).show()
    }
}
