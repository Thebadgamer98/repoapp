package com.railhistory.app

import android.animation.ValueAnimator
import android.content.Context
import android.graphics.Bitmap
import android.graphics.BitmapShader
import android.graphics.Canvas
import android.graphics.DashPathEffect
import android.graphics.Paint
import android.graphics.Path
import android.graphics.Shader
import android.util.AttributeSet
import android.view.GestureDetector
import android.view.MotionEvent
import android.view.ScaleGestureDetector
import android.view.View
import android.view.animation.DecelerateInterpolator
import kotlin.math.abs
import kotlin.math.ceil
import kotlin.math.floor
import kotlin.math.ln
import kotlin.math.max
import kotlin.math.min
import kotlin.math.pow
import kotlin.math.sqrt

/**
 * The Places map: an offline Natural Earth basemap with article pins drawn as circular lead-image
 * thumbnails, count bubbles where pins overlap, small dots for places named inside articles, and
 * thin schematic lines joining neighbouring places. Pan, pinch and double-tap zoom, no network.
 */
class PlacesMapView @JvmOverloads constructor(ctx: Context, attrs: AttributeSet? = null) : View(ctx, attrs) {
    class Pin(val a: Article, val wx: Double, val wy: Double)
    class Dot(val a: Article, val p: Place, val wx: Double, val wy: Double) { val key = Settlements.norm(p.name) }
    /** Article place dots that a town label already stands for this frame (one node per settlement). */
    private val mergedDots = HashSet<Dot>()
    private val normCache = HashMap<String, String>()
    private class Item(val x: Float, val y: Float, val r: Float, val pins: List<Pin>)

    var onArticle: (Article) -> Unit = {}
    var onPlace: (Article, Place) -> Unit = { _, _ -> }
    /** A town or city name on the detailed map was tapped: name, latitude, longitude. */
    var onSettlement: (String, Double, Double) -> Unit = { _, _, _ -> }
    private class LabelHit(val box: android.graphics.RectF, val name: String, val lat: Double, val lon: Double)
    private val labelHits = ArrayList<LabelHit>()
    var selectedId: String? = null
        set(v) { field = v; invalidate() }

    private val dp = resources.displayMetrics.density
    private val night = Thumbs.isNight(ctx)

    private var cx = 0.3
    private var cy = 0.36
    private var zoom = 2.5
    /** Street-level test mode (San Francisco only): extra zoom and the street layer. */
    private var street: StreetLayer? = null
    private var streetMode = false
    private val maxZoom get() = if (streetMode) 17.0 else 13.5
    /** Bundled real-map pack for the article being shown (adds its historic route); see tools/region.py. */
    private var region: StreetLayer? = null
    private var regionId: String? = null
    fun enableRegion(id: String) { regionId = id; StreetLayer.loadRegion(context, id) { region = it; layerGen++; invalidate() } }
    val hasRegion get() = regionId != null

    // Overlay options for the detailed map, remembered between visits.
    private val layerPrefs = ctx.applicationContext.getSharedPreferences("rh", Context.MODE_PRIVATE)
    @Volatile var showRail = layerPrefs.getBoolean("rl_rail", true)
    @Volatile var showRoads = layerPrefs.getBoolean("rl_roads", true)
    @Volatile var showWater = layerPrefs.getBoolean("rl_water", true)
    @Volatile var showUrban = layerPrefs.getBoolean("rl_urban", true)
    @Volatile var showPop = layerPrefs.getBoolean("rl_pop", false)
    @Volatile private var layerGen = 0
    private val popBitmaps = java.util.WeakHashMap<StreetLayer, Bitmap>()
    fun layerState() = booleanArrayOf(showRail, showRoads, showWater, showUrban, showPop)
    fun setLayer(i: Int, on: Boolean) {
        when (i) { 0 -> showRail = on; 1 -> showRoads = on; 2 -> showWater = on; 3 -> showUrban = on; 4 -> showPop = on }
        layerPrefs.edit().putBoolean(arrayOf("rl_rail", "rl_roads", "rl_water", "rl_urban", "rl_pop")[i], on).apply()
        layerGen++; invalidate()
    }
    /** Population-density picture for one pack, built on first use (render thread). */
    private fun popBitmap(st: StreetLayer): Bitmap? {
        val lv = st.pop ?: return null
        synchronized(popBitmaps) { popBitmaps[st]?.let { return it } }
        val ramp = if (night) intArrayOf(0x66605020, 0x886B5A22.toInt(), 0xAA9A6A1E.toInt(), 0xBBC4561E.toInt(), 0xCCE23A3A.toInt(), 0xDDFF6FA0.toInt())
                   else intArrayOf(0x88FBE6A8.toInt(), 0x99F9C76B.toInt(), 0xAAF29A4A.toInt(), 0xBBDE5A3A.toInt(), 0xCCB52A3A.toInt(), 0xDD7A1A4A.toInt())
        val px = IntArray(st.popW * st.popH) { val l = lv[it].toInt(); if (l <= 0) 0 else ramp[(l - 1).coerceAtMost(5)] }
        val bmp = Bitmap.createBitmap(px, st.popW, st.popH, Bitmap.Config.ARGB_8888)
        synchronized(popBitmaps) { popBitmaps[st] = bmp }
        return bmp
    }

