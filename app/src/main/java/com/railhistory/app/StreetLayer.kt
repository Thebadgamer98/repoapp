package com.railhistory.app

import android.content.Context
import java.nio.ByteBuffer
import java.util.zip.InflaterInputStream

/**
 * Street-level test layer for one area (assets/streets-sf.bin, built by tools/streets.py from Overture Maps data):
 * water, parks, three road tiers and rail, as polylines stored as float offsets from an origin in world coordinates.
 */
class StreetLayer(val ox: Double, val oy: Double, val layers: List<Layer>, val west: Double, val east: Double, val north: Double, val south: Double) {
    class Layer(val pts: FloatArray, val starts: IntArray, val boxes: FloatArray)  // boxes: minx,miny,maxx,maxy per feature (offsets)

    companion object {
        const val WATER = 0; const val PARK = 1; const val MAJOR = 2; const val MID = 3; const val MINOR = 4; const val RAIL = 5
        @Volatile var cached: StreetLayer? = null

        fun load(ctx: Context, done: (StreetLayer?) -> Unit) {
            cached?.let { done(it); return }
            val app = ctx.applicationContext
            val h = android.os.Handler(android.os.Looper.getMainLooper())
            Thread {
                val r = runCatching { parse(app) }.getOrNull()
                cached = r
                h.post { done(r) }
            }.start()
        }

        private fun parse(ctx: Context): StreetLayer {
            val raw = InflaterInputStream(ctx.assets.open("streets-sf.bin")).use { it.readBytes() }
            val bb = ByteBuffer.wrap(raw)
            val lon0 = bb.int / 1e5; val lat0 = bb.int / 1e5
            val ox = mercX(lon0); val oy = mercY(lat0)
            var i = 8
            fun vi(): Int { var n = 0; var sh = 0; while (true) { val b = raw[i++].toInt() and 0xFF; n = n or ((b and 0x7F) shl sh); sh += 7; if (b < 0x80) return n } }
            fun zi(): Int { val n = vi(); return (n ushr 1) xor -(n and 1) }
            val layers = ArrayList<Layer>()
            var minLon = 180.0; var maxLon = -180.0; var minLat = 90.0; var maxLat = -90.0
            repeat(6) {
                val n = vi()
                val tmp = ArrayList<Float>()
                val starts = IntArray(n + 1)
                val boxes = FloatArray(n * 4)
                for (f in 0 until n) {
                    starts[f] = tmp.size
                    val c = vi()
                    var qx = Math.round(lon0 * 1e5); var qy = Math.round(lat0 * 1e5)
                    var bx0 = Float.MAX_VALUE; var by0 = Float.MAX_VALUE; var bx1 = -Float.MAX_VALUE; var by1 = -Float.MAX_VALUE
                    repeat(c) {
                        qx += zi(); qy += zi()
                        val lon = qx / 1e5; val lat = qy / 1e5
                        val x = (mercX(lon) - ox).toFloat(); val y = (mercY(lat) - oy).toFloat()
                        tmp.add(x); tmp.add(y)
                        if (x < bx0) bx0 = x; if (x > bx1) bx1 = x; if (y < by0) by0 = y; if (y > by1) by1 = y
                        if (lon < minLon) minLon = lon; if (lon > maxLon) maxLon = lon
                        if (lat < minLat) minLat = lat; if (lat > maxLat) maxLat = lat
                    }
                    boxes[f * 4] = bx0; boxes[f * 4 + 1] = by0; boxes[f * 4 + 2] = bx1; boxes[f * 4 + 3] = by1
                }
                starts[n] = tmp.size
                layers.add(Layer(tmp.toFloatArray(), starts, boxes))
            }
            return StreetLayer(ox, oy, layers, mercX(minLon), mercX(maxLon), mercY(maxLat), mercY(minLat))
        }
    }
}
