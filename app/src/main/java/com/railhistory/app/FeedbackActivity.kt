package com.railhistory.app

import android.content.ActivityNotFoundException
import android.content.Context
import android.content.Intent
import android.graphics.Color
import android.net.ConnectivityManager
import android.net.NetworkCapabilities
import android.net.Uri
import android.os.Build
import android.os.Bundle
import android.widget.EditText
import android.widget.TextView
import android.widget.Toast
import androidx.appcompat.app.AppCompatActivity

/**
 * In-app feedback. Nothing is sent from the app itself and no GitHub token ships in the APK:
 * "Continue on GitHub" opens a prefilled issue form in the browser, where the user signs in
 * and presses Submit. "Share instead" hands the same text to any app (email, messages, notes).
 * The draft is kept until it is sent, so nothing is lost when the user is offline.
 */
class FeedbackActivity : AppCompatActivity() {
    private lateinit var typeBug: TextView
    private lateinit var typeFeature: TextView
    private lateinit var subject: EditText
    private lateinit var message: EditText
    private lateinit var contact: EditText
    private var isBug = true
    private var articleId: String? = null
    private var articleTitle: String? = null
    private val sp by lazy { getSharedPreferences("rh_feedback", Context.MODE_PRIVATE) }

    override fun onCreate(savedInstanceState: Bundle?) {
        super.onCreate(savedInstanceState)
        setContentView(R.layout.activity_feedback)
        articleId = intent.getStringExtra("article")
        articleTitle = articleId?.let { Catalog.byId(this, it)?.title }

        typeBug = findViewById(R.id.typeBug)
        typeFeature = findViewById(R.id.typeFeature)
        subject = findViewById(R.id.title)
        message = findViewById(R.id.message)
        contact = findViewById(R.id.contact)

        if (savedInstanceState == null) {
            isBug = sp.getBoolean("bug", true)
            subject.setText(sp.getString("title", ""))
            message.setText(sp.getString("message", ""))
            contact.setText(sp.getString("contact", ""))
        } else {
            isBug = savedInstanceState.getBoolean("bug", true)
        }
        typeBug.setOnClickListener { isBug = true; styleType() }
        typeFeature.setOnClickListener { isBug = false; styleType() }
        styleType()

        findViewById<TextView>(R.id.info).text = "Included automatically:\n" + appInfo()
        findViewById<TextView>(R.id.btnBack).setOnClickListener { finish() }
        findViewById<TextView>(R.id.btnGithub).setOnClickListener { sendGithub() }
        findViewById<TextView>(R.id.btnShare).setOnClickListener { share() }
    }

    override fun onSaveInstanceState(outState: Bundle) {
        super.onSaveInstanceState(outState)
        outState.putBoolean("bug", isBug)
    }

    override fun onPause() {
        super.onPause()
        sp.edit()
            .putBoolean("bug", isBug)
            .putString("title", subject.text.toString())
            .putString("message", message.text.toString())
            .putString("contact", contact.text.toString())
            .apply()
    }

    private fun styleType() {
        for ((tv, on) in listOf(typeBug to isBug, typeFeature to !isBug)) {
            tv.setBackgroundResource(if (on) R.drawable.bg_chip_on else R.drawable.bg_chip)
            tv.setTextColor(if (on) Color.WHITE else getColor(R.color.ink))
        }
    }

    private fun appInfo(): String {
        val version = runCatching { packageManager.getPackageInfo(packageName, 0).versionName }.getOrNull() ?: "?"
        val lines = mutableListOf(
            "App: Railway History $version",
            "Android: ${Build.VERSION.RELEASE} (API ${Build.VERSION.SDK_INT})",
            "Device: ${Build.MANUFACTURER} ${Build.MODEL}",
        )
        articleId?.let { lines.add("Article: $it" + (articleTitle?.let { t -> " ($t)" } ?: "")) }
        return lines.joinToString("\n")
    }

    private fun validMessage(): String? {
        val m = message.text.toString().trim()
        if (m.isEmpty()) {
            message.error = "Please write a few words first"
            message.requestFocus()
            return null
        }
        return m
    }

    private fun summary(m: String): String {
        val t = subject.text.toString().trim().ifEmpty { m.lineSequence().first().take(70) }
        return (if (isBug) "[Bug] " else "[Feature] ") + t
    }

    private fun sendGithub() {
        val m = validMessage() ?: return
        if (!online()) {
            Toast.makeText(this, "You're offline. Your draft is saved; use Share instead or try again later.", Toast.LENGTH_LONG).show()
            return
        }
        // GitHub fills issue form fields from query parameters named by field id.
        // Keep the URL comfortably under browser and GitHub length limits.
        val body = if (m.length > MAX_URL_TEXT) m.take(MAX_URL_TEXT) + "\n\n[message shortened by the app]" else m
        val uri = Uri.parse(ISSUES_URL).buildUpon()
            .appendQueryParameter("template", if (isBug) "bug_report.yml" else "feature_request.yml")
            .appendQueryParameter("title", summary(m))
            .appendQueryParameter("description", body)
            .appendQueryParameter("article", articleId?.let { id -> id + (articleTitle?.let { " ($it)" } ?: "") } ?: "")
            .appendQueryParameter("contact", contact.text.toString().trim())
            .appendQueryParameter("app-info", appInfo())
            .build()
        try {
            startActivity(Intent(Intent.ACTION_VIEW, uri))
            clearDraft()
            finish()
        } catch (_: ActivityNotFoundException) {
            Toast.makeText(this, "No browser found. Use Share instead.", Toast.LENGTH_LONG).show()
        }
    }

    private fun share() {
        val m = validMessage() ?: return
        val c = contact.text.toString().trim()
        val text = buildString {
            appendLine(summary(m))
            appendLine()
            appendLine(m)
            if (c.isNotEmpty()) { appendLine(); appendLine("Contact: $c") }
            appendLine()
            append(appInfo())
        }
        val send = Intent(Intent.ACTION_SEND)
            .setType("text/plain")
            .putExtra(Intent.EXTRA_SUBJECT, "Railway History feedback: " + summary(m))
            .putExtra(Intent.EXTRA_TEXT, text)
        try {
            startActivity(Intent.createChooser(send, "Send feedback"))
        } catch (_: ActivityNotFoundException) {
            Toast.makeText(this, "No app available to share with.", Toast.LENGTH_LONG).show()
        }
    }

    private fun clearDraft() {
        sp.edit().clear().apply()
        subject.setText(""); message.setText(""); contact.setText("")
    }

    private fun online(): Boolean {
        val cm = getSystemService(ConnectivityManager::class.java) ?: return true
        val caps = cm.getNetworkCapabilities(cm.activeNetwork) ?: return false
        return caps.hasCapability(NetworkCapabilities.NET_CAPABILITY_INTERNET)
    }

    companion object {
        const val ISSUES_URL = "https://github.com/Thebadgamer98/repoapp/issues/new"
        private const val MAX_URL_TEXT = 2500

        fun open(ctx: Context, articleId: String? = null) {
            ctx.startActivity(Intent(ctx, FeedbackActivity::class.java).putExtra("article", articleId))
        }
    }
}