    // World tiles (10 x 10 degrees) are downloaded on demand once the view is zoomed in far enough; see MapTiles.
    private var lastTileCheck = 0L
    init { MapTiles.onStatus = { invalidate() } }
    private fun ensureTiles() {
        if (streetMode || zoom < MapTiles.MIN_ZOOM || width == 0) return
        val sc = scale()
        val w0 = cx - width / 2.0 / sc; val w1 = cx + width / 2.0 / sc; val n0 = cy - height / 2.0 / sc; val n1 = cy + height / 2.0 / sc
        val keys = MapTiles.tilesFor(w0 * 360 - 180, unmercY(n1), w1 * 360 - 180, unmercY(n0), cx * 360 - 180, unmercY(cy))
        val now = System.currentTimeMillis()
        if (now - lastTileCheck < 1500) return
        lastTileCheck = now
        MapTiles.ensure(context, keys) { layerGen++; post { invalidate() } }
    }
    /** Downloaded tiles (when zoomed in) followed by the bundled article pack, which draws over them. */
    private fun regionLayers(): List<StreetLayer> {
        val out = ArrayList<StreetLayer>()
        if (!streetMode && zoom >= MapTiles.DRAW_ZOOM) out.addAll(MapTiles.loaded())
        region?.let { out.add(it) }
        return out
    }
    fun enableStreets() { streetMode = true; StreetLayer.load(context) { street = it; layerGen++; invalidate() } }
    private var pins: List<Pin> = emptyList()
    private var dots: List<Dot> = emptyList()
    private var links: DoubleArray = DoubleArray(0)
    private var me: DoubleArray? = null
    private var laidOut: List<Item> = emptyList()
    private var pendingFit: (() -> Unit)? = null
    private var anim: ValueAnimator? = null

    // Colours: warm paper in light mode, the app's dark surface at night.
    private val cOcean = if (night) 0xFF0F1A22.toInt() else 0xFFD3E2EA.toInt()
    private val cLand = if (night) 0xFF262520.toInt() else 0xFFF4F0E6.toInt()
    private val cCoast = if (night) 0xFF4B483F.toInt() else 0xFFB7AF9D.toInt()
    private val cBorder = if (night) 0xFF5A564B.toInt() else 0xFFA79F8D.toInt()
    private val cState = if (night) 0xFF38352E.toInt() else 0xFFD3CCBC.toInt()
    private val cRail = if (night) 0xFFE0905A.toInt() else 0xFF8A3B12.toInt()
    private val cRing = if (night) 0xFF1F1E1B.toInt() else 0xFFFFFFFF.toInt()
    private val cPark = if (night) 0xFF2F4A2E.toInt() else 0xFFC9E0B0.toInt()
    private val cUrban = if (night) 0xFF4A4334.toInt() else 0xFFE6DAC2.toInt()
    private val cText = if (night) 0xFFE9E5DC.toInt() else 0xFF3A372F.toInt()

    private val fill = Paint(Paint.ANTI_ALIAS_FLAG).apply { style = Paint.Style.FILL }
    private val stroke = Paint(Paint.ANTI_ALIAS_FLAG).apply { style = Paint.Style.STROKE; strokeJoin = Paint.Join.ROUND }
    private val text = Paint(Paint.ANTI_ALIAS_FLAG).apply { textAlign = Paint.Align.CENTER }
    private val path = Path().apply { fillType = Path.FillType.EVEN_ODD }
    private val bitmaps = HashMap<String, Bitmap>()

    private val scaler = ScaleGestureDetector(ctx, object : ScaleGestureDetector.SimpleOnScaleGestureListener() {
        override fun onScale(d: ScaleGestureDetector): Boolean {
            anim?.cancel()
            zoomAbout(d.focusX, d.focusY, zoom + ln(d.scaleFactor.toDouble()) / ln(2.0))
            return true
        }
    })
    private val taps = GestureDetector(ctx, object : GestureDetector.SimpleOnGestureListener() {
        override fun onDown(e: MotionEvent) = true
        override fun onScroll(e1: MotionEvent?, e2: MotionEvent, dx: Float, dy: Float): Boolean {
            anim?.cancel()
            cx += dx / scale(); cy += dy / scale(); clamp(); invalidate()
            return true
        }
        override fun onDoubleTap(e: MotionEvent): Boolean {
            val s = scale()
            val wx = cx + (e.x - width / 2.0) / s; val wy = cy + (e.y - height / 2.0) / s
            animateTo(wx, wy, zoom + 1.0)
            return true
        }
        override fun onSingleTapUp(e: MotionEvent): Boolean { tap(e.x, e.y); return true }
    })

    init {
        Basemap.load(ctx) { invalidate() }
    }

    fun setData(articles: List<Article>) {
        val ps = ArrayList<Pin>(); val ds = ArrayList<Dot>(); val ln = ArrayList<Double>()
        for (a in articles) {
            val lat = a.lat ?: continue; val lon = a.lon ?: continue
            ps.add(Pin(a, mercX(lon), mercY(lat)))
            for (p in a.places) ds.add(Dot(a, p, mercX(p.lon), mercY(p.lat)))
            // Neighbouring places in article order, but only for articles whose places really are listed
            // along a line (order matches a north-south or east-west sweep); otherwise lines would mislead.
            if (!lineLike(a.places)) continue
            for (i in 0 until a.places.size - 1) {
                val p = a.places[i]; val q = a.places[i + 1]
                if (distanceKm(p.lat, p.lon, q.lat, q.lon) <= 45.0) {
                    ln.add(mercX(p.lon)); ln.add(mercY(p.lat)); ln.add(mercX(q.lon)); ln.add(mercY(q.lat))
                }
            }
        }
        pins = ps; dots = ds; links = ln.toDoubleArray()
        invalidate()
    }

    private fun pathKm(ps: List<Place>) = (0 until ps.size - 1).sumOf { distanceKm(ps[it].lat, ps[it].lon, ps[it + 1].lat, ps[it + 1].lon) }

    private fun lineLike(ps: List<Place>): Boolean {
        if (ps.size < 3) return false
        val sweep = min(pathKm(ps.sortedBy { it.lat }), pathKm(ps.sortedBy { it.lon }))
        return pathKm(ps) <= sweep * 1.03
    }

    fun setMe(lat: Double, lon: Double) { me = doubleArrayOf(mercX(lon), mercY(lat)); invalidate() }

    /** Zoom to show every pin, or the given articles when only some match a search. */
    fun fitArticles(ids: Set<String>? = null, maxZoom: Double = 12.0) {
        val pts = pins.filter { ids == null || it.a.id in ids }.map { doubleArrayOf(it.wx, it.wy) }
        if (pts.isNotEmpty()) fit(pts, maxZoom)
    }

