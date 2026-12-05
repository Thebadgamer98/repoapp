package com.railhistory.app

import android.content.Context
import android.graphics.Canvas
import android.graphics.Paint
import android.graphics.RectF
import android.util.AttributeSet
import android.view.View

/** A handful of small bars (articles read per week); the last bar is the current week. */
class BarChartView @JvmOverloads constructor(ctx: Context, attrs: AttributeSet? = null) : View(ctx, attrs) {
    private val paint = Paint(Paint.ANTI_ALIAS_FLAG)
    var values: List<Int> = emptyList()
        set(v) { field = v; invalidate() }

    override fun onDraw(c: Canvas) {
        if (values.isEmpty()) return
        val dp = resources.displayMetrics.density
        val max = maxOf(1, values.maxOrNull() ?: 1)
        val n = values.size
        val gap = 6 * dp
        val w = minOf(18 * dp, (width - gap * (n - 1)) / n)
        for (i in 0 until n) {
            val h = maxOf(3 * dp, (height - 2 * dp) * values[i] / max)
            val left = width - (n - i) * w - (n - 1 - i) * gap
            paint.color = context.getColor(if (values[i] > 0) R.color.accent else R.color.rule)
            c.drawRoundRect(RectF(left, height - h, left + w, height.toFloat()), 3 * dp, 3 * dp, paint)
        }
    }
}
