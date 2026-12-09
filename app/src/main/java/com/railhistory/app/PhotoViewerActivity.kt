package com.railhistory.app

import android.content.Context
import android.content.Intent
import android.graphics.Bitmap
import android.graphics.BitmapFactory
import android.graphics.Color
import android.graphics.Matrix
import android.graphics.RectF
import android.net.Uri
import android.os.Bundle
import android.os.Handler
import android.os.Looper
import android.view.Gravity
import android.view.MotionEvent
import android.view.ScaleGestureDetector
import android.view.View
import android.view.ViewGroup
import android.widget.FrameLayout
import android.widget.LinearLayout
import android.widget.TextView
import androidx.appcompat.app.AppCompatActivity
import androidx.recyclerview.widget.RecyclerView
import androidx.viewpager2.widget.ViewPager2
import org.json.JSONArray
import java.io.File
import java.net.HttpURLConnection
import java.net.URL
import java.security.MessageDigest
import java.util.concurrent.Executors
import kotlin.math.max
import kotlin.math.min

/**
 * Full-screen photo viewer for the Wikimedia Commons images in articles: pinch-zoom, double-tap, pan, swipe
 * between the article's photos, and a per-photo info box (caption, author, licence, source). Photos are fetched
 * from upload.wikimedia.org at a larger size and kept in cacheDir/photos so they open again offline.
 */
class PhotoViewerActivity : AppCompatActivity() {
    class Photo(val src: String, val caption: String, val author: String, val licence: String,
                val licenceUrl: String, val page: String)

    private lateinit var pager: ViewPager2
    private lateinit var counter: TextView
    private lateinit var top: View
    private var chrome = true
    private lateinit var photos: List<Photo>
    private val pages = HashSet<InfoPage>()

    override fun onCreate(b: Bundle?) {
        super.onCreate(b)
        photos = parse(intent.getStringExtra("photos").orEmpty())
        if (photos.isEmpty()) { finish(); return }
        val dp = resources.displayMetrics.density
        val root = FrameLayout(this).apply { setBackgroundColor(Color.BLACK) }
        pager = ViewPager2(this).apply {
            adapter = Pages()
            setCurrentItem(intent.getIntExtra("index", 0).coerceIn(0, photos.size - 1), false)
            registerOnPageChangeCallback(object : ViewPager2.OnPageChangeCallback() {
                override fun onPageSelected(position: Int) { updateCounter() }
            })
        }
        root.addView(pager, FrameLayout.LayoutParams(-1, -1))
        top = LinearLayout(this).apply {
            orientation = LinearLayout.HORIZONTAL
            gravity = Gravity.CENTER_VERTICAL
            setBackgroundColor(0x99000000.toInt())
            val close = TextView(this@PhotoViewerActivity).apply {
                text = "✕"; textSize = 22f; setTextColor(Color.WHITE); gravity = Gravity.CENTER
                contentDescription = "Close"
                setOnClickListener { finish() }
            }
            addView(close, LinearLayout.LayoutParams((52 * dp).toInt(), (52 * dp).toInt()))
            counter = TextView(this@PhotoViewerActivity).apply { textSize = 15f; setTextColor(Color.WHITE) }
            addView(counter, LinearLayout.LayoutParams(0, -2, 1f))
        }
        root.addView(top, FrameLayout.LayoutParams(-1, (52 * dp).toInt(), Gravity.TOP))
        setContentView(root)
        androidx.core.view.ViewCompat.setOnApplyWindowInsetsListener(root) { _, ins ->
            val bars = ins.getInsets(androidx.core.view.WindowInsetsCompat.Type.systemBars())
            (top.layoutParams as FrameLayout.LayoutParams).topMargin = bars.top
            pages.forEach { it.setBottomInset(bars.bottom) }
            bottomInset = bars.bottom
            ins
        }
        updateCounter()
    }

    private var bottomInset = 0

    private fun updateCounter() { counter.text = "${pager.currentItem + 1} / ${photos.size}" }

