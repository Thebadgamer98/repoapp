package com.railhistory.app

import android.content.ActivityNotFoundException
import android.content.Context
import android.content.Intent
import android.net.ConnectivityManager
import android.net.NetworkCapabilities
import android.net.Uri
import android.os.Bundle
import android.text.InputType
import android.view.Gravity
import android.view.View
import android.widget.EditText
import android.widget.LinearLayout
import android.widget.ScrollView
import android.widget.TextView
import android.widget.Toast
import androidx.appcompat.app.AppCompatActivity
import org.json.JSONArray
import org.json.JSONObject
import java.net.HttpURLConnection
import java.net.URL
import java.text.DateFormat
import java.util.Date

/**
 * "Request an article": a queue, not a live chat. A request becomes a public GitHub issue labelled
 * article-request (via the same no-login relay as feedback, or a prefilled GitHub form). Claude picks
 * requests up from that label. Status is read back from the issue: queued (open, no status label),
 * researching (status:researching), in review (status:review), published (issue closed).
 */
class ArticleRequestActivity : AppCompatActivity() {
    private lateinit var topic: EditText
    private lateinit var notes: EditText
    private lateinit var list: LinearLayout
    private lateinit var btnSend: TextView
    private var sending = false
    private val relay = BuildConfig.FEEDBACK_RELAY_URL
    private val sp by lazy { getSharedPreferences("rh_article_requests", Context.MODE_PRIVATE) }

    private fun dp(v: Int) = (v * resources.displayMetrics.density).toInt()

    private fun tv(text: String, size: Float, color: Int, bold: Boolean = false) = TextView(this).apply {
        this.text = text; textSize = size; setTextColor(color)
        if (bold) setTypeface(typeface, android.graphics.Typeface.BOLD)
    }

    private fun field(hint: String, lines: Int, max: Int) = EditText(this).apply {
        this.hint = hint
        setBackgroundResource(R.drawable.bg_field)
        setTextColor(getColor(R.color.ink)); setHintTextColor(getColor(R.color.muted)); textSize = 15f
        setPadding(dp(12), dp(12), dp(12), dp(12))
        filters = arrayOf(android.text.InputFilter.LengthFilter(max))
        if (lines > 1) { inputType = InputType.TYPE_CLASS_TEXT or InputType.TYPE_TEXT_FLAG_MULTI_LINE or InputType.TYPE_TEXT_FLAG_CAP_SENTENCES; minLines = lines; gravity = Gravity.TOP or Gravity.START }
        else { inputType = InputType.TYPE_CLASS_TEXT or InputType.TYPE_TEXT_FLAG_CAP_WORDS; maxLines = 1 }
        layoutParams = LinearLayout.LayoutParams(-1, -2).apply { topMargin = dp(10) }
    }

    private fun button(text: String, primary: Boolean) = tv(text, 15f, if (primary) 0xFFFFFFFF.toInt() else getColor(R.color.ink), primary).apply {
        setBackgroundResource(if (primary) R.drawable.bg_chip_on else R.drawable.bg_chip)
        gravity = Gravity.CENTER
        layoutParams = LinearLayout.LayoutParams(-1, dp(48)).apply { topMargin = dp(12) }
    }