    /** Zoom to an article's extent: its centre point and every place named in it. */
    fun focusArticle(a: Article, animate: Boolean = true) {
        val pts = ArrayList<DoubleArray>()
        a.lat?.let { la -> a.lon?.let { lo -> pts.add(doubleArrayOf(mercX(lo), mercY(la))) } }
        a.places.forEach { pts.add(doubleArrayOf(mercX(it.lon), mercY(it.lat))) }
        if (pts.isNotEmpty()) fit(pts, 11.0, animate)
    }

    fun focusPoint(lat: Double, lon: Double, z: Double) = whenSized { animateTo(mercX(lon), mercY(lat), z) }

    private fun whenSized(block: () -> Unit) { if (width > 0) block() else pendingFit = block }

    private fun fit(pts: List<DoubleArray>, maxZoom: Double, animate: Boolean = false) = whenSized {
        var x0 = 9.0; var y0 = 9.0; var x1 = -9.0; var y1 = -9.0
        for (p in pts) { x0 = min(x0, p[0]); x1 = max(x1, p[0]); y0 = min(y0, p[1]); y1 = max(y1, p[1]) }
        val pad = 80 * dp
        val w = max(1.0, width - 2.0 * pad); val h = max(1.0, height - 2.0 * pad)
        val dx = max(x1 - x0, 1e-6); val dy = max(y1 - y0, 1e-6)
        val z = min(min(log2(w / (256 * dx)), log2(h / (256 * dy))), maxZoom).coerceIn(minZoom(), maxZoom)
        if (animate) animateTo((x0 + x1) / 2, (y0 + y1) / 2, z) else { cx = (x0 + x1) / 2; cy = (y0 + y1) / 2; zoom = z; clamp(); invalidate() }
    }

    private fun log2(v: Double) = ln(v) / ln(2.0)
    private fun scale() = 256.0 * 2.0.pow(zoom)
    private fun minZoom() = max(1.0, log2(max(width, 256) / 256.0))

    private fun clamp() {
        cx = cx.coerceIn(0.0, 1.0); cy = cy.coerceIn(0.05, 0.95)
        zoom = zoom.coerceIn(minZoom(), maxZoom)
    }

    private fun zoomAbout(fx: Float, fy: Float, z: Double) {
        val s0 = scale()
        val wx = cx + (fx - width / 2.0) / s0; val wy = cy + (fy - height / 2.0) / s0
        zoom = z.coerceIn(minZoom(), maxZoom)
        val s1 = scale()
        cx = wx - (fx - width / 2.0) / s1; cy = wy - (fy - height / 2.0) / s1
        clamp(); invalidate()
    }

    fun animateTo(wx: Double, wy: Double, z: Double) {
        anim?.cancel()
        val x0 = cx; val y0 = cy; val z0 = zoom
        val z1 = z.coerceIn(minZoom(), maxZoom)
        anim = ValueAnimator.ofFloat(0f, 1f).apply {
            duration = 380; interpolator = DecelerateInterpolator()
            addUpdateListener {
                val t = it.animatedValue as Float
                cx = x0 + (wx - x0) * t; cy = y0 + (wy - y0) * t; zoom = z0 + (z1 - z0) * t
                clamp(); invalidate()
            }
            start()
        }
    }

    override fun onSizeChanged(w: Int, h: Int, ow: Int, oh: Int) {
        super.onSizeChanged(w, h, ow, oh)
        pendingFit?.let { pendingFit = null; it() }
    }

    override fun onTouchEvent(e: MotionEvent): Boolean {
        if (e.actionMasked == MotionEvent.ACTION_DOWN) parent?.requestDisallowInterceptTouchEvent(true)
        scaler.onTouchEvent(e)
        if (!scaler.isInProgress) taps.onTouchEvent(e)
        return true
    }

    private fun tap(x: Float, y: Float) {
        // Pins and clusters first (topmost last drawn), then place dots.
        for (it in laidOut.asReversed()) {
            val d = sqrt(((x - it.x) * (x - it.x) + (y - it.y) * (y - it.y)).toDouble())
            if (d <= it.r + 4 * dp) {
                if (it.pins.size == 1) { selectedId = it.pins[0].a.id; onArticle(it.pins[0].a) }
                else {
                    val pts = it.pins.map { p -> doubleArrayOf(p.wx, p.wy) }
                    val spreadPx = pts.maxOf { a -> pts.maxOf { b -> max(abs(a[0] - b[0]), abs(a[1] - b[1])) } } * scale()
                    if (spreadPx < 12 * dp) animateTo(pts.map { p -> p[0] }.average(), pts.map { p -> p[1] }.average(), zoom + 2.5)
                    else fit(pts, maxZoom, true)
                }
                return
            }
        }
        // Town and city names on the detailed map (the dot and the name both count).
        val tapBox = android.graphics.RectF()
        labelHits.asReversed().firstOrNull { h -> tapBox.set(h.box); tapBox.inset(-6 * dp, -6 * dp); tapBox.contains(x, y) }
            ?.let { onSettlement(it.name, it.lat, it.lon); return }
        if (zoom >= DOT_ZOOM) {
            val s = scale(); var best: Dot? = null; var bd = 22 * dp.toDouble()
            for (d in dots) {
                if (d in mergedDots) continue
                val px = (d.wx - cx) * s + width / 2.0; val py = (d.wy - cy) * s + height / 2.0
                val dist = sqrt((px - x) * (px - x) + (py - y) * (py - y))
                if (dist < bd) { bd = dist; best = d }
            }
            best?.let { onPlace(it.a, it.p) }
        }
    }

