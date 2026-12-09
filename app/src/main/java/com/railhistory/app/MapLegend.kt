package com.railhistory.app

import android.content.Context
import android.graphics.Canvas
import android.graphics.DashPathEffect
import android.graphics.Paint
import android.graphics.Typeface
import android.view.View

/** One line of the map legend: a swatch drawn with the renderer's real colours, plus its explanation. */
class LegendRow(val kind: Int, val c1: Int, val c2: Int, val title: String, val note: String = "") {
    companion object { const val HEAD = 0; const val FILL = 1; const val LINE = 2; const val CASED = 3; const val DASH = 4; const val PIN = 5; const val CLUSTER = 6; const val DOT = 7; const val ME = 8 }
}

/** Draws the legend rows one under another; the swatch colours come from PlacesMapView.legend(), so they match the map exactly. */
class MapLegendView(ctx: Context, private val rows: List<LegendRow>, private val ink: Int, private val muted: Int, private val rule: Int) : View(ctx) {
    private val dp = resources.displayMetrics.density
    private val p = Paint(Paint.ANTI_ALIAS_FLAG)
    private val rowH get() = 34 * dp
    private val headH get() = 30 * dp

    override fun onMeasure(w: Int, h: Int) {
        var t = 4 * dp
        for (r in rows) t += if (r.kind == LegendRow.HEAD) headH else rowH
        setMeasuredDimension(MeasureSpec.getSize(w).coerceAtMost((300 * dp).toInt()).let { if (MeasureSpec.getMode(w) == MeasureSpec.UNSPECIFIED) (280 * dp).toInt() else it }, (t + 4 * dp).toInt())
    }

    override fun onDraw(c: Canvas) {
        var y = 4 * dp
        val sx = 8 * dp; val sw = 40 * dp; val tx = sx + sw + 10 * dp
        for (r in rows) {
            if (r.kind == LegendRow.HEAD) {
                p.reset(); p.isAntiAlias = true; p.color = muted; p.textSize = 11 * dp; p.typeface = Typeface.DEFAULT_BOLD; p.letterSpacing = 0.08f
                c.drawText(r.title.uppercase(), sx, y + 20 * dp, p); y += headH; continue
            }
            val cy = y + rowH / 2
            p.reset(); p.isAntiAlias = true
            when (r.kind) {
                LegendRow.FILL -> { p.color = r.c1; p.style = Paint.Style.FILL; c.drawRoundRect(sx, cy - 10 * dp, sx + sw, cy + 10 * dp, 3 * dp, 3 * dp, p)
                    p.color = rule; p.style = Paint.Style.STROKE; p.strokeWidth = 1f * dp; c.drawRoundRect(sx, cy - 10 * dp, sx + sw, cy + 10 * dp, 3 * dp, 3 * dp, p) }
                LegendRow.LINE, LegendRow.CASED, LegendRow.DASH -> {
                    p.style = Paint.Style.STROKE; p.strokeCap = Paint.Cap.ROUND
                    if (r.kind == LegendRow.CASED) { p.color = r.c2; p.strokeWidth = 5.2f * dp; c.drawLine(sx + 3 * dp, cy, sx + sw - 3 * dp, cy, p); p.color = r.c1; p.strokeWidth = 3.4f * dp; c.drawLine(sx + 3 * dp, cy, sx + sw - 3 * dp, cy, p) }
                    else { p.color = r.c1; p.strokeWidth = (if (r.kind == LegendRow.DASH) 2.2f else 1.8f) * dp
                        if (r.kind == LegendRow.DASH) p.pathEffect = DashPathEffect(floatArrayOf(7 * dp, 4 * dp), 0f)
                        c.drawLine(sx + 3 * dp, cy, sx + sw - 3 * dp, cy, p) }
                }
                LegendRow.PIN -> { val x = sx + sw / 2; p.style = Paint.Style.FILL; p.color = 0xFF3A372F.toInt(); c.drawCircle(x, cy, 12 * dp, p); p.color = r.c2; c.drawCircle(x, cy, 10.5f * dp, p); p.color = 0xFF8C887D.toInt(); c.drawCircle(x, cy, 8 * dp, p) }
                LegendRow.CLUSTER -> { val x = sx + sw / 2; p.style = Paint.Style.FILL; p.color = r.c2; c.drawCircle(x, cy, 12 * dp, p); p.color = r.c1; c.drawCircle(x, cy, 10 * dp, p)
                    p.color = 0xFFFFFFFF.toInt(); p.textAlign = Paint.Align.CENTER; p.textSize = 12 * dp; p.typeface = Typeface.DEFAULT_BOLD; c.drawText("3", x, cy + 4.2f * dp, p) }
                LegendRow.DOT -> { val x = sx + sw / 2; p.style = Paint.Style.FILL; p.color = r.c2; c.drawCircle(x, cy, 6 * dp, p); p.color = r.c1; c.drawCircle(x, cy, 4.2f * dp, p) }
                LegendRow.ME -> { val x = sx + sw / 2; p.style = Paint.Style.FILL; p.color = 0x331A73E8; c.drawCircle(x, cy, 12 * dp, p); p.color = 0xFFFFFFFF.toInt(); c.drawCircle(x, cy, 7 * dp, p); p.color = 0xFF1A73E8.toInt(); c.drawCircle(x, cy, 5 * dp, p) }
            }
            p.reset(); p.isAntiAlias = true; p.color = ink; p.textSize = 13.5f * dp
            if (r.note.isEmpty()) c.drawText(r.title, tx, cy + 4.5f * dp, p)
            else { c.drawText(r.title, tx, cy - 1 * dp, p); p.color = muted; p.textSize = 11 * dp; c.drawText(r.note, tx, cy + 12 * dp, p) }
            y += rowH
        }
    }
}
