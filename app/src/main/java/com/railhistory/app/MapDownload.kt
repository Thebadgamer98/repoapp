package com.railhistory.app

import android.app.Notification
import android.app.NotificationChannel
import android.app.NotificationManager
import android.app.PendingIntent
import android.content.BroadcastReceiver
import android.content.Context
import android.content.Intent
import android.content.pm.ServiceInfo
import android.net.ConnectivityManager
import android.net.NetworkCapabilities
import android.os.Build
import android.util.Log
import androidx.work.BackoffPolicy
import androidx.work.Constraints
import androidx.work.ExistingWorkPolicy
import androidx.work.ForegroundInfo
import androidx.work.NetworkType
import androidx.work.OneTimeWorkRequestBuilder
import androidx.work.OutOfQuotaPolicy
import androidx.work.WorkInfo
import androidx.work.WorkManager
import androidx.work.Worker
import androidx.work.WorkerParameters
import java.io.File
import java.util.concurrent.TimeUnit

/**
 * "Download all map data". Runs as WorkManager work, so it carries on with the app closed or swiped away and the
 * screen off, waits by itself for Wi-Fi/network, picks up again after a restart of the phone, and shows a
 * notification with progress and Pause / Cancel. Saved choices and the last known progress live in SharedPreferences.
 */
object MapDownload {
    const val TAG = "RHMapDl"
    const val WORK = "map-download-all"
    const val CHANNEL = "mapdl"
    const val NOTE_PROGRESS = 31
    const val NOTE_DONE = 32
    const val NOTE_PAUSED = 33
    /** Rough size shown in warnings; the real total comes from the tile list. */
    const val APPROX_MB = 229

    @Volatile var doneBytes = 0L
    @Volatile var totalBytes = 0L
    /** Last known WorkManager state of the download (null = nothing queued). Refreshed by [refresh]. */
    @Volatile var state: WorkInfo.State? = null

    private fun sp(c: Context) = c.applicationContext.getSharedPreferences("rh", Context.MODE_PRIVATE)
    /** True from Start until finished or cancelled; a paused download stays wanted so it can resume. */
    fun wanted(c: Context) = sp(c).getBoolean("mapdl_wanted", false)
    fun setWanted(c: Context, v: Boolean) = sp(c).edit().putBoolean("mapdl_wanted", v).apply()
    fun paused(c: Context) = sp(c).getBoolean("mapdl_paused", false)
    fun setPaused(c: Context, v: Boolean) = sp(c).edit().putBoolean("mapdl_paused", v).apply()
    fun wifiOnly(c: Context) = sp(c).getBoolean("mapdl_wifi", true)
    /** Changing this while a download is queued re-queues it with the matching network rule. */
    fun setWifiOnly(c: Context, v: Boolean) { sp(c).edit().putBoolean("mapdl_wifi", v).apply(); if (active(c)) enqueue(c, replace = true) }
    fun active(c: Context) = wanted(c) && !paused(c)

    /** Remembered between launches so the screen shows real numbers even before the worker has run again. */
    fun restoreProgress(c: Context) {
        if (totalBytes == 0L) { totalBytes = sp(c).getLong("mapdl_total", 0L); doneBytes = sp(c).getLong("mapdl_done", 0L) }
    }
    internal fun saveProgress(c: Context) { sp(c).edit().putLong("mapdl_total", totalBytes).putLong("mapdl_done", doneBytes).apply() }