    override fun onDraw(c: Canvas) {
        labelHits.clear(); mergedDots.clear()
        c.drawColor(cOcean)
        val sc = scale()
        Basemap.land?.let { l ->
            shapes(c, l, true, sc); fill.color = cLand; c.drawPath(path, fill)
            stroke.color = cCoast; stroke.strokeWidth = 1f * dp; stroke.pathEffect = null; c.drawPath(path, stroke)
        }
        Basemap.lakes?.let { l ->
            shapes(c, l, true, sc); fill.color = cOcean; c.drawPath(path, fill)
            stroke.color = cCoast; stroke.strokeWidth = 0.7f * dp; c.drawPath(path, stroke)
        }
        if (zoom >= 3.4) Basemap.states?.let { s ->
            shapes(c, s, false, sc); stroke.color = cState; stroke.strokeWidth = 0.8f * dp; stroke.pathEffect = null; c.drawPath(path, stroke)
        }
        Basemap.borders?.let { b ->
            shapes(c, b, false, sc); stroke.color = cBorder; stroke.strokeWidth = 0.9f * dp
            stroke.pathEffect = DashPathEffect(floatArrayOf(5 * dp, 3 * dp), 0f); c.drawPath(path, stroke); stroke.pathEffect = null
        }
        ensureTiles()
        if (streetMode) street?.let { if (zoom >= 10.5) drawStreets(listOf(it), c, sc) }
        else regionLayers().let { rl -> if (rl.isNotEmpty() && zoom >= 4.5) { drawStreets(rl, c, sc); drawLabels(rl, c, sc) } }
        drawLinks(c, sc)
        if (zoom >= DOT_ZOOM) drawDots(c, sc)
        drawPins(c, sc)
        drawStatus(c)
        me?.let { m ->
            val x = ((m[0] - cx) * sc + width / 2.0).toFloat(); val y = ((m[1] - cy) * sc + height / 2.0).toFloat()
            fill.color = 0x331A73E8; c.drawCircle(x, y, 16 * dp, fill)
            fill.color = 0xFFFFFFFF.toInt(); c.drawCircle(x, y, 8 * dp, fill)
            fill.color = 0xFF1A73E8.toInt(); c.drawCircle(x, y, 6 * dp, fill)
        }
    }

    private val pillPaint = Paint(Paint.ANTI_ALIAS_FLAG).apply { textAlign = Paint.Align.CENTER }
    private fun drawStatus(c: Canvas) {
        val t = MapTiles.status() ?: return
        pillPaint.textSize = 12.5f * dp
        val w = pillPaint.measureText(t) + 28 * dp; val h = 30 * dp
        val l = (width - w) / 2f; val top = 10 * dp
        fill.color = if (night) 0xEE2B2A26.toInt() else 0xEEFFFFFF.toInt(); c.drawRoundRect(l, top, l + w, top + h, h / 2, h / 2, fill)
        pillPaint.color = cText; c.drawText(t, width / 2f, top + h / 2 + 4.5f * dp, pillPaint)
        postInvalidateDelayed(1200)
    }

    /** Builds [path] from the shapes that touch the view, dropping points closer than a pixel. */
    private fun shapes(c: Canvas, s: Basemap.Shapes, close: Boolean, sc: Double) {
        path.reset()
        val hw = width / 2.0; val hh = height / 2.0
        val x0 = cx - hw / sc; val x1 = cx + hw / sc; val y0 = cy - hh / sc; val y1 = cy + hh / sc
        for (i in s.rings.indices) {
            val b = s.boxes[i]
            if (b[2] < x0 || b[0] > x1 || b[3] < y0 || b[1] > y1) continue
            val r = s.rings[i]
            var lx = 0f; var ly = 0f; var j = 0
            while (j < r.size) {
                val px = ((r[j] - cx) * sc + hw).toFloat(); val py = ((r[j + 1] - cy) * sc + hh).toFloat()
                if (j == 0) { path.moveTo(px, py); lx = px; ly = py }
                else if (abs(px - lx) + abs(py - ly) >= 1f || j >= r.size - 2) { path.lineTo(px, py); lx = px; ly = py }
                j += 2
            }
            if (close) path.close()
        }
    }

    // Street layer is drawn into a bitmap off the UI thread. While the user pans or zooms the last bitmap is
    // moved and scaled with a matrix (cheap), and a fresh one is rendered in the background and swapped in.
    private class StreetBmp(val bmp: Bitmap, val cx: Double, val cy: Double, val sc: Double, val zoom: Double, val gen: Int = 0)
    @Volatile private var streetBmp: StreetBmp? = null
    private val rendering = java.util.concurrent.atomic.AtomicBoolean(false)
    private val bmpMatrix = android.graphics.Matrix()
    private val bmpPaint = Paint(Paint.FILTER_BITMAP_FLAG)
    private val streetPool = java.util.concurrent.Executors.newSingleThreadExecutor()

    private fun streetStale(b: StreetBmp?, sc: Double): Boolean =
        b == null || b.gen != layerGen || abs(b.zoom - zoom) > 0.01 || abs(b.cx - cx) * sc > 4 || abs(b.cy - cy) * sc > 4

    private fun requestStreets(sts: List<StreetLayer>, sc: Double) {
        if (width == 0 || !rendering.compareAndSet(false, true)) return
        val gen = layerGen; val rcx = cx; val rcy = cy; val rz = zoom; val w = (width * 1.3f).toInt(); val h = (height * 1.3f).toInt()
        streetPool.execute {
            try {
                val bmp = Bitmap.createBitmap(w, h, Bitmap.Config.ARGB_8888)
                // All land first, then each tile's features, so tile edges never show a seam.
                val cv = Canvas(bmp)
                for (st in sts) if (st.region && st !== region) regionLand(st, cv, rcx, rcy, sc, w, h)
                for (st in sts) renderStreets(st, cv, rcx, rcy, rz, sc, w, h)
                streetBmp = StreetBmp(bmp, rcx, rcy, sc, rz, gen)
            } catch (_: Throwable) {}
            rendering.set(false)
            post { invalidate() }
        }
    }