    override fun onCreate(savedInstanceState: Bundle?) {
        super.onCreate(savedInstanceState)
        val root = LinearLayout(this).apply { orientation = LinearLayout.VERTICAL; setBackgroundColor(getColor(R.color.bg)) }
        val bar = LinearLayout(this).apply { gravity = Gravity.CENTER_VERTICAL }
        bar.addView(tv("←", 24f, getColor(R.color.ink)).apply {
            gravity = Gravity.CENTER; contentDescription = "Back"
            setOnClickListener { finish() }
            layoutParams = LinearLayout.LayoutParams(dp(48), dp(48))
        })
        bar.addView(tv("Request an article", 19f, getColor(R.color.ink)).apply { typeface = android.graphics.Typeface.SERIF })
        root.addView(bar, LinearLayout.LayoutParams(-1, dp(52)))

        val col = LinearLayout(this).apply { orientation = LinearLayout.VERTICAL; setPadding(dp(16), dp(8), dp(16), dp(24)) }
        col.addView(tv("This is a request queue, not a live chat. Tell us what to cover; it is picked up in order, " +
            "researched, written with maps, figures and a Commons gallery, and appears in a later app update. " +
            "Status below updates when you open this screen.", 13.5f, getColor(R.color.ink2)))
        topic = field("Topic, e.g. Settle–Carlisle line", 1, 120)
        notes = field("Angle, period, sources (optional)", 5, 2000)
        topic.setText(sp.getString("draftTopic", "")); notes.setText(sp.getString("draftNotes", ""))
        col.addView(topic); col.addView(notes)
        col.addView(tv("Requests are public GitHub issues, so please don't include anything private.", 12.5f, getColor(R.color.muted)).apply {
            setPadding(0, dp(10), 0, 0)
        })
        btnSend = button(if (relay.isNotEmpty()) "Submit request" else "Continue on GitHub", true)
        btnSend.setOnClickListener { submit() }
        col.addView(btnSend)
        if (relay.isNotEmpty()) col.addView(button("Post on GitHub instead", false).apply { setOnClickListener { github() } })
        col.addView(tv("Your requests", 15f, getColor(R.color.ink), true).apply { setPadding(0, dp(24), 0, dp(4)) })
        list = LinearLayout(this).apply { orientation = LinearLayout.VERTICAL }
        col.addView(list)
        root.addView(ScrollView(this).apply { addView(col) }, LinearLayout.LayoutParams(-1, 0, 1f))
        setContentView(root)
        window.setSoftInputMode(android.view.WindowManager.LayoutParams.SOFT_INPUT_ADJUST_RESIZE)
    }

    override fun onResume() {
        super.onResume()
        render(emptyMap())
        refreshStatus()
    }

    override fun onPause() {
        super.onPause()
        sp.edit().putString("draftTopic", topic.text.toString()).putString("draftNotes", notes.text.toString()).apply()
    }

    private fun requests(): JSONArray = runCatching { JSONArray(sp.getString("items", "[]")) }.getOrDefault(JSONArray())

    private fun render(status: Map<Int, String>) {
        list.removeAllViews()
        val items = requests()
        if (items.length() == 0) {
            list.addView(tv("Nothing requested yet.", 14f, getColor(R.color.muted)))
            return
        }
        val df = DateFormat.getDateInstance(DateFormat.MEDIUM)
        for (i in items.length() - 1 downTo 0) {
            val o = items.getJSONObject(i)
            val n = o.optInt("n")
            val row = LinearLayout(this).apply { orientation = LinearLayout.VERTICAL; setPadding(0, dp(8), 0, dp(8)) }
            row.addView(tv(o.optString("topic"), 15f, getColor(R.color.ink), true))
            val st = status[n] ?: o.optString("status", "Queued")
            row.addView(tv("$st · requested ${df.format(Date(o.optLong("at")))}" + (if (n > 0) " · #$n" else ""), 13f, getColor(R.color.muted)))
            if (n > 0) row.setOnClickListener {
                runCatching { startActivity(Intent(Intent.ACTION_VIEW, Uri.parse("$ISSUES_URL/$n"))) }
            }
            list.addView(row)
        }
    }

    private fun refreshStatus() {
        val items = requests()
        if (items.length() == 0 || !online()) return
        Thread {
            val found = mutableMapOf<Int, String>()
            for (i in 0 until items.length()) {
                val n = items.getJSONObject(i).optInt("n")
                if (n <= 0) continue
                runCatching {
                    val c = URL("https://api.github.com/repos/Thebadgamer98/repoapp/issues/$n").openConnection() as HttpURLConnection
                    c.connectTimeout = 10000; c.readTimeout = 10000
                    c.setRequestProperty("Accept", "application/vnd.github+json")
                    if (c.responseCode == 200) {
                        val j = JSONObject(c.inputStream.bufferedReader().use { it.readText() })
                        val labels = j.optJSONArray("labels")?.let { a -> (0 until a.length()).map { a.getJSONObject(it).optString("name") } } ?: emptyList()
                        found[n] = when {
                            j.optString("state") == "closed" -> "Published (or closed)"
                            "status:review" in labels -> "Written, in review"
                            "status:researching" in labels -> "Researching"
                            else -> "Queued"
                        }
                    }
                    c.disconnect()
                }
            }
            if (found.isNotEmpty()) {
                val arr = requests()
                for (i in 0 until arr.length()) { val o = arr.getJSONObject(i); found[o.optInt("n")]?.let { o.put("status", it) } }
                sp.edit().putString("items", arr.toString()).apply()
                runOnUiThread { if (!isFinishing && !isDestroyed) render(found) }
            }
        }.start()
    }

