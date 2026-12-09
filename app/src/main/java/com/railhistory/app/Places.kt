package com.railhistory.app

import android.content.Context
import org.json.JSONObject
import java.util.Locale
import kotlin.math.PI
import kotlin.math.atan2
import kotlin.math.cos
import kotlin.math.ln
import kotlin.math.sin
import kotlin.math.sqrt
import kotlin.math.tan

/** Web Mercator, normalised so the whole world is 0..1 in both directions. */
fun mercX(lon: Double) = (lon + 180.0) / 360.0
fun mercY(lat: Double): Double {
    val l = lat.coerceIn(-85.0, 85.0) * PI / 180.0
    return 0.5 - ln(tan(PI / 4 + l / 2)) / (2 * PI)
}

/** Inverse of [mercY]: latitude in degrees. */
fun unmercY(y: Double): Double = Math.toDegrees(2 * kotlin.math.atan(kotlin.math.exp(PI * (1 - 2 * y))) - PI / 2)

fun distanceKm(lat1: Double, lon1: Double, lat2: Double, lon2: Double): Double {
    val r = 6371.0
    val p1 = lat1 * PI / 180; val p2 = lat2 * PI / 180
    val dp = (lat2 - lat1) * PI / 180; val dl = (lon2 - lon1) * PI / 180
    val a = sin(dp / 2) * sin(dp / 2) + cos(p1) * cos(p2) * sin(dl / 2) * sin(dl / 2)
    return 2 * r * atan2(sqrt(a), sqrt(1 - a))
}

/** "0.08 mi" or "12 km", following the phone's region. */
fun formatDistance(km: Double): String {
    val miles = Locale.getDefault().country in setOf("US", "GB", "LR", "MM")
    val v = if (miles) km * 0.621371 else km
    val unit = if (miles) "mi" else "km"
    return when {
        v < 0.1 -> "%.2f %s".format(v, unit)
        v < 10 -> "%.1f %s".format(v, unit)
        else -> "%,d %s".format(v.toLong(), unit)
    }
}

/** Articles that have a place on the map. */
fun spatial(ctx: Context): List<Article> = Catalog.load(ctx).filter { it.lat != null && it.lon != null }

/**
 * The offline basemap (assets/basemap.json, built by tools/basemap.py from Natural Earth):
 * land, lakes, country borders and US/Canada/UK/Cuba/Jamaica state lines, projected once to world coordinates.
 */
object Basemap {
    class Shapes(val rings: Array<FloatArray>, val boxes: Array<FloatArray>)

    @Volatile var land: Shapes? = null
    @Volatile var lakes: Shapes? = null
    @Volatile var borders: Shapes? = null
    @Volatile var states: Shapes? = null
    private var loading = false

    val ready get() = land != null

    @Synchronized
    fun load(ctx: Context, done: () -> Unit) {
        if (ready) { done(); return }
        if (loading) return
        loading = true
        val app = ctx.applicationContext
        Thread {
            runCatching {
                val o = JSONObject(app.assets.open("basemap.json").bufferedReader().use { it.readText() })
                lakes = shapes(o, "lakes", false)
                borders = shapes(o, "borders", false)
                states = shapes(o, "states", false)
                land = shapes(o, "land", true)
            }
            loading = false
            android.os.Handler(android.os.Looper.getMainLooper()).post(done)
        }.start()
    }

    private fun shapes(o: JSONObject, key: String, dropPolar: Boolean): Shapes {
        val arr = o.getJSONArray(key)
        val rings = ArrayList<FloatArray>(arr.length())
        val boxes = ArrayList<FloatArray>(arr.length())
        for (i in 0 until arr.length()) {
            val r = arr.getJSONArray(i)
            val n = r.length() / 2
            val f = FloatArray(n * 2)
            var x0 = 2f; var y0 = 2f; var x1 = -1f; var y1 = -1f
            var minLat = 99.0
            for (j in 0 until n) {
                val lon = r.getInt(j * 2) / 100.0
                val lat = r.getInt(j * 2 + 1) / 100.0
                if (lat < minLat) minLat = lat
                val x = mercX(lon).toFloat(); val y = mercY(lat).toFloat()
                f[j * 2] = x; f[j * 2 + 1] = y
                if (x < x0) x0 = x; if (x > x1) x1 = x; if (y < y0) y0 = y; if (y > y1) y1 = y
            }
            if (dropPolar && minLat < -60) continue   // Antarctica is not part of this story
            rings.add(f); boxes.add(floatArrayOf(x0, y0, x1, y1))
        }
        return Shapes(rings.toTypedArray(), boxes.toTypedArray())
    }
}