    private fun streetPath(path: Path, l: StreetLayer.Layer, st: StreetLayer, cx: Double, cy: Double, sc: Double, hw: Double, hh: Double, close: Boolean, cull: Boolean = true) {
        path.reset()
        val x0 = (cx - hw / sc - st.ox).toFloat(); val x1 = (cx + hw / sc - st.ox).toFloat()
        val y0 = (cy - hh / sc - st.oy).toFloat(); val y1 = (cy + hh / sc - st.oy).toFloat()
        for (f in 0 until l.starts.size - 1) {
            val b = f * 4
            if (l.boxes[b + 2] < x0 || l.boxes[b] > x1 || l.boxes[b + 3] < y0 || l.boxes[b + 1] > y1) continue
            // Features smaller than a pixel add nothing but cost.
            if (cull && (l.boxes[b + 2] - l.boxes[b]) * sc < 1.0 && (l.boxes[b + 3] - l.boxes[b + 1]) * sc < 1.0) continue
            var j = l.starts[f]; val end = l.starts[f + 1]
            var lx = 0f; var ly = 0f; var first = true
            while (j < end) {
                val px = ((st.ox + l.pts[j] - cx) * sc + hw).toFloat(); val py = ((st.oy + l.pts[j + 1] - cy) * sc + hh).toFloat()
                if (first) { path.moveTo(px, py); lx = px; ly = py; first = false }
                else if (abs(px - lx) + abs(py - ly) >= 2f || j >= end - 2) { path.lineTo(px, py); lx = px; ly = py }
                j += 2
            }
            if (close) path.close()
        }
    }

    private fun regionLand(st: StreetLayer, c: Canvas, cx: Double, cy: Double, sc: Double, w: Int, h: Int) {
        val hw = w / 2.0; val hh = h / 2.0
        val f = Paint().apply { style = Paint.Style.FILL; color = cLand }
        // Rounded outwards so neighbouring tiles overlap by a pixel instead of leaving a hairline.
        c.drawRect(floor(((st.west - cx) * sc + hw)).toFloat() - 1f, floor(((st.north - cy) * sc + hh)).toFloat() - 1f,
            ceil(((st.east - cx) * sc + hw)).toFloat() + 1f, ceil(((st.south - cy) * sc + hh)).toFloat() + 1f, f)
    }

    private fun renderRegion(st: StreetLayer, c: Canvas, cx: Double, cy: Double, zoom: Double, sc: Double, w: Int, h: Int) {
        val hw = w / 2.0; val hh = h / 2.0
        val path = Path().apply { fillType = Path.FillType.EVEN_ODD }
        val fill = Paint(Paint.ANTI_ALIAS_FLAG).apply { style = Paint.Style.FILL }
        val line = Paint(Paint.ANTI_ALIAS_FLAG).apply { style = Paint.Style.STROKE; strokeCap = Paint.Cap.ROUND; strokeJoin = Paint.Join.ROUND }
        val lx0 = ((st.west - cx) * sc + hw).toFloat(); val lx1 = ((st.east - cx) * sc + hw).toFloat()
        val ly0 = ((st.north - cy) * sc + hh).toFloat(); val ly1 = ((st.south - cy) * sc + hh).toFloat()
        if (st === region) { fill.color = cLand; c.drawRect(lx0, ly0, lx1, ly1, fill) }   // the article's own pack replaces the tiles under it
        // Built-up areas first, then water over them.
        if (showUrban) {
            fill.color = cUrban
            streetPath(path, st.layers[StreetLayer.R_URBAN], st, cx, cy, sc, hw, hh, true); c.drawPath(path, fill)
        }
        if (showUrban && zoom >= 9.0) {
            fill.color = cPark
            streetPath(path, st.layers[StreetLayer.R_PARK], st, cx, cy, sc, hw, hh, true); c.drawPath(path, fill)
        }
        if (showPop) popBitmap(st)?.let { pb ->
            val mt = android.graphics.Matrix()
            mt.setScale(((lx1 - lx0) / pb.width).toFloat(), ((ly1 - ly0) / pb.height).toFloat()); mt.postTranslate(lx0, ly0)
            c.drawBitmap(pb, mt, Paint(Paint.FILTER_BITMAP_FLAG))
        }
        fill.color = cOcean
        streetPath(path, st.layers[StreetLayer.R_WATER], st, cx, cy, sc, hw, hh, true); c.drawPath(path, fill)
        val zz = (zoom - 5.0).coerceAtLeast(0.0).toFloat()
        if (showWater && zoom >= 6.0) {
            line.color = cOcean; line.strokeWidth = (0.6f + 0.12f * (zoom - 6.0).toFloat()) * dp
            streetPath(path, st.layers[StreetLayer.R_RIVER], st, cx, cy, sc, hw, hh, false); c.drawPath(path, line)
        }
        if (showWater && zoom >= 7.5) {
            // Canals: slightly darker and thinner than rivers.
            line.color = if (night) 0xFF2E5A74.toInt() else 0xFF7FAFCB.toInt(); line.strokeWidth = (0.7f + 0.1f * zz) * dp
            streetPath(path, st.layers[StreetLayer.R_CANAL], st, cx, cy, sc, hw, hh, false); c.drawPath(path, line)
        }
        // Roads: motorways and trunk roads from zoom 5.5, primary roads from 8.
        val cCase = if (night) 0xFF14130F.toInt() else 0xFFC9C1AE.toInt()
        val cRoadFill = if (night) 0xFF8A6A3A.toInt() else 0xFFF4D58D.toInt()
        if (showRoads && zoom >= 8.0) {
            streetPath(path, st.layers[StreetLayer.R_ROAD2], st, cx, cy, sc, hw, hh, false)
            line.color = cCase; line.strokeWidth = (0.9f + 0.2f * zz) * dp; c.drawPath(path, line)
            line.color = if (night) 0xFF5C5646.toInt() else 0xFFFFFFFF.toInt(); line.strokeWidth = (0.5f + 0.15f * zz) * dp; c.drawPath(path, line)
        }
        if (showRoads && zoom >= 5.5) {
            streetPath(path, st.layers[StreetLayer.R_ROAD1], st, cx, cy, sc, hw, hh, false)
            line.color = cCase; line.strokeWidth = (1.2f + 0.25f * zz) * dp; c.drawPath(path, line)
            line.color = cRoadFill; line.strokeWidth = (0.8f + 0.2f * zz) * dp; c.drawPath(path, line)
        }
        // Other railways: thin and quiet so the article's own route stands out.
        line.color = if (night) 0xFF8A8678.toInt() else 0xFF9C9482.toInt(); line.strokeWidth = (0.7f + 0.1f * (zoom - 5.0).coerceAtLeast(0.0).toFloat()) * dp
        if (showRail) { streetPath(path, st.layers[StreetLayer.R_RAIL], st, cx, cy, sc, hw, hh, false); c.drawPath(path, line) }
        streetPath(path, st.layers[StreetLayer.R_ROUTE], st, cx, cy, sc, hw, hh, false, false)
        val rw = (1.8f + 0.25f * (zoom - 5.0).coerceAtLeast(0.0).toFloat()) * dp
        line.color = if (night) 0xFF14130F.toInt() else 0xFFFFFFFF.toInt(); line.strokeWidth = rw + 1.6f * dp; c.drawPath(path, line)
        line.color = if (night) 0xFFFF8A5C.toInt() else 0xFFB3341B.toInt(); line.strokeWidth = rw; c.drawPath(path, line)
    }