    fun start(c: Context) { setWanted(c, true); setPaused(c, false); enqueue(c, replace = true) }
    fun pause(c: Context) {
        setPaused(c, true)
        WorkManager.getInstance(c.applicationContext).cancelUniqueWork(WORK)
        state = WorkInfo.State.CANCELLED
        val nm = c.getSystemService(NotificationManager::class.java); nm.cancel(NOTE_PROGRESS)
        runCatching { nm.notify(NOTE_PAUSED, MapDownloadWorker.notification(c, "Paused. ${mb(doneBytes)} of ${mb(totalBytes)} MB", paused = true)) }
    }
    fun cancel(c: Context) {
        setWanted(c, false); setPaused(c, false)
        WorkManager.getInstance(c.applicationContext).cancelUniqueWork(WORK)
        state = null
        val nm = c.getSystemService(NotificationManager::class.java); nm.cancel(NOTE_PROGRESS); nm.cancel(NOTE_PAUSED)
        // Keep finished tiles; drop half-written ones. Done off the main thread in case a read is still closing.
        Thread { MapTiles.dir(c).listFiles()?.filter { it.name.endsWith(".part") && it.name.startsWith("t_") }?.forEach { it.delete() } }.start()
        MapTiles.say("Map download cancelled", 3000)
    }
    /** Called when the app opens: makes sure an interrupted download is queued again (does nothing if it already is). */
    fun resumeIfNeeded(c: Context) { if (active(c)) enqueue(c, replace = false) }

    fun mb(b: Long) = String.format(java.util.Locale.US, "%.0f", b / 1048576.0)

    private fun enqueue(c: Context, replace: Boolean) {
        val app = c.applicationContext
        // Wi-Fi only: WorkManager itself holds the job until an unmetered network exists, and re-runs it when one returns.
        val net = if (wifiOnly(app)) NetworkType.UNMETERED else NetworkType.CONNECTED
        val req = OneTimeWorkRequestBuilder<MapDownloadWorker>()
            .setConstraints(Constraints.Builder().setRequiredNetworkType(net).build())
            // Expedited so Android lets it show a foreground notification and start promptly even from the background.
            .setExpedited(OutOfQuotaPolicy.RUN_AS_NON_EXPEDITED_WORK_REQUEST)
            .setBackoffCriteria(BackoffPolicy.LINEAR, 15, TimeUnit.SECONDS)
            .build()
        WorkManager.getInstance(app).enqueueUniqueWork(WORK, if (replace) ExistingWorkPolicy.REPLACE else ExistingWorkPolicy.KEEP, req)
        state = WorkInfo.State.ENQUEUED
        app.getSystemService(NotificationManager::class.java).cancel(NOTE_PAUSED)
        Log.i(TAG, "queued (wifiOnly=${wifiOnly(app)}, replace=$replace)")
    }

    /** Asks WorkManager what the download is doing; the answer lands in [state] a moment later. Safe on the main thread. */
    fun refresh(c: Context) {
        val f = WorkManager.getInstance(c.applicationContext).getWorkInfosForUniqueWork(WORK)
        f.addListener({ runCatching { state = f.get().firstOrNull { !it.state.isFinished }?.state ?: f.get().lastOrNull()?.state } }, { it.run() })
    }

    /** Plain-words reason the download is not moving right now, or null when it is (or nothing is wanted). */
    fun waiting(c: Context): String? {
        if (!active(c)) return null
        if (state == WorkInfo.State.RUNNING) return null
        if (!online(c)) return "Waiting for a connection…"
        if (wifiOnly(c) && !unmetered(c)) return "Waiting for Wi-Fi… (turn off Wi-Fi only to use mobile data)"
        return "Starting…"
    }

    fun unmetered(c: Context): Boolean {
        val cm = c.getSystemService(Context.CONNECTIVITY_SERVICE) as ConnectivityManager
        val caps = cm.getNetworkCapabilities(cm.activeNetwork) ?: return false
        return caps.hasCapability(NetworkCapabilities.NET_CAPABILITY_NOT_METERED)
    }
    fun online(c: Context): Boolean {
        val cm = c.getSystemService(Context.CONNECTIVITY_SERVICE) as ConnectivityManager
        return cm.getNetworkCapabilities(cm.activeNetwork)?.hasCapability(NetworkCapabilities.NET_CAPABILITY_INTERNET) == true
    }
}

/** Buttons on the download notification. */
class MapDownloadReceiver : BroadcastReceiver() {
    override fun onReceive(c: Context, i: Intent) {
        when (i.action) {
            "pause" -> MapDownload.pause(c)
            "resume" -> MapDownload.start(c)
            "cancel" -> MapDownload.cancel(c)
        }
    }
}