    private fun toggleChrome() {
        chrome = !chrome
        top.visibility = if (chrome) View.VISIBLE else View.GONE
        pages.forEach { it.setInfoVisible(chrome) }
    }

    private inner class Pages : RecyclerView.Adapter<RecyclerView.ViewHolder>() {
        override fun getItemCount() = photos.size
        override fun onCreateViewHolder(p: ViewGroup, t: Int): RecyclerView.ViewHolder {
            val v = InfoPage(this@PhotoViewerActivity)
            v.layoutParams = ViewGroup.LayoutParams(-1, -1)
            pages.add(v)
            return object : RecyclerView.ViewHolder(v) {}
        }
        override fun onBindViewHolder(h: RecyclerView.ViewHolder, i: Int) {
            val v = h.itemView as InfoPage
            v.bind(photos[i]) { toggleChrome() }
            v.setInfoVisible(chrome); v.setBottomInset(bottomInset)
        }
    }

    /** One photo plus its info box. The box scrolls if the credit is long. */
    private inner class InfoPage(ctx: Context) : FrameLayout(ctx) {
        private val zoom = ZoomImageView(ctx)
        private val status = TextView(ctx)
        private val info = LinearLayout(ctx)
        private val infoScroll = MaxHeightScroll(ctx)
        private var token = 0
        private val dp = resources.displayMetrics.density

        init {
            addView(zoom, LayoutParams(-1, -1))
            status.setTextColor(0xFFDDDDDD.toInt()); status.textSize = 15f; status.gravity = Gravity.CENTER
            status.setPadding((32 * dp).toInt(), 0, (32 * dp).toInt(), 0)
            addView(status, LayoutParams(-1, -2, Gravity.CENTER))
            info.orientation = LinearLayout.VERTICAL
            info.setPadding((18 * dp).toInt(), (12 * dp).toInt(), (18 * dp).toInt(), (14 * dp).toInt())
            infoScroll.addView(info)
            infoScroll.setBackgroundColor(0xE6101010.toInt())
            addView(infoScroll, LayoutParams(-1, -2, Gravity.BOTTOM))
        }

        fun setInfoVisible(v: Boolean) { infoScroll.visibility = if (v) VISIBLE else GONE }
        fun setBottomInset(px: Int) { infoScroll.setPadding(0, 0, 0, px) }

        fun bind(p: Photo, onTap: () -> Unit) {
            val my = ++token
            zoom.reset(); zoom.onTap = onTap
            status.text = "Loading…"; status.visibility = VISIBLE
            info.removeAllViews()
            info.addView(text(p.caption, 15.5f, Color.WHITE, serif = true))
            row("Author", p.author)
            row("Licence", p.licence)
            row("Source", "Wikimedia Commons")
            val links = LinearLayout(context).apply { orientation = LinearLayout.HORIZONTAL; setPadding(0, (8 * dp).toInt(), 0, 0) }
            fun link(label: String, url: String) {
                if (url.isEmpty()) return
                links.addView(text(label, 14f, 0xFFE0905A.toInt()).apply {
                    setPadding(0, (8 * dp).toInt(), (22 * dp).toInt(), (8 * dp).toInt())
                    setOnClickListener { runCatching { startActivity(Intent(Intent.ACTION_VIEW, Uri.parse(url))) } }
                })
            }
            link("File page", p.page); link("Licence text", p.licenceUrl)
            info.addView(links)
            load(p) { bmp ->
                if (my != token) return@load
                if (bmp != null) { status.visibility = GONE; zoom.setBitmap(bmp) }
                else status.text = "This photo is not available offline yet. Open it once with a connection and it will be kept."
            }
        }

        private fun text(s: String, size: Float, color: Int, serif: Boolean = false) = TextView(context).apply {
            text = s; textSize = size; setTextColor(color)
            if (serif) typeface = android.graphics.Typeface.SERIF
            setPadding(0, 0, 0, (4 * dp).toInt())
        }

        private fun row(label: String, value: String) {
            if (value.isBlank()) return
            info.addView(TextView(context).apply {
                val sb = android.text.SpannableStringBuilder(label.uppercase() + "  ")
                val n = sb.length
                sb.append(value)
                sb.setSpan(android.text.style.ForegroundColorSpan(0xFF9A978F.toInt()), 0, n, android.text.Spanned.SPAN_EXCLUSIVE_EXCLUSIVE)
                sb.setSpan(android.text.style.RelativeSizeSpan(0.78f), 0, n, android.text.Spanned.SPAN_EXCLUSIVE_EXCLUSIVE)
                text = sb
                textSize = 14f; setTextColor(0xFFECEBE6.toInt()); setPadding(0, (3 * dp).toInt(), 0, 0)
            })
        }
    }

