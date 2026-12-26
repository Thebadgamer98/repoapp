package com.railhistory.app

import android.app.Notification
import android.app.NotificationChannel
import android.app.NotificationManager
import android.app.PendingIntent
import android.content.Context
import android.content.Intent
import android.content.pm.ServiceInfo
import android.os.Build
import android.util.Log
import androidx.work.BackoffPolicy
import androidx.work.Constraints
import androidx.work.ExistingWorkPolicy
import androidx.work.ForegroundInfo
import androidx.work.NetworkType
import androidx.work.OneTimeWorkRequestBuilder
import androidx.work.WorkManager
import androidx.work.Worker
import androidx.work.WorkerParameters
import androidx.work.workDataOf
import org.json.JSONObject
import java.io.IOException
import java.net.HttpURLConnection
import java.net.URL
import java.util.UUID
import java.util.concurrent.ConcurrentHashMap
import java.util.concurrent.TimeUnit

/** What one episode is doing. Kept in preferences, so it survives the app being closed. */
object PodcastJobs {
    const val TAG = "RHPodcast"
    const val WRITING = "writing"; const val VOICING = "voicing"; const val FAILED = "failed"
    private const val RAW = "https://raw.githubusercontent.com/Thebadgamer98/repoapp/refs/heads/claude/podcast-scripts/podcasts"
    /** After this long without a script, the wait is given up. */
    const val GIVE_UP_MS = 90 * 60_000L

    /** Live (percent, text) while voicing. */
    val live = ConcurrentHashMap<String, Pair<Int, String>>()

    fun prefs(c: Context) = c.applicationContext.getSharedPreferences("podcast", Context.MODE_PRIVATE)
    fun state(c: Context, id: String): String? = prefs(c).getString("state_$id", null)
    fun busy(c: Context, id: String) = state(c, id).let { it == WRITING || it == VOICING }
    fun error(c: Context, id: String): String = prefs(c).getString("error_$id", "") ?: ""
    fun session(c: Context, id: String): String? = prefs(c).getString("session_$id", null)
    fun title(c: Context, id: String): String = prefs(c).getString("title_$id", null) ?: Catalog.byId(c, id)?.title ?: id
    /** Everything that is in progress or failed. */
    fun open(c: Context): List<String> = prefs(c).all.keys.filter { it.startsWith("state_") }.map { it.removePrefix("state_") }.sorted()

    fun setState(c: Context, id: String, s: String?, error: String = "") {
        prefs(c).edit().apply { if (s == null) remove("state_$id") else putString("state_$id", s); putString("error_$id", error) }.apply()
        if (s != VOICING) live.remove(id)
    }

    /** Asks the Claude routine for a script (network, call off the main thread). The worker then waits for it and voices it. */
    fun request(c: Context, id: String, title: String, minutes: Int, style: String, focus: String) {
        val rid = Secrets.get(c, "routineId") ?: throw IOException("Add the Claude routine under Setup first.")
        val tok = Secrets.get(c, "routineToken") ?: throw IOException("Add the Claude routine under Setup first.")
        val code = UUID.randomUUID().toString().take(8)
        val article = if (Catalog.byId(c, id) != null) "app/src/main/assets/articles/$id.html" else "none"
        fun line(s: String) = s.replace(Regex("\\s+"), " ").trim()
        val text = "PODCAST REQUEST\nrequest: $code\nid: $id\ntitle: ${line(title)}\narticle: $article\nminutes: $minutes\nstyle: $style\nfocus: ${line(focus).ifEmpty { "none" }}\n"
        val h = URL("https://api.anthropic.com/v1/claude_code/routines/$rid/fire").openConnection() as HttpURLConnection
        val session = try {
            h.requestMethod = "POST"; h.doOutput = true; h.connectTimeout = 15000; h.readTimeout = 60000
            h.setRequestProperty("Authorization", "Bearer $tok"); h.setRequestProperty("anthropic-version", "2023-06-01")
            h.setRequestProperty("anthropic-beta", "experimental-cc-routine-2026-04-01"); h.setRequestProperty("Content-Type", "application/json")
            h.outputStream.use { it.write(JSONObject().put("text", text).toString().toByteArray()) }
            val status = h.responseCode
            val b = (if (status in 200..299) h.inputStream else h.errorStream)?.bufferedReader()?.use { it.readText() } ?: ""
            if (status !in 200..299) throw IOException(when (status) {
                401 -> "Claude refused the routine token. Generate a new one and save it under Setup."
                404 -> "Claude could not find that routine. Check the address under Setup."
                429 -> "Claude's hourly limit for this routine is reached. Try again later."
                else -> "Claude answered HTTP $status: ${b.take(200)}"
            })
            JSONObject(b).optString("claude_code_session_url")
        } finally { h.disconnect() }
        prefs(c).edit().putString("title_$id", title).putString("req_$id", code).putLong("sent_$id", System.currentTimeMillis()).putString("session_$id", session).apply()
        setState(c, id, WRITING); enqueue(c, id)
    }

    /** Voices the script already saved for [id]. */
    fun voice(c: Context, id: String, title: String) {
        prefs(c).edit().putString("title_$id", title).remove("req_$id").apply()
        setState(c, id, VOICING); enqueue(c, id)
    }