    /** Everything the legend explains, with the colours this renderer really uses (light or dark). */
    fun legend(): List<LegendRow> {
        val cCase = if (night) 0xFF14130F.toInt() else 0xFFC9C1AE.toInt()
        val grey = if (night) 0xFF8A8678.toInt() else 0xFF9C9482.toInt()
        val route = if (night) 0xFFFF8A5C.toInt() else 0xFFB3341B.toInt()
        val canal = if (night) 0xFF2E5A74.toInt() else 0xFF7FAFCB.toInt()
        val L = LegendRow
        return listOf(
            LegendRow(L.HEAD, 0, 0, "Land and water"),
            LegendRow(L.FILL, cUrban, 0, "Built-up area", "Towns and cities seen from satellite"),
            LegendRow(L.FILL, cPark, 0, "Park or green space", "Shown from city-level zoom"),
            LegendRow(L.FILL, cLand, 0, "Open land", "Fields, woods, hills"),
            LegendRow(L.FILL, cOcean, 0, "Sea, lakes, reservoirs"),
            LegendRow(L.LINE, cOcean, 0, "River"),
            LegendRow(L.LINE, canal, 0, "Canal"),
            LegendRow(L.HEAD, 0, 0, "Roads and railways"),
            LegendRow(L.CASED, if (night) 0xFF8A6A3A.toInt() else 0xFFF4D58D.toInt(), cCase, "Motorway or trunk road", "Zoom in to about city level"),
            LegendRow(L.CASED, if (night) 0xFF5C5646.toInt() else 0xFFFFFFFF.toInt(), cCase, "Primary road"),
            LegendRow(L.LINE, grey, 0, "Railway line", "Present-day tracks"),
            LegendRow(L.CASED, route, if (night) 0xFF14130F.toInt() else 0xFFFFFFFF.toInt(), "Historic route (article)", "Traced along today's tracks, approximate"),
            LegendRow(L.DASH, cRail, 0, "Dashed link", "Joins places named in an article"),
            LegendRow(L.HEAD, 0, 0, "Markers"),
            LegendRow(L.PIN, 0, cRing, "Article", "Tap to open"),
            LegendRow(L.CLUSTER, if (night) 0xFF8C887D.toInt() else 0xFF6B675F.toInt(), cRing, "Several articles", "Tap to zoom in"),
            LegendRow(L.DOT, cRail, cRing, "Place named in an article", "Tap to jump to that section"),
            LegendRow(L.DOT, cText, cLand, "Town or city name"),
            LegendRow(L.ME, 0, 0, "Your location")
        )
    }

    private val labelPaint = Paint(Paint.ANTI_ALIAS_FLAG).apply { textAlign = Paint.Align.LEFT }
    private val labelHalo = Paint(Paint.ANTI_ALIAS_FLAG).apply { textAlign = Paint.Align.LEFT; style = Paint.Style.STROKE; strokeJoin = Paint.Join.ROUND }
    private val labelRects = ArrayList<android.graphics.RectF>()

    /** City/town names with simple collision avoidance; towns appear from zoom 7. */
    private fun drawLabels(sts: List<StreetLayer>, c: Canvas, sc: Double) {
        labelRects.clear()
        val hw = width / 2.0; val hh = height / 2.0
        val sz = 11f * dp
        labelPaint.textSize = sz; labelPaint.color = cText
        labelHalo.textSize = sz; labelHalo.strokeWidth = 3f * dp; labelHalo.color = cLand
        for (st in sts) for (l in st.labels) {
            if (l.rank == 1 && zoom < 7.0) continue
            val x = ((st.ox + l.x - cx) * sc + hw).toFloat(); val y = ((st.oy + l.y - cy) * sc + hh).toFloat()
            if (x < -20 || x > width + 20 || y < -20 || y > height + 20) continue
            val tw = labelPaint.measureText(l.name)
            val r = android.graphics.RectF(x + 4 * dp, y - sz, x + 6 * dp + tw, y + 4 * dp)
            if (labelRects.any { android.graphics.RectF.intersects(it, r) }) continue
            labelRects.add(r)
            labelHits.add(LabelHit(android.graphics.RectF(x - 3 * dp, r.top, r.right, r.bottom), l.name,
                unmercY(st.oy + l.y), (st.ox + l.x) * 360.0 - 180.0))
            val lat = unmercY(st.oy + l.y); val lon = (st.ox + l.x) * 360.0 - 180.0
            val key = normCache.getOrPut(l.name) { Settlements.norm(l.name) }
            var ours = false
            if (zoom >= DOT_ZOOM) for (d in dots) if (d.key == key && distanceKm(lat, lon, d.p.lat, d.p.lon) <= 8.0) { mergedDots.add(d); ours = true }
            if (ours) { fill.color = cRing; c.drawCircle(x, y, 4.6f * dp, fill); fill.color = cRail; c.drawCircle(x, y, 3.2f * dp, fill) }
            else { fill.color = cText; c.drawCircle(x, y, 2f * dp, fill) }
            c.drawText(l.name, x + 5 * dp, y + 3 * dp, labelHalo); c.drawText(l.name, x + 5 * dp, y + 3 * dp, labelPaint)
        }
    }

