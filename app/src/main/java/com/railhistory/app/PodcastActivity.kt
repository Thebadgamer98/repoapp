package com.railhistory.app

import android.app.AlertDialog
import android.content.Context
import android.content.Intent
import android.net.Uri
import android.os.Bundle
import android.text.InputType
import android.view.Gravity
import android.view.WindowManager
import android.widget.ArrayAdapter
import android.widget.EditText
import android.widget.LinearLayout
import android.widget.ProgressBar
import android.widget.ScrollView
import android.widget.Spinner
import android.widget.TextView
import android.widget.Toast
import androidx.appcompat.app.AppCompatActivity
import org.json.JSONObject
import java.net.HttpURLConnection
import java.net.URL
import java.util.UUID

/**
 * Podcast episodes. For an article: ask a Claude routine to write a two-host script (it saves it to the repo, the app
 * fetches it), voice it with Google Chirp 3 HD, and play it in the background player. Also lists every episode.
 */
class PodcastActivity : AppCompatActivity() {
    private lateinit var body: LinearLayout
    private val dp get() = resources.displayMetrics.density
    private var id: String? = null
    private var title: String = ""
    private var statusView: TextView? = null
    private var progress: ProgressBar? = null
    @Volatile private var polling = false
    @Volatile private var rendering = false
    @Volatile private var cancelRender = false
    private val prefs get() = getSharedPreferences("podcast", Context.MODE_PRIVATE)

    companion object {
        private const val REPO = "Thebadgamer98/repoapp"
        private const val BRANCH = "claude/podcast-scripts"
        fun open(ctx: Context, articleId: String?) = ctx.startActivity(Intent(ctx, PodcastActivity::class.java).apply { if (articleId != null) putExtra("id", articleId) })
    }

    override fun onCreate(savedInstanceState: Bundle?) {
        super.onCreate(savedInstanceState)
        id = intent.getStringExtra("id")
        title = id?.let { Catalog.byId(this, it)?.title } ?: ""
        val root = LinearLayout(this).apply { orientation = LinearLayout.VERTICAL; setBackgroundColor(getColor(R.color.bg)) }
        root.addView(TextView(this).apply {
            text = "‹  Podcast episodes"; textSize = 20f; typeface = android.graphics.Typeface.SERIF
            setTextColor(getColor(R.color.ink)); setPadding((16 * dp).toInt(), (18 * dp).toInt(), (16 * dp).toInt(), (12 * dp).toInt())
            setOnClickListener { finish() }
        })
        body = LinearLayout(this).apply { orientation = LinearLayout.VERTICAL; setPadding((16 * dp).toInt(), 0, (16 * dp).toInt(), (32 * dp).toInt()) }
        root.addView(ScrollView(this).apply { addView(body) }, LinearLayout.LayoutParams(-1, 0, 1f))
        setContentView(root)
        rebuild()
        id?.let { resumePolling(it) }
    }

    override fun onDestroy() { polling = false; window.clearFlags(WindowManager.LayoutParams.FLAG_KEEP_SCREEN_ON); super.onDestroy() }

    // ---- small view helpers ----
    private fun header(t: String) = body.addView(TextView(this).apply {
        text = t.uppercase(); textSize = 12f; letterSpacing = 0.08f; setTextColor(getColor(R.color.accent))
        typeface = android.graphics.Typeface.DEFAULT_BOLD; setPadding(0, (22 * dp).toInt(), 0, (8 * dp).toInt())
    })
    private fun note(t: String, onTap: (() -> Unit)? = null): TextView = TextView(this).apply {
        text = t; textSize = 13.5f; setTextColor(getColor(R.color.ink)); setPadding(0, (6 * dp).toInt(), 0, (6 * dp).toInt())
        if (onTap != null) setOnClickListener { onTap() }
    }.also { body.addView(it) }
    private fun button(label: String, enabled: Boolean = true, onTap: () -> Unit): TextView = TextView(this).apply {
        text = label; textSize = 15f; gravity = Gravity.CENTER; isEnabled = enabled; alpha = if (enabled) 1f else 0.4f
        setBackgroundResource(R.drawable.bg_chip_on); setTextColor(0xFFFFFFFF.toInt())
        setPadding((16 * dp).toInt(), (12 * dp).toInt(), (16 * dp).toInt(), (12 * dp).toInt())
        setOnClickListener { if (isEnabled) onTap() }
    }.also { body.addView(it, LinearLayout.LayoutParams(-1, -2).apply { topMargin = (8 * dp).toInt() }) }
    private fun field(hint: String, value: String = "", secret: Boolean = false, lines: Int = 1): EditText = EditText(this).apply {
        this.hint = hint; setText(value); textSize = 14f; setTextColor(getColor(R.color.ink)); setHintTextColor(getColor(R.color.muted))
        inputType = if (secret) InputType.TYPE_CLASS_TEXT or InputType.TYPE_TEXT_VARIATION_PASSWORD else if (lines > 1) InputType.TYPE_CLASS_TEXT or InputType.TYPE_TEXT_FLAG_MULTI_LINE else InputType.TYPE_CLASS_TEXT
        if (lines > 1) { minLines = lines; gravity = Gravity.TOP }
        setSingleLine(lines == 1)
    }.also { body.addView(it) }
    private fun ui(f: () -> Unit) = runOnUiThread { if (!isDestroyed) f() }
    private fun say(t: String) = ui { statusView?.text = t }