    /** Scrolls when its content is taller than 40% of the screen, otherwise wraps the content. */
    class MaxHeightScroll(ctx: Context) : android.widget.ScrollView(ctx) {
        override fun onMeasure(w: Int, h: Int) {
            val cap = (resources.displayMetrics.heightPixels * 0.4f).toInt()
            super.onMeasure(w, MeasureSpec.makeMeasureSpec(cap, MeasureSpec.AT_MOST))
        }
    }

    /** Matrix-based zoom/pan image: pinch, double-tap, drag; hands horizontal swipes to the pager at the image edges. */
    class ZoomImageView(ctx: Context) : View(ctx) {
        var onTap: (() -> Unit)? = null
        private var bmp: Bitmap? = null
        private val m = Matrix()
        private val vals = FloatArray(9)
        private var minScale = 1f
        private val scaler = ScaleGestureDetector(ctx, object : ScaleGestureDetector.SimpleOnScaleGestureListener() {
            override fun onScale(d: ScaleGestureDetector): Boolean {
                val s = scale(); val target = (s * d.scaleFactor).coerceIn(minScale * 0.9f, minScale * 6f)
                m.postScale(target / s, target / s, d.focusX, d.focusY); clamp(); invalidate(); return true
            }
            override fun onScaleEnd(d: ScaleGestureDetector) { if (scale() < minScale) { fit(); invalidate() } }
        })
        private val taps = android.view.GestureDetector(ctx, object : android.view.GestureDetector.SimpleOnGestureListener() {
            override fun onDown(e: MotionEvent) = true
            override fun onSingleTapConfirmed(e: MotionEvent): Boolean { onTap?.invoke(); return true }
            override fun onDoubleTap(e: MotionEvent): Boolean {
                val s = scale()
                if (s > minScale * 1.05f) fit() else m.postScale(2.5f, 2.5f, e.x, e.y)
                clamp(); invalidate(); return true
            }
            override fun onScroll(a: MotionEvent?, b: MotionEvent, dx: Float, dy: Float): Boolean {
                if (bmp == null || scale() <= minScale * 1.02f) return false
                val before = tx()
                m.postTranslate(-dx, -dy); clamp(); invalidate()
                // At a horizontal edge, let the pager take over.
                val moved = tx() != before
                parent?.requestDisallowInterceptTouchEvent(moved || kotlin.math.abs(dy) > kotlin.math.abs(dx))
                return true
            }
        })
        private val paint = android.graphics.Paint(android.graphics.Paint.FILTER_BITMAP_FLAG)

        fun reset() { bmp = null; invalidate() }
        fun setBitmap(b: Bitmap) { bmp = b; fit(); invalidate() }
        private fun scale(): Float { m.getValues(vals); return vals[Matrix.MSCALE_X] }
        private fun tx(): Float { m.getValues(vals); return vals[Matrix.MTRANS_X] }

        private fun fit() {
            val b = bmp ?: return
            if (width == 0) return
            minScale = min(width.toFloat() / b.width, height.toFloat() / b.height)
            m.reset(); m.postScale(minScale, minScale)
            m.postTranslate((width - b.width * minScale) / 2, (height - b.height * minScale) / 2)
        }

