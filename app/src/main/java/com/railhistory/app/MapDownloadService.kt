package com.railhistory.app

import android.app.Notification
import android.app.NotificationChannel
import android.app.NotificationManager
import android.app.PendingIntent
import android.app.Service
import android.content.Context
import android.content.Intent
import android.content.pm.ServiceInfo
import android.net.ConnectivityManager
import android.net.NetworkCapabilities
import android.os.Build
import android.os.IBinder
import android.util.Log
import java.io.File

/** Saved choices and live progress for "Download all map data". */
object MapDownload {
    @Volatile var doneBytes = 0L
    @Volatile var totalBytes = 0L
    @Volatile var running = false
    @Volatile var waiting: String? = null
    private fun sp(c: Context) = c.applicationContext.getSharedPreferences("rh", Context.MODE_PRIVATE)
    /** True from Start until finished or cancelled; a paused download stays wanted so it resumes. */
    fun wanted(c: Context) = sp(c).getBoolean("mapdl_wanted", false)
    fun setWanted(c: Context, v: Boolean) = sp(c).edit().putBoolean("mapdl_wanted", v).apply()
    fun paused(c: Context) = sp(c).getBoolean("mapdl_paused", false)
    fun setPaused(c: Context, v: Boolean) = sp(c).edit().putBoolean("mapdl_paused", v).apply()
    fun wifiOnly(c: Context) = sp(c).getBoolean("mapdl_wifi", true)
    fun setWifiOnly(c: Context, v: Boolean) = sp(c).edit().putBoolean("mapdl_wifi", v).apply()