    fun enqueue(c: Context, id: String) {
        val w = OneTimeWorkRequestBuilder<PodcastWorker>().setInputData(workDataOf("id" to id))
            .setConstraints(Constraints.Builder().setRequiredNetworkType(NetworkType.CONNECTED).build())
            .setBackoffCriteria(BackoffPolicy.LINEAR, 30, TimeUnit.SECONDS).build()
        WorkManager.getInstance(c.applicationContext).enqueueUniqueWork("podcast-$id", ExistingWorkPolicy.REPLACE, w)
    }

    fun cancel(c: Context, id: String) {
        WorkManager.getInstance(c.applicationContext).cancelUniqueWork("podcast-$id")
        prefs(c).edit().remove("req_$id").apply(); setState(c, id, null)
    }

    /** The script the routine saved for the current request, or null if it is not there yet. */
    fun fetchScript(c: Context, id: String): PScript? {
        val code = prefs(c).getString("req_$id", null) ?: return null
        val h = URL("$RAW/$id.json?t=${System.currentTimeMillis()}").openConnection() as HttpURLConnection
        try {
            h.connectTimeout = 15000; h.readTimeout = 20000; h.useCaches = false
            if (h.responseCode != 200) return null
            val s = Podcast.parseScript(h.inputStream.bufferedReader().use { it.readText() })
            return s.takeIf { it.request == code }
        } finally { h.disconnect() }
    }
}

/** Waits for the script (rechecking with growing gaps), then voices it. Carries on with the app closed. */
class PodcastWorker(private val ctx: Context, params: WorkerParameters) : Worker(ctx, params) {
    private val id = params.inputData.getString("id") ?: ""
    private val noteId = 5000 + (id.hashCode() and 0xffff)

    private fun note(text: String, percent: Int, done: Boolean): Notification {
        ctx.getSystemService(NotificationManager::class.java).createNotificationChannel(NotificationChannel("podcast", "Podcast episodes", NotificationManager.IMPORTANCE_LOW))
        val open = PendingIntent.getActivity(ctx, noteId, PodcastActivity.intent(ctx, id).addFlags(Intent.FLAG_ACTIVITY_NEW_TASK), PendingIntent.FLAG_IMMUTABLE or PendingIntent.FLAG_UPDATE_CURRENT)
        val b = Notification.Builder(ctx, "podcast").setSmallIcon(R.drawable.ic_stat_listen).setContentTitle(PodcastJobs.title(ctx, id)).setContentText(text)
            .setContentIntent(open).setOnlyAlertOnce(!done).setOngoing(!done).setAutoCancel(done)
        if (!done) b.setProgress(100, percent, false)
        return b.build()
    }
    private fun show(text: String, percent: Int = 0, done: Boolean = false) {
        runCatching { ctx.getSystemService(NotificationManager::class.java).notify(noteId + if (done) 100_000 else 0, note(text, percent, done)) }
    }

    private fun fail(m: String): Result { PodcastJobs.setState(ctx, id, PodcastJobs.FAILED, m); show(m, done = true); return Result.failure() }

    override fun doWork(): Result {
        if (!PodcastJobs.busy(ctx, id)) return Result.success()
        if (PodcastJobs.prefs(ctx).contains("req_$id")) {
            val s = try { PodcastJobs.fetchScript(ctx, id) } catch (e: Exception) { Log.w(PodcastJobs.TAG, "script check: $e"); null }
            if (isStopped) return Result.retry()
            if (s == null) {
                val sent = PodcastJobs.prefs(ctx).getLong("sent_$id", 0)
                if (System.currentTimeMillis() - sent > PodcastJobs.GIVE_UP_MS) return fail("No script arrived. Open the Claude session to see why.")
                return Result.retry()
            }
            Podcast.saveScript(ctx, id, s)
            PodcastJobs.prefs(ctx).edit().remove("req_$id").apply(); PodcastJobs.setState(ctx, id, PodcastJobs.VOICING)
        }
        val script = Podcast.loadScript(ctx, id) ?: return fail("The script could not be read.")
        // Android 12+ can refuse this from the background; the work then runs as ordinary background work and resumes from its cache.
        runCatching {
            val n = note("Voicing the script…", 0, false)
            setForegroundAsync(if (Build.VERSION.SDK_INT >= 29) ForegroundInfo(noteId, n, ServiceInfo.FOREGROUND_SERVICE_TYPE_DATA_SYNC) else ForegroundInfo(noteId, n)).get()
        }.onFailure { Log.w(PodcastJobs.TAG, "no foreground: $it") }
        val p = PodcastJobs.prefs(ctx)
        return try {
            PodcastRender.render(ctx, id, script.title ?: PodcastJobs.title(ctx, id), script,
                Podcast.PREFIX + p.getString("voiceE", Podcast.DEFAULT_E), Podcast.PREFIX + p.getString("voiceG", Podcast.DEFAULT_G),
                { done, total, text -> val pc = done * 100 / maxOf(total, 1); PodcastJobs.live[id] = pc to text; if (!isStopped) show(text, pc) }, { isStopped })
            PodcastJobs.setState(ctx, id, null); show("Your podcast is ready. Tap to play.", done = true)
            Result.success()
        } catch (e: PodcastRender.Fatal) { fail(e.message ?: "Google refused the request.") }
        catch (e: Exception) {
            Log.w(PodcastJobs.TAG, "voicing stopped: $e")
            if (isStopped) Result.retry() else if (runAttemptCount > 30) fail("Voicing failed: ${e.message}")
            else { PodcastJobs.live[id] = 0 to "Paused (${e.message}). Trying again shortly."; Result.retry() }
        } finally { ctx.getSystemService(NotificationManager::class.java).cancel(noteId) }
    }
}