    // ---- screen ----
    private fun rebuild() {
        body.removeAllViews(); statusView = null; progress = null
        val haveKey = Secrets.get(this, "google") != null
        val haveRoutine = Secrets.get(this, "routineId") != null && Secrets.get(this, "routineToken") != null
        id?.let { articleSection(it, haveKey, haveRoutine) }
        episodesSection()
        setupSection(haveKey, haveRoutine)
    }

    private fun articleSection(aid: String, haveKey: Boolean, haveRoutine: Boolean) {
        header("This article")
        note(title.ifEmpty { aid }).textSize = 17f
        val script = Podcast.loadScript(this, aid)
        note(if (script != null) "Script ready: ${script.lines.size} spoken lines." else "No script yet.")
        if (!haveKey) note("Add your Google key under Setup (below) before making audio.")
        val focus = field("Optional: what should the episode focus on?", prefs.getString("focus_$aid", "") ?: "")
        button("Ask Claude to write the script", haveRoutine && !rendering) {
            prefs.edit().putString("focus_$aid", focus.text.toString()).apply()
            fireRoutine(aid, focus.text.toString().trim())
        }
        if (!haveRoutine) note("To use this, add the routine details under Setup. Or paste a script yourself:")
        button("Paste a script instead") { pasteScript(aid) }
        header("Voices")
        val e = spinner("Emma", prefs.getString("voiceE", Podcast.DEFAULT_E)!!) { prefs.edit().putString("voiceE", it).apply() }
        val g = spinner("George", prefs.getString("voiceG", Podcast.DEFAULT_G)!!) { prefs.edit().putString("voiceG", it).apply() }
        if (e == null || g == null) return
        button(if (Podcast.exists(this, aid)) "Make the audio again" else "Make the audio", script != null && haveKey && !rendering) { startRender(aid, script!!) }
        progress = ProgressBar(this, null, android.R.attr.progressBarStyleHorizontal).apply { max = 100; visibility = if (rendering) android.view.View.VISIBLE else android.view.View.GONE }
        body.addView(progress)
        statusView = note(if (rendering) "Working…" else "")
        if (rendering) button("Cancel") { cancelRender = true }
        if (Podcast.exists(this, aid)) {
            header("Episode")
            val m = Podcast.meta(this, aid)
            note("${m?.optString("title").orEmpty()}  ·  ${Podcast.fmtTime(m?.optInt("secs") ?: 0)}  ·  ${m?.optString("voices").orEmpty()}")
            button("Play now") { BackgroundListen.startEpisode(this, aid); Toast.makeText(this, "Playing. It keeps going with the screen off.", Toast.LENGTH_SHORT).show() }
            button("Add to listen queue") { Toast.makeText(this, if (ListenQueue.add(this, aid)) "Added to the listen queue." else "Already queued.", Toast.LENGTH_SHORT).show() }
        }
    }

    private fun spinner(who: String, saved: String, onPick: (String) -> Unit): Spinner? {
        body.addView(TextView(this).apply { text = who; textSize = 13f; setTextColor(getColor(R.color.muted)); setPadding(0, (8 * dp).toInt(), 0, 0) })
        val s = Spinner(this)
        val ad = ArrayAdapter(this, android.R.layout.simple_spinner_dropdown_item, Podcast.VOICES); s.adapter = ad
        s.setSelection(Podcast.VOICES.indexOfFirst { it.startsWith(saved) }.coerceAtLeast(0))
        s.onItemSelectedListener = object : android.widget.AdapterView.OnItemSelectedListener {
            override fun onItemSelected(p: android.widget.AdapterView<*>?, v: android.view.View?, pos: Int, i: Long) { onPick(Podcast.VOICES[pos].substringBefore(" (")) }
            override fun onNothingSelected(p: android.widget.AdapterView<*>?) {}
        }
        body.addView(s); return s
    }