/** Downloads every world map tile in turn, skipping the ones already on the phone. */
class MapDownloadWorker(private val ctx: Context, params: WorkerParameters) : Worker(ctx, params) {
    @Volatile private var halted = false
    private var lastNote = 0L
    private var lastLog = 0L
    private var lastSave = 0L

    companion object {
        fun notification(c: Context, text: String, done: Long = MapDownload.doneBytes, total: Long = MapDownload.totalBytes, paused: Boolean = false): Notification {
            val nm = c.getSystemService(NotificationManager::class.java)
            if (Build.VERSION.SDK_INT >= 26) nm.createNotificationChannel(NotificationChannel(MapDownload.CHANNEL, "Map data download", NotificationManager.IMPORTANCE_LOW))
            fun pi(a: String, code: Int) = PendingIntent.getBroadcast(c, code, Intent(c, MapDownloadReceiver::class.java).setAction(a), PendingIntent.FLAG_IMMUTABLE or PendingIntent.FLAG_UPDATE_CURRENT)
            val open = PendingIntent.getActivity(c, 0, Intent(c, SettingsActivity::class.java), PendingIntent.FLAG_IMMUTABLE)
            val b = (if (Build.VERSION.SDK_INT >= 26) Notification.Builder(c, MapDownload.CHANNEL) else @Suppress("DEPRECATION") Notification.Builder(c))
                .setSmallIcon(if (paused) android.R.drawable.ic_media_pause else android.R.drawable.stat_sys_download)
                .setContentTitle("Railway History map data").setContentText(text)
                .setContentIntent(open).setOnlyAlertOnce(true).setOngoing(!paused)
            if (total > 0 && !paused) b.setProgress(1000, (done * 1000 / total).toInt().coerceIn(0, 1000), false)
            if (paused) b.addAction(Notification.Action.Builder(null, "Resume", pi("resume", 1)).build())
            else b.addAction(Notification.Action.Builder(null, "Pause", pi("pause", 2)).build())
            b.addAction(Notification.Action.Builder(null, "Cancel", pi("cancel", 3)).build())
            return b.build()
        }
    }

    private fun info(text: String): ForegroundInfo {
        val n = notification(ctx, text)
        return if (Build.VERSION.SDK_INT >= 29) ForegroundInfo(MapDownload.NOTE_PROGRESS, n, ServiceInfo.FOREGROUND_SERVICE_TYPE_DATA_SYNC) else ForegroundInfo(MapDownload.NOTE_PROGRESS, n)
    }
    /** Used by WorkManager for expedited work on Android 11 and older. */
    override fun getForegroundInfo(): ForegroundInfo = info("Starting…")

    override fun onStopped() { halted = true }

    private fun note(text: String) {
        val now = System.currentTimeMillis()
        if (halted || now - lastNote < 800) return
        lastNote = now
        if (!MapDownload.wanted(ctx) || MapDownload.paused(ctx)) return
        runCatching { ctx.getSystemService(NotificationManager::class.java).notify(MapDownload.NOTE_PROGRESS, notification(ctx, text)) }
        if (now - lastSave > 3000) { lastSave = now; MapDownload.saveProgress(ctx) }
        if (now - lastLog > 5000) { lastLog = now; Log.i(MapDownload.TAG, "progress ${MapDownload.mb(MapDownload.doneBytes)} of ${MapDownload.mb(MapDownload.totalBytes)} MB") }
    }

    override fun doWork(): Result {
        if (!MapDownload.active(ctx)) return Result.success()
        Log.i(MapDownload.TAG, "worker started (attempt $runAttemptCount)")
        // Show the notification and keep the process alive. Android 12+ refuses this when the job could not run as expedited; the
        // download then simply carries on as ordinary background work (WorkManager restarts it if the system stops it).
        runCatching { setForegroundAsync(info("Starting…")).get() }.onFailure { Log.w(MapDownload.TAG, "no foreground notification: $it") }
        return try { run() } catch (e: InterruptedException) { Result.retry() } catch (e: Exception) {
            Log.w(MapDownload.TAG, "download error: $e"); Result.retry()
        } finally { MapDownload.saveProgress(ctx) }
    }