    private fun renderStreets(st: StreetLayer, c: Canvas, cx: Double, cy: Double, zoom: Double, sc: Double, w: Int, h: Int) {
        if (st.region) { renderRegion(st, c, cx, cy, zoom, sc, w, h); return }
        val hw = w / 2.0; val hh = h / 2.0
        val path = Path().apply { fillType = Path.FillType.EVEN_ODD }
        val fill = Paint(Paint.ANTI_ALIAS_FLAG).apply { style = Paint.Style.FILL }
        val roadFill = Paint(Paint.ANTI_ALIAS_FLAG).apply { style = Paint.Style.STROKE; strokeCap = Paint.Cap.ROUND; strokeJoin = Paint.Join.ROUND }
        // The area's own land, so the coarse coastline underneath does not show through.
        val lx0 = ((st.west - cx) * sc + hw).toFloat(); val lx1 = ((st.east - cx) * sc + hw).toFloat()
        val ly0 = ((st.north - cy) * sc + hh).toFloat(); val ly1 = ((st.south - cy) * sc + hh).toFloat()
        fill.color = cLand; c.drawRect(lx0, ly0, lx1, ly1, fill)
        fill.color = cOcean
        streetPath(path, st.layers[StreetLayer.WATER], st, cx, cy, sc, hw, hh, true); c.drawPath(path, fill)
        if (zoom >= 11.5) {
            fill.color = if (night) 0xFF2B3226.toInt() else 0xFFD5E3C3.toInt()
            streetPath(path, st.layers[StreetLayer.PARK], st, cx, cy, sc, hw, hh, true); c.drawPath(path, fill)
        }
        val z = (zoom - 11.0).coerceAtLeast(0.0).toFloat()
        val wMajor = (1.4f + 0.9f * z) * dp; val wMid = (0.9f + 0.6f * z) * dp; val wMinor = (0.6f + 0.35f * z) * dp
        val cRoad = if (night) 0xFF45423A.toInt() else 0xFFFFFFFF.toInt()
        val cCase = if (night) 0xFF14130F.toInt() else 0xFFC9C1AE.toInt()
        if (zoom >= 13.0) { streetPath(path, st.layers[StreetLayer.MINOR], st, cx, cy, sc, hw, hh, false); roadFill.color = cCase; roadFill.strokeWidth = wMinor + 1.2f * dp; c.drawPath(path, roadFill); roadFill.color = cRoad; roadFill.strokeWidth = wMinor; c.drawPath(path, roadFill) }
        streetPath(path, st.layers[StreetLayer.MID], st, cx, cy, sc, hw, hh, false); roadFill.color = cCase; roadFill.strokeWidth = wMid + 1.4f * dp; c.drawPath(path, roadFill); roadFill.color = cRoad; roadFill.strokeWidth = wMid; c.drawPath(path, roadFill)
        streetPath(path, st.layers[StreetLayer.MAJOR], st, cx, cy, sc, hw, hh, false); roadFill.color = cCase; roadFill.strokeWidth = wMajor + 1.6f * dp; c.drawPath(path, roadFill)
        roadFill.color = if (night) 0xFF8A6A3A.toInt() else 0xFFF4D58D.toInt(); roadFill.strokeWidth = wMajor; c.drawPath(path, roadFill)
        streetPath(path, st.layers[StreetLayer.RAIL], st, cx, cy, sc, hw, hh, false); roadFill.color = cRail; roadFill.strokeWidth = (1.1f + 0.25f * z) * dp; c.drawPath(path, roadFill)
    }

    private fun drawStreets(sts: List<StreetLayer>, c: Canvas, sc: Double) {
        val b = streetBmp
        if (streetStale(b, sc)) requestStreets(sts, sc)
        if (b == null) return
        val k = (sc / b.sc).toFloat()
        val tx = ((b.cx - cx) * sc + width / 2.0 - b.bmp.width / 2.0 * k).toFloat()
        val ty = ((b.cy - cy) * sc + height / 2.0 - b.bmp.height / 2.0 * k).toFloat()
        bmpMatrix.setScale(k, k); bmpMatrix.postTranslate(tx, ty)
        c.drawBitmap(b.bmp, bmpMatrix, bmpPaint)
    }

    private fun drawLinks(c: Canvas, sc: Double) {
        if (zoom < 5.0 || links.isEmpty() || regionId != null) return
        stroke.color = cRail; stroke.strokeWidth = 1.6f * dp; stroke.pathEffect = DashPathEffect(floatArrayOf(7 * dp, 4 * dp), 0f)
        stroke.alpha = 190
        path.reset()
        var i = 0
        while (i < links.size) {
            val ax = ((links[i] - cx) * sc + width / 2.0).toFloat(); val ay = ((links[i + 1] - cy) * sc + height / 2.0).toFloat()
            val bx = ((links[i + 2] - cx) * sc + width / 2.0).toFloat(); val by = ((links[i + 3] - cy) * sc + height / 2.0).toFloat()
            if (!(max(ax, bx) < 0 || min(ax, bx) > width || max(ay, by) < 0 || min(ay, by) > height)) { path.moveTo(ax, ay); path.lineTo(bx, by) }
            i += 4
        }
        c.drawPath(path, stroke)
        stroke.pathEffect = null; stroke.alpha = 255
    }