    private fun episodesSection() {
        val eps = Podcast.episodes(this)
        header("All episodes (${eps.size})")
        if (eps.isEmpty()) { note("None yet. Open an article's menu and choose Podcast episode."); return }
        eps.forEach { eid ->
            val m = Podcast.meta(this, eid)
            val row = LinearLayout(this).apply { orientation = LinearLayout.VERTICAL; setPadding(0, (8 * dp).toInt(), 0, (8 * dp).toInt()) }
            row.addView(TextView(this).apply { text = m?.optString("title") ?: eid; textSize = 15f; setTextColor(getColor(R.color.ink)) })
            row.addView(TextView(this).apply { text = Podcast.fmtTime(m?.optInt("secs") ?: 0) + "  ·  " + (m?.optString("voices") ?: ""); textSize = 12f; setTextColor(getColor(R.color.muted)) })
            val acts = LinearLayout(this).apply { orientation = LinearLayout.HORIZONTAL }
            fun act(l: String, f: () -> Unit) = acts.addView(TextView(this).apply {
                text = l; textSize = 14f; setTextColor(getColor(R.color.accent)); setPadding(0, (8 * dp).toInt(), (22 * dp).toInt(), (4 * dp).toInt()); setOnClickListener { f() }
            })
            act("Play") { BackgroundListen.startEpisode(this, eid) }
            act("Queue") { Toast.makeText(this, if (ListenQueue.add(this, eid)) "Added to the listen queue." else "Already queued.", Toast.LENGTH_SHORT).show() }
            act("Delete") {
                AlertDialog.Builder(this).setTitle("Delete this episode?").setMessage("The audio file is removed from this phone. The script stays.")
                    .setPositiveButton("Delete") { _, _ -> Podcast.delete(this, eid); rebuild() }.setNegativeButton("Cancel", null).show()
            }
            row.addView(acts); body.addView(row)
        }
    }

    private fun setupSection(haveKey: Boolean, haveRoutine: Boolean) {
        header("Setup" + if (haveKey && haveRoutine) " (done)" else "")
        note("Google key: " + if (haveKey) "saved (encrypted on this phone, never backed up)" else "not set")
        val key = field("Paste your Google API key", secret = true)
        button("Save and test the key") {
            val k = key.text.toString().trim(); if (k.isEmpty()) { Toast.makeText(this, "Paste the key first.", Toast.LENGTH_SHORT).show(); return@button }
            Toast.makeText(this, "Testing…", Toast.LENGTH_SHORT).show()
            Thread {
                val r = runCatching { PodcastRender.testKey(k) }
                ui {
                    r.onSuccess { n -> if (n > 0) { Secrets.put(this, "google", k); Toast.makeText(this, "Key works: $n British voices. Saved.", Toast.LENGTH_LONG).show(); rebuild() }
                        else Toast.makeText(this, "The key answered but no Chirp 3 HD voices came back. Is Cloud Text-to-Speech enabled?", Toast.LENGTH_LONG).show() }
                    r.onFailure { Toast.makeText(this, "Key failed: ${it.message}", Toast.LENGTH_LONG).show() }
                }
            }.start()
        }
        note("Script writer (Claude routine): " + if (haveRoutine) "saved" else "not set")
        val rid = field("Routine ID (starts with trig_)", secret = true)
        val tok = field("Routine token (starts with sk-ant-oat01-)", secret = true)
        button("Save routine details") {
            val a = rid.text.toString().trim().substringAfterLast('/'); val b = tok.text.toString().trim()
            if (!a.startsWith("trig_") || !b.startsWith("sk-ant-")) { Toast.makeText(this, "The ID should start with trig_ and the token with sk-ant-.", Toast.LENGTH_LONG).show(); return@button }
            Secrets.put(this, "routineId", a); Secrets.put(this, "routineToken", b); rebuild()
        }
    }

    // ---- script from the Claude routine ----
    private fun fireRoutine(aid: String, focus: String) {
        val rid = Secrets.get(this, "routineId") ?: return; val tok = Secrets.get(this, "routineToken") ?: return
        val nonce = UUID.randomUUID().toString().take(8)
        val text = "PODCAST REQUEST\nrequest: $nonce\narticle_id: $aid\ntitle: $title\nfocus: ${focus.ifEmpty { "none, cover the whole article" }}\n"
        say("Asking Claude…")
        Thread {
            val r = runCatching {
                val c = URL("https://api.anthropic.com/v1/claude_code/routines/$rid/fire").openConnection() as HttpURLConnection
                try {
                    c.requestMethod = "POST"; c.doOutput = true; c.connectTimeout = 15000; c.readTimeout = 30000
                    c.setRequestProperty("Authorization", "Bearer $tok"); c.setRequestProperty("anthropic-version", "2023-06-01")
                    c.setRequestProperty("anthropic-beta", "experimental-cc-routine-2026-04-01"); c.setRequestProperty("Content-Type", "application/json")
                    c.outputStream.use { it.write(JSONObject().put("text", text).toString().toByteArray()) }
                    val code = c.responseCode
                    val b = (if (code in 200..299) c.inputStream else c.errorStream)?.bufferedReader()?.use { it.readText() } ?: ""
                    if (code !in 200..299) error(when (code) { 401 -> "the routine token was refused (HTTP 401)"; 429 -> "too many requests this hour (HTTP 429)"; else -> "HTTP $code ${b.take(200)}" })
                    JSONObject(b).optString("claude_code_session_url")
                } finally { c.disconnect() }
            }
            ui {
                r.onSuccess { url ->
                    prefs.edit().putString("req_$aid", "$nonce|${System.currentTimeMillis()}|$url").apply()
                    Toast.makeText(this, "Sent. Claude is writing it; this takes several minutes.", Toast.LENGTH_LONG).show()
                    resumePolling(aid)
                }
                r.onFailure { say("Could not start the routine: ${it.message}") }
            }
        }.start()
    }

