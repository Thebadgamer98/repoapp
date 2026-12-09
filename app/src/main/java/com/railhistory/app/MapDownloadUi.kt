package com.railhistory.app

import android.app.Activity
import android.app.AlertDialog
import android.content.Intent
import android.net.Uri
import android.os.Build
import android.os.PowerManager
import android.provider.Settings
import android.widget.CheckBox
import android.widget.LinearLayout
import android.widget.TextView

/** Dialogs shared by Settings and the Places map for "Download all map data". */
object MapDownloadUi {
    /** Warns about the size, offers the Wi-Fi-only choice, starts the download, then asks for the permissions that keep it alive. */
    fun confirmStart(a: Activity, done: () -> Unit = {}) {
        val pad = (20 * a.resources.displayMetrics.density).toInt()
        val wifi = CheckBox(a).apply { text = "Wi-Fi only (recommended)"; isChecked = MapDownload.wifiOnly(a); textSize = 15f }
        val box = LinearLayout(a).apply {
            orientation = LinearLayout.VERTICAL; setPadding(pad, pad / 2, pad, 0)
            addView(TextView(a).apply {
                text = "This downloads the detailed railway, road, river and town map for the whole world: about ${MapDownload.APPROX_MB} MB (less if you already have some areas).\n\n" +
                    "It keeps going when you close the app or turn the screen off, with a notification where you can pause or cancel. If the connection drops it waits and carries on."
                textSize = 15f
            })
            addView(wifi)
        }
        AlertDialog.Builder(a).setTitle("Download all map data?").setView(box)
            .setPositiveButton("Download ${MapDownload.APPROX_MB} MB") { _, _ ->
                MapDownload.setWifiOnly(a, wifi.isChecked)
                MapDownload.start(a)
                if (Build.VERSION.SDK_INT >= 33 && a.checkSelfPermission(android.Manifest.permission.POST_NOTIFICATIONS) != android.content.pm.PackageManager.PERMISSION_GRANTED)
                    a.requestPermissions(arrayOf(android.Manifest.permission.POST_NOTIFICATIONS), 5)
                else askBattery(a)
                done()
            }.setNegativeButton("Not now", null).show()
    }

    /** Asks (once) to be left out of battery saving so the download is not paused when the screen is off. */
    fun askBattery(a: Activity) {
        val pm = a.getSystemService(PowerManager::class.java)
        val sp = a.getSharedPreferences("rh", Activity.MODE_PRIVATE)
        if (pm.isIgnoringBatteryOptimizations(a.packageName) || sp.getBoolean("mapdl_battery_asked", false)) return
        sp.edit().putBoolean("mapdl_battery_asked", true).apply()
        AlertDialog.Builder(a).setTitle("Keep the download going?")
            .setMessage("Some phones stop background downloads to save battery, especially with the screen off. Allow Railway History to run in the background so the map download finishes.")
            .setPositiveButton("Allow") { _, _ ->
                runCatching { a.startActivity(Intent(Settings.ACTION_REQUEST_IGNORE_BATTERY_OPTIMIZATIONS, Uri.parse("package:" + a.packageName))) }
                    .onFailure { runCatching { a.startActivity(Intent(Settings.ACTION_IGNORE_BATTERY_OPTIMIZATION_SETTINGS)) } }
            }.setNegativeButton("Not now", null).show()
    }

    /** One-line state for buttons and banners: percentage, or why it is waiting. */
    fun summary(a: Activity): String {
        MapDownload.restoreProgress(a)
        val pct = if (MapDownload.totalBytes > 0) (MapDownload.doneBytes * 100 / MapDownload.totalBytes).toInt() else 0
        return when {
            MapDownload.wanted(a) && MapDownload.paused(a) -> "Map download paused at $pct%"
            MapDownload.wanted(a) -> MapDownload.waiting(a) ?: "Downloading map data… $pct% (${MapDownload.mb(MapDownload.doneBytes)} of ${MapDownload.mb(MapDownload.totalBytes)} MB)"
            else -> ""
        }
    }

    /** Opens the right dialog for the current state: start, or pause / resume / cancel. */
    fun open(a: Activity, done: () -> Unit = {}) {
        MapDownload.restoreProgress(a)
        if (!MapDownload.wanted(a)) { confirmStart(a, done); return }
        val b = AlertDialog.Builder(a).setTitle("Map data download").setMessage(summary(a) + "\n\nIt carries on when the app is closed. You can also use the buttons in its notification.")
        if (MapDownload.paused(a)) b.setPositiveButton("Resume") { _, _ -> MapDownload.start(a); done() }
        else b.setPositiveButton("Pause") { _, _ -> MapDownload.pause(a); done() }
        b.setNegativeButton("Cancel download") { _, _ -> MapDownload.cancel(a); done() }.setNeutralButton("Close", null).show()
    }
}