    private fun valid(): Boolean {
        if (topic.text.toString().trim().length < 3) { topic.error = "Please give a topic"; topic.requestFocus(); return false }
        return true
    }

    private fun submit() {
        if (relay.isEmpty()) return github()
        if (sending || !valid()) return
        if (!online()) { Toast.makeText(this, "You're offline. Your draft is saved; try again later.", Toast.LENGTH_LONG).show(); return }
        val t = topic.text.toString().trim()
        val payload = JSONObject().put("type", "article").put("summary", t)
            .put("description", notes.text.toString().trim()).put("website", "").toString()
        sending = true; btnSend.text = "Sending…"
        Thread {
            val r = runCatching { post(relay, payload) }
            runOnUiThread {
                sending = false; btnSend.text = "Submit request"
                if (isFinishing || isDestroyed) return@runOnUiThread
                val (code, resp) = r.getOrDefault(-1 to "")
                val j = runCatching { JSONObject(resp) }.getOrNull()
                if (code in 200..299 && j?.optBoolean("ok") == true) {
                    val arr = requests()
                    arr.put(JSONObject().put("topic", t).put("n", j.optInt("number")).put("at", System.currentTimeMillis()).put("status", "Queued"))
                    sp.edit().putString("items", arr.toString()).remove("draftTopic").remove("draftNotes").apply()
                    topic.setText(""); notes.setText("")
                    Toast.makeText(this, "Request queued.", Toast.LENGTH_LONG).show()
                    render(emptyMap())
                } else {
                    val why = j?.optString("error")?.takeIf { it.isNotEmpty() } ?: "Couldn't reach the request service"
                    Toast.makeText(this, "$why. Your draft is saved.", Toast.LENGTH_LONG).show()
                }
            }
        }.start()
    }

    private fun github() {
        if (!valid()) return
        val uri = Uri.parse("$ISSUES_URL/new").buildUpon()
            .appendQueryParameter("template", "article_request.yml")
            .appendQueryParameter("title", "[Article request] " + topic.text.toString().trim())
            .appendQueryParameter("topic", topic.text.toString().trim())
            .appendQueryParameter("notes", notes.text.toString().trim().take(2500))
            .build()
        try { startActivity(Intent(Intent.ACTION_VIEW, uri)) }
        catch (_: ActivityNotFoundException) { Toast.makeText(this, "No browser found.", Toast.LENGTH_LONG).show() }
    }

    private fun post(url: String, body: String): Pair<Int, String> {
        val c = URL(url).openConnection() as HttpURLConnection
        try {
            c.requestMethod = "POST"; c.connectTimeout = 15000; c.readTimeout = 20000; c.doOutput = true
            c.setRequestProperty("Content-Type", "application/json; charset=utf-8")
            c.outputStream.use { it.write(body.toByteArray(Charsets.UTF_8)) }
            val code = c.responseCode
            val s = if (code >= 400) c.errorStream else c.inputStream
            return code to (s?.bufferedReader()?.use { it.readText() } ?: "")
        } finally { c.disconnect() }
    }

    private fun online(): Boolean {
        val cm = getSystemService(ConnectivityManager::class.java) ?: return true
        val caps = cm.getNetworkCapabilities(cm.activeNetwork) ?: return false
        return caps.hasCapability(NetworkCapabilities.NET_CAPABILITY_INTERNET)
    }

    companion object {
        private const val ISSUES_URL = "https://github.com/Thebadgamer98/repoapp/issues"
        fun open(ctx: Context) = ctx.startActivity(Intent(ctx, ArticleRequestActivity::class.java))
    }
}