    fun start(c: Context) { setWanted(c, true); setPaused(c, false); launch(c, MapDownloadService.START) }
    fun pause(c: Context) = launch(c, MapDownloadService.PAUSE)
    fun cancel(c: Context) = launch(c, MapDownloadService.CANCEL)
    /** Resumes an interrupted download when the app opens. */
    fun resumeIfNeeded(c: Context) { if (wanted(c) && !paused(c) && !running) launch(c, MapDownloadService.START) }
    private fun launch(c: Context, a: String) {
        val i = Intent(c.applicationContext, MapDownloadService::class.java).setAction(a)
        runCatching { if (Build.VERSION.SDK_INT >= 26) c.applicationContext.startForegroundService(i) else c.applicationContext.startService(i) }
            .onFailure { Log.w("RHMap", "cannot start download service: $it") }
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

/** Foreground service that downloads every world map tile in turn, skipping the ones already on the phone. */
class MapDownloadService : Service() {
    companion object { const val START = "start"; const val PAUSE = "pause"; const val CANCEL = "cancel"; private const val CHANNEL = "mapdl"; private const val ID = 31 }

    private var token = java.util.concurrent.atomic.AtomicBoolean(false)
    private var worker: Thread? = null
    private var lastNote = 0L

    override fun onBind(i: Intent?): IBinder? = null

    override fun onStartCommand(intent: Intent?, flags: Int, startId: Int): Int {
        val nm = getSystemService(NotificationManager::class.java)
        if (Build.VERSION.SDK_INT >= 26) nm.createNotificationChannel(NotificationChannel(CHANNEL, "Map data download", NotificationManager.IMPORTANCE_LOW))
        when (intent?.action) {
            PAUSE -> { MapDownload.setPaused(this, true); token.set(true); MapDownload.running = false; foreground(note("Paused", paused = true)); finishSoon(); return START_NOT_STICKY }
            CANCEL -> {
                MapDownload.setWanted(this, false); MapDownload.setPaused(this, false); token.set(true); MapDownload.running = false
                MapTiles.dir(this).listFiles()?.filter { it.name.endsWith(".part") }?.forEach { it.delete() }
                MapTiles.say("Map download cancelled", 3000)
                stopForegroundCompat(); stopSelf(); return START_NOT_STICKY
            }
        }
        // START, or a restart after the system killed the service (null intent): resume if still wanted.
        if (intent == null && (!MapDownload.wanted(this) || MapDownload.paused(this))) { stopSelf(); return START_NOT_STICKY }
        MapDownload.setWanted(this, true); MapDownload.setPaused(this, false)
        foreground(note("Starting…"))
        if (!MapDownload.running) { token = java.util.concurrent.atomic.AtomicBoolean(false); val t = token; val old = worker; worker = Thread { runCatching { old?.join() }; run(t) }.also { it.start() }; MapDownload.running = true }
        return START_STICKY
    }

    private fun finishSoon() { stopForegroundCompat(false); stopSelf() }
    private fun stopForegroundCompat(remove: Boolean = true) { if (Build.VERSION.SDK_INT >= 24) stopForeground(if (remove) STOP_FOREGROUND_REMOVE else STOP_FOREGROUND_DETACH) else stopForeground(remove) }


    private fun foreground(n: Notification) {
        if (Build.VERSION.SDK_INT >= 29) startForeground(ID, n, ServiceInfo.FOREGROUND_SERVICE_TYPE_DATA_SYNC) else startForeground(ID, n)
    }

    private fun note(text: String, done: Long = MapDownload.doneBytes, total: Long = MapDownload.totalBytes, paused: Boolean = false): Notification {
        fun pi(a: String, code: Int) = PendingIntent.getService(this, code, Intent(this, MapDownloadService::class.java).setAction(a), PendingIntent.FLAG_IMMUTABLE or PendingIntent.FLAG_UPDATE_CURRENT)
        val open = PendingIntent.getActivity(this, 0, Intent(this, SettingsActivity::class.java), PendingIntent.FLAG_IMMUTABLE)
        val b = (if (Build.VERSION.SDK_INT >= 26) Notification.Builder(this, CHANNEL) else @Suppress("DEPRECATION") Notification.Builder(this))
            .setSmallIcon(android.R.drawable.stat_sys_download).setContentTitle("Railway History map data").setContentText(text)
            .setContentIntent(open).setOnlyAlertOnce(true).setOngoing(!paused)
        if (total > 0 && !paused) b.setProgress(1000, (done * 1000 / total).toInt(), false)
        if (paused) b.addAction(Notification.Action.Builder(null, "Resume", pi(START, 1)).build()) else b.addAction(Notification.Action.Builder(null, "Pause", pi(PAUSE, 2)).build())
        b.addAction(Notification.Action.Builder(null, "Cancel", pi(CANCEL, 3)).build())
        return b.build()
    }

    private fun update(text: String) {
        val now = System.currentTimeMillis()
        if (now - lastNote < 800) return
        lastNote = now
        getSystemService(NotificationManager::class.java).notify(ID, note(text))
    }

    private fun mb(b: Long) = String.format(java.util.Locale.US, "%.0f", b / 1048576.0)

    private fun run(tok: java.util.concurrent.atomic.AtomicBoolean) {
        MapDownload.running = true
        try {
            val dir = MapTiles.dir(this)
            var idx = MapTiles.loadIndex(this)
            while (idx == null && !tok.get()) {
                MapDownload.waiting = "No connection"; update("Waiting for a connection…"); MapTiles.say("Map download waiting for a connection", 4000)
                Thread.sleep(10_000); idx = MapTiles.loadIndex(this)
            }
            val index = idx ?: return
            val keys = index.keys.sorted()
            MapDownload.totalBytes = index.values.sum()
            fun have() = keys.filter { File(dir, "$it.bin").let { f -> f.exists() && f.length() == index[it] } }.sumOf { index[it] ?: 0L }
            MapDownload.doneBytes = have()
            var failures = 0
            for (k in keys) {
                if (tok.get()) return
                val f = File(dir, "$k.bin"); if (f.exists() && f.length() == index[k]) continue else if (f.exists()) f.delete()   // rebuilt tile: fetch the new one
                val part = File(dir, "$k.part")
                var ok = false
                while (!ok && !tok.get()) {
                    // Wait for an allowed network.
                    while (!tok.get() && (!MapDownload.online(this) || (MapDownload.wifiOnly(this) && !MapDownload.unmetered(this)))) {
                        val why = if (!MapDownload.online(this)) "Waiting for a connection…" else "Waiting for Wi-Fi…"
                        MapDownload.waiting = why; update(why); MapTiles.say("Map download: " + why.lowercase(), 4000); Thread.sleep(5000)
                    }
                    MapDownload.waiting = null
                    if (tok.get()) return
                    val base = MapDownload.doneBytes - (if (part.exists()) part.length() else 0L)
                    ok = MapTiles.downloadResumable("https://github.com/Thebadgamer98/repoapp/releases/download/mapdata/$k.bin", part, { tok.get() }) { n ->
                        MapDownload.doneBytes = base + n
                        val txt = "${mb(MapDownload.doneBytes)} of ${mb(MapDownload.totalBytes)} MB"
                        update(txt); MapTiles.say("Downloading all map data… " + (MapDownload.doneBytes * 100 / MapDownload.totalBytes.coerceAtLeast(1)) + "%", 3000)
                    }
                    if (!ok && !tok.get()) { if (++failures >= 30) { fail("Map download keeps failing; tap to try again"); return }; Thread.sleep(5000) }
                }
                if (tok.get()) return
                if (!part.renameTo(f)) { part.copyTo(f, true); part.delete() }
                MapDownload.doneBytes = have()
            }
            MapDownload.setWanted(this, false)
            MapTiles.say("All map data downloaded", 8000)
            val nm = getSystemService(NotificationManager::class.java)
            stopForegroundCompat()
            nm.notify(ID + 1, (if (Build.VERSION.SDK_INT >= 26) Notification.Builder(this, CHANNEL) else @Suppress("DEPRECATION") Notification.Builder(this))
                .setSmallIcon(android.R.drawable.stat_sys_download_done).setContentTitle("Railway History map data").setContentText("All map data downloaded (${mb(MapDownload.totalBytes)} MB). The detailed map now works offline everywhere.").build())
        } catch (e: InterruptedException) {
        } catch (e: Exception) { Log.w("RHMap", "bulk download error: $e"); fail("Map download stopped: " + e.message) }
        finally { if (token === tok) { MapDownload.running = false; MapDownload.waiting = null; if (!tok.get()) stopSelf() } }
    }

    private fun fail(msg: String) {
        MapDownload.setPaused(this, true); MapTiles.say(msg, 10000)
        stopForegroundCompat(false)
        getSystemService(NotificationManager::class.java).notify(ID, note(msg, paused = true))
    }
}
