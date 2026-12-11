package com.railhistory.app

import android.content.Context
import android.view.MotionEvent
import android.view.VelocityTracker
import android.view.View
import android.view.ViewConfiguration
import android.widget.FrameLayout
import kotlin.math.abs

/**
 * A few full-width pages of which one is shown; swipe left or right to move between them (the next
 * page follows the finger). Only the current page takes part in layout, so the sheet is as tall as
 * the page being read. Vertical drags are left alone for the bottom sheet and the page's scroll view.
 */
class SwipePages(ctx: Context) : FrameLayout(ctx) {
    private val pages = ArrayList<View>()
    var index = 0; private set
    var onPage: (Int) -> Unit = {}
    private val slop = ViewConfiguration.get(ctx).scaledTouchSlop
    private val minFling = ViewConfiguration.get(ctx).scaledMinimumFlingVelocity * 4
    private var downX = 0f; private var downY = 0f
    private var dragging = false
    private var vt: VelocityTracker? = null
    private var neighbour: View? = null

    fun add(v: View) { pages.add(v); addView(v, LayoutParams(LayoutParams.MATCH_PARENT, LayoutParams.WRAP_CONTENT)); v.visibility = if (pages.size == 1) VISIBLE else GONE }
    val count get() = pages.size

    fun goTo(i: Int, animate: Boolean = true) {
        if (i !in pages.indices || i == index) return
        val from = pages[index]; val to = pages[i]
        val dir = if (i > index) 1 else -1
        if (!animate || width == 0) { from.visibility = GONE; to.visibility = VISIBLE; index = i; onPage(i); return }
        to.visibility = VISIBLE; to.translationX = dir * width.toFloat()
        from.animate().translationX(-dir * width.toFloat()).setDuration(180).start()
        to.animate().translationX(0f).setDuration(180).withEndAction { from.visibility = GONE; from.translationX = 0f; index = i; onPage(i) }.start()
    }

    override fun onInterceptTouchEvent(e: MotionEvent): Boolean {
        when (e.actionMasked) {
            MotionEvent.ACTION_DOWN -> { downX = e.x; downY = e.y; dragging = false; vt?.recycle(); vt = VelocityTracker.obtain(); vt?.addMovement(e) }
            MotionEvent.ACTION_MOVE -> {
                vt?.addMovement(e)
                val dx = e.x - downX; val dy = e.y - downY
                if (pages.size > 1 && abs(dx) > slop && abs(dx) > abs(dy) * 1.6f) {
                    // No page that way: let the touch through.
                    if ((dx > 0 && index == 0) || (dx < 0 && index == pages.size - 1)) return false
                    startDrag(dx); return true
                }
            }
        }
        return false
    }

    private var sawDrag = false
    private var wx = 0f; private var wy = 0f; private var wOn = false

    /**
     * Safety net fed with every touch of the dialog window: a clear horizontal flick over the sheet that the
     * drag above did not take (some child ate it) still moves to the neighbouring page.
     */
    fun windowTouch(e: MotionEvent) {
        when (e.actionMasked) {
            MotionEvent.ACTION_DOWN -> {
                val loc = IntArray(2); getLocationOnScreen(loc)
                wOn = e.rawY >= loc[1]; wx = e.rawX; wy = e.rawY; sawDrag = false
            }
            MotionEvent.ACTION_UP -> if (wOn && !sawDrag && pages.size > 1) {
                val dx = e.rawX - wx; val dy = e.rawY - wy
                if (abs(dx) > slop * 5 && abs(dx) > abs(dy) * 2f) goTo(if (dx < 0) index + 1 else index - 1)
                wOn = false
            }
        }
    }

    private fun startDrag(dx: Float) {
        dragging = true; sawDrag = true
        parent?.requestDisallowInterceptTouchEvent(true)
        neighbour = pages[if (dx < 0) index + 1 else index - 1].also { it.visibility = VISIBLE }
    }

    override fun onTouchEvent(e: MotionEvent): Boolean {
        vt?.addMovement(e)
        when (e.actionMasked) {
            MotionEvent.ACTION_MOVE -> if (dragging) {
                var dx = e.x - downX
                val n = neighbour ?: return true
                val next = pages.indexOf(n) > index
                if ((next && dx > 0) || (!next && dx < 0)) dx = 0f
                pages[index].translationX = dx
                n.translationX = dx + if (next) width.toFloat() else -width.toFloat()
                return true
            }
            MotionEvent.ACTION_UP, MotionEvent.ACTION_CANCEL -> if (dragging) {
                vt?.computeCurrentVelocity(1000)
                val vx = vt?.xVelocity ?: 0f
                val dx = e.x - downX
                val n = neighbour!!
                val ni = pages.indexOf(n)
                val go = e.actionMasked == MotionEvent.ACTION_UP && (abs(dx) > width / 3f || (abs(vx) > minFling && (vx < 0) == (ni > index)))
                val cur = pages[index]
                dragging = false; neighbour = null
                if (go) {
                    val dir = if (ni > index) 1 else -1
                    cur.animate().translationX(-dir * width.toFloat()).setDuration(160).start()
                    n.animate().translationX(0f).setDuration(160).withEndAction { cur.visibility = GONE; cur.translationX = 0f; index = ni; onPage(ni) }.start()
                } else {
                    val dir = if (ni > index) 1 else -1
                    cur.animate().translationX(0f).setDuration(160).start()
                    n.animate().translationX(dir * width.toFloat()).setDuration(160).withEndAction { n.visibility = GONE; n.translationX = 0f }.start()
                }
                vt?.recycle(); vt = null
                return true
            }
        }
        return dragging || super.onTouchEvent(e)
    }
}