    private fun drawDots(c: Canvas, sc: Double) {
        text.textSize = 11.5f * dp; text.typeface = android.graphics.Typeface.DEFAULT
        val taken = ArrayList<android.graphics.RectF>()
        for (d in dots) {
            if (d in mergedDots) continue
            val x = ((d.wx - cx) * sc + width / 2.0).toFloat(); val y = ((d.wy - cy) * sc + height / 2.0).toFloat()
            if (x < -40 * dp || x > width + 40 * dp || y < -20 * dp || y > height + 20 * dp) continue
            fill.color = cRing; c.drawCircle(x, y, 6 * dp, fill)
            fill.color = cRail; c.drawCircle(x, y, 4.2f * dp, fill)
            val tw = text.measureText(d.p.name)
            val box = android.graphics.RectF(x - tw / 2, y + 6 * dp, x + tw / 2, y + 22 * dp)
            if (zoom >= LABEL_ZOOM && taken.none { android.graphics.RectF.intersects(it, box) }) {
                taken.add(box)
                val ty = y + 18 * dp
                text.style = Paint.Style.STROKE; text.strokeWidth = 3 * dp; text.color = cLand; c.drawText(d.p.name, x, ty, text)
                text.style = Paint.Style.FILL; text.color = cText; c.drawText(d.p.name, x, ty, text)
            }
        }
    }

    private fun drawPins(c: Canvas, sc: Double) {
        val r = PIN_R * dp
        val used = BooleanArray(pins.size)
        val items = ArrayList<Item>()
        val sx = DoubleArray(pins.size) { (pins[it].wx - cx) * sc + width / 2.0 }
        val sy = DoubleArray(pins.size) { (pins[it].wy - cy) * sc + height / 2.0 }
        for (i in pins.indices) {
            if (used[i]) continue
            val group = ArrayList<Int>(); group.add(i); used[i] = true
            for (j in i + 1 until pins.size) {
                if (used[j]) continue
                val dx = sx[i] - sx[j]; val dy = sy[i] - sy[j]
                if (sqrt(dx * dx + dy * dy) < r * 1.9) { group.add(j); used[j] = true }
            }
            val x = group.map { sx[it] }.average().toFloat(); val y = group.map { sy[it] }.average().toFloat()
            if (x < -r || x > width + r || y < -r || y > height + r) continue
            items.add(Item(x, y, if (group.size > 1) CLUSTER_R * dp else r, group.map { pins[it] }))
        }
        // The selected pin is drawn last so it is never hidden.
        items.sortBy { if (it.pins.size == 1 && it.pins[0].a.id == selectedId) 1 else 0 }
        laidOut = items
        for (it in items) {
            if (it.pins.size > 1) drawCluster(c, it) else drawPin(c, it.x, it.y, r, it.pins[0].a, it.pins[0].a.id == selectedId)
        }
    }

    private fun drawCluster(c: Canvas, it: Item) {
        fill.color = 0x40000000; c.drawCircle(it.x, it.y + 1.5f * dp, it.r + 2 * dp, fill)
        fill.color = cRing; c.drawCircle(it.x, it.y, it.r + 2 * dp, fill)
        fill.color = if (night) 0xFF8C887D.toInt() else 0xFF6B675F.toInt(); c.drawCircle(it.x, it.y, it.r, fill)
        text.style = Paint.Style.FILL; text.color = 0xFFFFFFFF.toInt(); text.textSize = 16 * dp
        text.typeface = android.graphics.Typeface.DEFAULT_BOLD
        c.drawText(it.pins.size.toString(), it.x, it.y + 5.5f * dp, text)
    }

    private fun drawPin(c: Canvas, x: Float, y: Float, r: Float, a: Article, selected: Boolean) {
        val ringW = if (selected) 4f else 2.5f
        fill.color = 0x40000000; c.drawCircle(x, y + 1.5f * dp, r + (ringW + 1.5f) * dp, fill)
        // Dark outer edge so pale thumbnails and the white ring stand out on the pale basemap.
        fill.color = if (night) 0xFF8C887D.toInt() else 0xFF3A372F.toInt(); c.drawCircle(x, y, r + (ringW + 1.5f) * dp, fill)
        fill.color = if (selected) cRail else cRing; c.drawCircle(x, y, r + ringW * dp, fill)
        val bmp = pinBitmap(a, r)
        if (bmp != null) c.drawBitmap(bmp, x - r, y - r, null)
        else {
            fill.color = 0xFF8C887D.toInt(); c.drawCircle(x, y, r, fill)
            // Placeholder glyph: a little length of track in perspective.
            stroke.color = 0xFFFFFFFF.toInt(); stroke.strokeWidth = 2f * dp; stroke.pathEffect = null
            c.drawLine(x - 6 * dp, y + 10 * dp, x - 2.5f * dp, y - 10 * dp, stroke)
            c.drawLine(x + 6 * dp, y + 10 * dp, x + 2.5f * dp, y - 10 * dp, stroke)
            for (k in 0..2) { val ty = y + (6 - k * 6) * dp; val hw = (5.5f - k * 1.1f) * dp; c.drawLine(x - hw, ty, x + hw, ty, stroke) }
        }
    }

    private fun pinBitmap(a: Article, r: Float): Bitmap? {
        val key = a.id + (if (night) "-n" else "")
        bitmaps[key]?.let { return it }
        val src = Thumbs.load(context, a) ?: return null
        val d = (2 * r).toInt()
        val out = Bitmap.createBitmap(d, d, Bitmap.Config.ARGB_8888)
        val p = Paint(Paint.ANTI_ALIAS_FLAG)
        p.shader = BitmapShader(Bitmap.createScaledBitmap(src, d, d, true), Shader.TileMode.CLAMP, Shader.TileMode.CLAMP)
        Canvas(out).drawCircle(r, r, r, p)
        bitmaps[key] = out
        return out
    }

    companion object {
        const val MAX_ZOOM = 11.0
        const val DOT_ZOOM = 7.5
        const val LABEL_ZOOM = 9.5
        const val PIN_R = 24f
        const val CLUSTER_R = 21f
    }
}
