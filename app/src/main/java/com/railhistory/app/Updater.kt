package com.railhistory.app

import android.app.Activity
import android.app.PendingIntent
import android.content.BroadcastReceiver
import android.content.Context
import android.content.Intent
import android.content.pm.PackageInstaller
import android.net.Uri
import android.os.Build
import android.provider.Settings
import android.widget.Toast
import org.json.JSONObject
import java.net.HttpURLConnection
import java.net.URL

/**
 * One-tap updates from the GitHub "latest" release.
 *
 * CI publishes every build of main to the release tagged `latest`, titled
 * "Railway History (build N)", where N is also the APK's versionCode. The app asks
 * GitHub's public API for that title (no token, repo is public), and if N is newer
 * than the installed build it offers to download the APK and hand it to the system
 * installer. Every build is signed with the same key, so it installs over the old one
 * and keeps bookmarks and reading progress. Offline, the check fails quietly.
 */
object Updater {
    private const val REPO = "Thebadgamer98/repoapp"
    private const val API = "https://api.github.com/repos/$REPO/releases/tags/${BuildConfig.RELEASE_TAG}"
    const val APK_URL = "https://github.com/$REPO/releases/download/${BuildConfig.RELEASE_TAG}/${BuildConfig.APK_NAME}"
    private const val PREFS = "updater"
    private const val CHECK_EVERY_MS = 15 * 60 * 1000L
    private val BUILD = Regex("""build\s+(\d+)""", RegexOption.IGNORE_CASE)

    val installed: Int get() = BuildConfig.VERSION_CODE

    /** Calls back on the UI thread: onNewer(build) if a newer build exists, else onLatest() (also when offline). */
    fun check(activity: Activity, force: Boolean = false, onLatest: () -> Unit = {}, onNewer: (Int) -> Unit) {
        val prefs = activity.getSharedPreferences(PREFS, Context.MODE_PRIVATE)
        val now = System.currentTimeMillis()
        val cached = prefs.getInt("remote", 0)
        if (!force && now - prefs.getLong("checkedAt", 0) < CHECK_EVERY_MS) {
            if (cached > installed) onNewer(cached) else onLatest()
            return
        }
        Thread {
            val remote = runCatching { fetchRemoteBuild() }.getOrNull()
            if (remote != null) prefs.edit().putLong("checkedAt", now).putInt("remote", remote).apply()
            activity.runOnUiThread {
                if (activity.isFinishing || activity.isDestroyed) return@runOnUiThread
                if (remote != null && remote > installed) onNewer(remote) else onLatest()
            }
        }.start()
    }

    private fun fetchRemoteBuild(): Int? {
        val c = URL(API).openConnection() as HttpURLConnection
        c.connectTimeout = 8000
        c.readTimeout = 8000
        c.setRequestProperty("Accept", "application/vnd.github+json")
        c.setRequestProperty("User-Agent", "RailwayHistory-app")
        try {
            if (c.responseCode != 200) return null
            val json = JSONObject(c.inputStream.bufferedReader().use { it.readText() })
            val hasApk = (0 until json.getJSONArray("assets").length()).any {
                json.getJSONArray("assets").getJSONObject(it).optString("name") == BuildConfig.APK_NAME
            }
            if (!hasApk) return null
            return BUILD.find(json.optString("name"))?.groupValues?.get(1)?.toIntOrNull()
        } finally {
            c.disconnect()
        }
    }

    /**
     * Downloads the APK and starts the system install prompt. Returns false (and opens the
     * one-time "Install unknown apps" setting) if the user has not yet allowed this app to
     * install updates; call again after they come back.
     */
    fun install(activity: Activity, onProgress: (Int) -> Unit, onError: (String) -> Unit): Boolean {
        if (Build.VERSION.SDK_INT >= 26 && !activity.packageManager.canRequestPackageInstalls()) {
            Toast.makeText(activity, "Allow Railway History to install updates, then go back.", Toast.LENGTH_LONG).show()
            activity.startActivity(
                Intent(Settings.ACTION_MANAGE_UNKNOWN_APP_SOURCES, Uri.parse("package:${activity.packageName}"))
            )
            return false
        }
        val app = activity.applicationContext
        Thread {
            try {
                val installer = app.packageManager.packageInstaller
                val params = PackageInstaller.SessionParams(PackageInstaller.SessionParams.MODE_FULL_INSTALL)
                params.setAppPackageName(app.packageName)
                val sessionId = installer.createSession(params)
                installer.openSession(sessionId).use { session ->
                    download(session) { pct -> activity.runOnUiThread { onProgress(pct) } }
                    activity.runOnUiThread { onProgress(100) }
                    val intent = Intent(app, InstallReceiver::class.java)
                    val flags = PendingIntent.FLAG_UPDATE_CURRENT or
                        (if (Build.VERSION.SDK_INT >= 31) PendingIntent.FLAG_MUTABLE else 0)
                    val pi = PendingIntent.getBroadcast(app, sessionId, intent, flags)
                    session.commit(pi.intentSender)
                }
            } catch (e: Exception) {
                activity.runOnUiThread { onError(e.message ?: "Download failed") }
            }
        }.start()
        return true
    }

    private fun download(session: PackageInstaller.Session, onProgress: (Int) -> Unit) {
        val c = URL(APK_URL).openConnection() as HttpURLConnection
        c.connectTimeout = 15000
        c.readTimeout = 30000
        c.instanceFollowRedirects = true
        c.setRequestProperty("User-Agent", "RailwayHistory-app")
        try {
            if (c.responseCode != 200) throw IllegalStateException("Download failed (HTTP ${c.responseCode})")
            val total = c.contentLengthLong
            session.openWrite("RailwayHistory.apk", 0, if (total > 0) total else -1).use { out ->
                c.inputStream.use { input ->
                    val buf = ByteArray(64 * 1024)
                    var done = 0L
                    var lastPct = -1
                    while (true) {
                        val n = input.read(buf)
                        if (n < 0) break
                        out.write(buf, 0, n)
                        done += n
                        if (total > 0) {
                            val pct = (done * 100 / total).toInt()
                            if (pct != lastPct) { lastPct = pct; onProgress(pct) }
                        }
                    }
                    session.fsync(out)
                }
            }
        } finally {
            c.disconnect()
        }
    }
}

/** Receives the installer's status; shows the system "Update this app?" prompt. */
class InstallReceiver : BroadcastReceiver() {
    override fun onReceive(context: Context, intent: Intent) {
        when (intent.getIntExtra(PackageInstaller.EXTRA_STATUS, PackageInstaller.STATUS_FAILURE)) {
            PackageInstaller.STATUS_PENDING_USER_ACTION -> {
                @Suppress("DEPRECATION")
                val confirm = intent.getParcelableExtra<Intent>(Intent.EXTRA_INTENT) ?: return
                confirm.addFlags(Intent.FLAG_ACTIVITY_NEW_TASK)
                runCatching { context.startActivity(confirm) }
            }
            PackageInstaller.STATUS_SUCCESS -> Unit
            else -> {
                val msg = intent.getStringExtra(PackageInstaller.EXTRA_STATUS_MESSAGE) ?: "Install failed"
                Toast.makeText(context, "Update not installed: $msg", Toast.LENGTH_LONG).show()
            }
        }
    }
}