        private fun clamp() {
            val b = bmp ?: return
            val r = RectF(0f, 0f, b.width.toFloat(), b.height.toFloat()); m.mapRect(r)
            val dx = when {
                r.width() <= width -> (width - r.width()) / 2 - r.left
                r.left > 0 -> -r.left
                r.right < width -> width - r.right
                else -> 0f
            }
            val dy = when {
                r.height() <= height -> (height - r.height()) / 2 - r.top
                r.top > 0 -> -r.top
                r.bottom < height -> height - r.bottom
                else -> 0f
            }
            m.postTranslate(dx, dy)
        }

        override fun onSizeChanged(w: Int, h: Int, ow: Int, oh: Int) { fit(); invalidate() }
        override fun onDraw(c: android.graphics.Canvas) { bmp?.let { c.drawBitmap(it, m, paint) } }

        override fun onTouchEvent(e: MotionEvent): Boolean {
            if (bmp == null) return taps.onTouchEvent(e)
            if (e.actionMasked == MotionEvent.ACTION_DOWN) parent?.requestDisallowInterceptTouchEvent(scale() > minScale * 1.02f)
            scaler.onTouchEvent(e)
            if (!scaler.isInProgress) taps.onTouchEvent(e)
            else parent?.requestDisallowInterceptTouchEvent(true)
            return true
        }
    }

    companion object {
        private val pool = Executors.newFixedThreadPool(3)
        private val main = Handler(Looper.getMainLooper())

        fun parse(json: String): List<Photo> = runCatching {
            val a = JSONArray(json)
            (0 until a.length()).map { i ->
                val o = a.getJSONObject(i)
                Photo(o.optString("src"), o.optString("caption"), o.optString("author"), o.optString("licence"),
                    o.optString("licenceUrl"), o.optString("page"))
            }.filter { it.src.startsWith("https://upload.wikimedia.org/") }
        }.getOrDefault(emptyList())

        fun open(ctx: Context, json: String, index: Int) {
            ctx.startActivity(Intent(ctx, PhotoViewerActivity::class.java).putExtra("photos", json).putExtra("index", index))
        }

        /** Larger size first (Commons only serves standard widths, and never above the original), then the size the page used. */
        private fun candidates(src: String): List<String> {
            val big = src.replace(Regex("/\\d+px-([^/]+)$"), "/1280px-$1")
            return if (big != src) listOf(big, src) else listOf(src)
        }

        private fun cacheFile(ctx: Context, url: String): File {
            val d = File(ctx.cacheDir, "photos"); d.mkdirs()
            return File(d, MessageDigest.getInstance("SHA-1").digest(url.toByteArray()).joinToString("") { "%02x".format(it) })
        }

        private fun fetch(ctx: Context, url: String): File? {
            val f = cacheFile(ctx, url)
            if (f.exists() && f.length() > 0) return f
            return try {
                val c = URL(url).openConnection() as HttpURLConnection
                c.connectTimeout = 8000; c.readTimeout = 20000
                c.setRequestProperty("User-Agent", Wiki.userAgent)
                if (c.responseCode != 200) return null
                val tmp = File(f.path + ".part")
                c.inputStream.use { i -> tmp.outputStream().use { o -> i.copyTo(o) } }
                if (tmp.renameTo(f)) f else null
            } catch (e: Exception) { null }
        }

        private fun decode(f: File): Bitmap? {
            val o = BitmapFactory.Options().apply { inJustDecodeBounds = true }
            BitmapFactory.decodeFile(f.path, o)
            var s = 1
            while (max(o.outWidth, o.outHeight) / s > 2560) s *= 2
            return BitmapFactory.decodeFile(f.path, BitmapFactory.Options().apply { inSampleSize = s })
        }

        private fun load(p: Photo, ctx: Context, cb: (Bitmap?) -> Unit) {
            pool.execute {
                var bmp: Bitmap? = null
                for (u in candidates(p.src)) { bmp = fetch(ctx, u)?.let { decode(it) }; if (bmp != null) break }
                main.post { cb(bmp) }
            }
        }
    }

    private fun load(p: Photo, cb: (Bitmap?) -> Unit) = Companion.load(p, applicationContext, cb)
}