    /** While a request is outstanding, checks GitHub every 20 seconds for the script the routine commits. */
    private fun resumePolling(aid: String) {
        val req = prefs.getString("req_$aid", null)?.split("|") ?: return
        val nonce = req[0]; val sent = req.getOrNull(1)?.toLongOrNull() ?: return; val url = req.getOrNull(2).orEmpty()
        if (System.currentTimeMillis() - sent > 45 * 60_000L || polling) return
        polling = true
        ui { statusView?.text = "Claude is writing the script… (checking every 20 seconds)"; if (url.isNotEmpty()) note("Watch it work: tap here to open the Claude session.") { startActivity(Intent(Intent.ACTION_VIEW, Uri.parse(url))) } }
        Thread {
            while (polling && System.currentTimeMillis() - sent < 45 * 60_000L) {
                val s = runCatching {
                    val c = URL("https://raw.githubusercontent.com/$REPO/$BRANCH/podcasts/$aid.json?t=${System.currentTimeMillis()}").openConnection() as HttpURLConnection
                    try { if (c.responseCode == 200) Podcast.parseScript(c.inputStream.bufferedReader().use { it.readText() }) else null } finally { c.disconnect() }
                }.getOrNull()
                if (s != null && s.request == nonce) {
                    Podcast.saveScript(this, aid, s); prefs.edit().remove("req_$aid").apply(); polling = false
                    ui { Toast.makeText(this, "The script is ready.", Toast.LENGTH_LONG).show(); rebuild() }
                    return@Thread
                }
                try { Thread.sleep(20_000) } catch (_: InterruptedException) { return@Thread }
            }
            polling = false
        }.start()
    }

    private fun pasteScript(aid: String) {
        val et = EditText(this).apply { hint = "Emma: …\nGeorge: …"; minLines = 8; gravity = Gravity.TOP; inputType = InputType.TYPE_CLASS_TEXT or InputType.TYPE_TEXT_FLAG_MULTI_LINE }
        AlertDialog.Builder(this).setTitle("Paste the script").setView(et)
            .setPositiveButton("Use it") { _, _ ->
                runCatching { Podcast.parseScript(et.text.toString()) }
                    .onSuccess { Podcast.saveScript(this, aid, it); rebuild() }
                    .onFailure { Toast.makeText(this, it.message, Toast.LENGTH_LONG).show() }
            }.setNegativeButton("Cancel", null).show()
    }

    // ---- voicing ----
    private fun startRender(aid: String, script: PScript) {
        if (rendering) return
        rendering = true; cancelRender = false
        window.addFlags(WindowManager.LayoutParams.FLAG_KEEP_SCREEN_ON)
        val vE = Podcast.voiceName(prefs.getString("voiceE", Podcast.DEFAULT_E)!!); val vG = Podcast.voiceName(prefs.getString("voiceG", Podcast.DEFAULT_G)!!)
        val t = script.title?.takeIf { it.isNotBlank() } ?: title.ifEmpty { aid }
        rebuild()
        Thread {
            val r = runCatching {
                PodcastRender.render(this, aid, t, script, vE, vG, { done, total, msg -> ui { progress?.progress = done * 100 / maxOf(total, 1); statusView?.text = msg } }, { cancelRender })
            }
            rendering = false
            ui {
                window.clearFlags(WindowManager.LayoutParams.FLAG_KEEP_SCREEN_ON)
                r.onSuccess { Toast.makeText(this, "Episode ready.", Toast.LENGTH_LONG).show() }
                r.onFailure { if (it is PodcastRender.Cancelled) Toast.makeText(this, "Cancelled.", Toast.LENGTH_SHORT).show() else Toast.makeText(this, "Failed: ${it.message}", Toast.LENGTH_LONG).show() }
                rebuild()
            }
        }.start()
    }
}