    private fun run(): Result {
        val dir = MapTiles.dir(ctx)
        val index = MapTiles.loadIndex(ctx)
        if (index == null) { Log.i(MapDownload.TAG, "no tile list yet; will retry"); return Result.retry() }
        val keys = index.keys.sorted()
        MapDownload.totalBytes = index.values.sum()
        fun have() = keys.filter { File(dir, "$it.bin").let { f -> f.exists() && f.length() == index[it] } }.sumOf { index[it] ?: 0L }
        MapDownload.doneBytes = have()
        val base = MapTiles.baseUrl(ctx)
        val testKbps = ctx.getSharedPreferences("rh", Context.MODE_PRIVATE).getInt("mapdl_test_kbps", 0)   // CI only
        var failures = 0
        for (k in keys) {
            if (halted) return Result.retry()
            val f = File(dir, "$k.bin"); if (f.exists() && f.length() == index[k]) continue else if (f.exists()) f.delete()   // rebuilt tile: fetch the new one
            val part = File(dir, "$k.part")
            val want = index[k] ?: 0L
            while (true) {
                if (halted) return Result.retry()
                if (!MapDownload.online(ctx)) { Log.i(MapDownload.TAG, "offline"); return Result.retry() }
                if (MapDownload.wifiOnly(ctx) && !MapDownload.unmetered(ctx)) { Log.i(MapDownload.TAG, "not on Wi-Fi"); return Result.retry() }
                if (want > 0 && part.exists() && part.length() == want) break
                val before = MapDownload.doneBytes - (if (part.exists()) part.length() else 0L)
                MapTiles.downloadResumable(base + "$k.bin", part, { halted }) { n ->
                    MapDownload.doneBytes = before + n
                    if (testKbps > 0) try { Thread.sleep(maxOf(1L, 64L * 1000 / testKbps)) } catch (e: InterruptedException) { halted = true }
                    note("${MapDownload.mb(MapDownload.doneBytes)} of ${MapDownload.mb(MapDownload.totalBytes)} MB")
                }
                if (halted) return Result.retry()
                val got = if (part.exists()) part.length() else 0L
                if (got != want) Log.w(MapDownload.TAG, "tile $k: have $got of $want bytes, going round again")
                if (want > 0 && got == want || want <= 0 && got > 0) break      // complete (a cut-off connection leaves a shorter file; go round again and continue it)
                if (want > 0 && got > want) part.delete()                         // wrong file: start the tile over
                if (++failures >= 6) { Log.i(MapDownload.TAG, "too many failures; backing off"); return Result.retry() }
                try { Thread.sleep(3000) } catch (e: InterruptedException) { return Result.retry() }
            }
            failures = 0
            if (!part.renameTo(f)) { part.copyTo(f, true); part.delete() }
            MapDownload.doneBytes = have()
        }
        MapDownload.setWanted(ctx, false)
        MapDownload.saveProgress(ctx)
        MapTiles.say("All map data downloaded", 8000)
        Log.i(MapDownload.TAG, "finished: ${MapDownload.mb(MapDownload.totalBytes)} MB")
        val nm = ctx.getSystemService(NotificationManager::class.java)
        nm.cancel(MapDownload.NOTE_PROGRESS)
        nm.notify(MapDownload.NOTE_DONE, (if (Build.VERSION.SDK_INT >= 26) Notification.Builder(ctx, MapDownload.CHANNEL) else @Suppress("DEPRECATION") Notification.Builder(ctx))
            .setSmallIcon(android.R.drawable.stat_sys_download_done).setContentTitle("Railway History map data")
            .setContentText("All map data downloaded (${MapDownload.mb(MapDownload.totalBytes)} MB). The detailed map now works offline everywhere.").build())
        return Result.success()
    }
}
