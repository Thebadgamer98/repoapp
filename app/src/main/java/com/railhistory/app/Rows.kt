package com.railhistory.app

import android.app.Activity
import android.content.Context
import android.content.Intent
import android.graphics.Color
import android.graphics.drawable.GradientDrawable
import android.view.LayoutInflater
import android.view.View
import android.view.ViewGroup
import android.widget.EditText
import android.widget.FrameLayout
import android.widget.ImageView
import android.widget.LinearLayout
import android.widget.ProgressBar
import android.widget.TextView
import androidx.appcompat.app.AlertDialog
import androidx.recyclerview.widget.RecyclerView
import java.time.LocalDate
import java.time.format.DateTimeFormatter

private val PALETTE = intArrayOf(
    0xFF8A3B12.toInt(), 0xFF2F5F8A.toInt(), 0xFF4D7C4F.toInt(), 0xFF7A4F8A.toInt(),
    0xFFB5651D.toInt(), 0xFF3F6E73.toInt(), 0xFF8C6D1F.toInt(), 0xFF9A3B4F.toInt(),
)

fun regionColor(region: String): Int = PALETTE[Math.floorMod(region.hashCode(), PALETTE.size)]

sealed class Row {
    data class Header(val text: String, val small: Boolean = false) : Row()
    data class Empty(val text: String) : Row()
    /** Article row: title, short description, optional list tags / text snippet / progress, thumbnail at right. */
    data class Item(
        val a: Article,
        val via: String = "feed",
        val tags: String? = null,
        val extra: CharSequence? = null,
        val viaIcon: Int = 0,
        val pct: Int = 0,
    ) : Row()
    /** Any layout, bound by the caller. */
    class Custom(val layout: Int, val bind: (View) -> Unit) : Row()
}

fun action(text: String, onClick: () -> Unit) = Row.Custom(R.layout.item_action) { v ->
    (v as TextView).text = text
    v.setOnClickListener { onClick() }
}

class RowAdapter(
    private val onClick: (Article, String) -> Unit,
    private val onLongClick: (Article, String) -> Unit,
) : RecyclerView.Adapter<RecyclerView.ViewHolder>() {
    private var rows: List<Row> = emptyList()

    fun submit(r: List<Row>) { rows = r; notifyDataSetChanged() }

    override fun getItemCount() = rows.size

    override fun getItemViewType(position: Int) = when (val r = rows[position]) {
        is Row.Header -> 0
        is Row.Empty -> 1
        is Row.Item -> 2
        is Row.Custom -> r.layout
    }

    override fun onCreateViewHolder(parent: ViewGroup, viewType: Int): RecyclerView.ViewHolder {
        val inf = LayoutInflater.from(parent.context)
        val layout = when (viewType) { 0, 1 -> R.layout.item_header; 2 -> R.layout.item_row; else -> viewType }
        return object : RecyclerView.ViewHolder(inf.inflate(layout, parent, false)) {}
    }

    override fun onBindViewHolder(holder: RecyclerView.ViewHolder, position: Int) {
        val v = holder.itemView
        when (val r = rows[position]) {
            is Row.Header -> (v as TextView).apply {
                text = r.text
                textSize = if (r.small) 13f else 19f
                setTextColor(context.getColor(if (r.small) R.color.muted else R.color.ink))
            }
            is Row.Empty -> (v as TextView).apply {
                text = r.text; textSize = 15f; setTextColor(context.getColor(R.color.muted))
            }
            is Row.Item -> bindItem(v, r)
            is Row.Custom -> r.bind(v)
        }
    }

    private fun bindItem(v: View, r: Row.Item) {
        val a = r.a
        bindThumb(v.findViewById(R.id.tile), v.findViewById(R.id.thumb), a, 12f)
        v.findViewById<TextView>(R.id.title).text = a.title
        v.findViewById<TextView>(R.id.desc).text = a.subtitle
        v.findViewById<TextView>(R.id.extra).apply {
            text = r.extra
            visibility = if (r.extra.isNullOrEmpty()) View.GONE else View.VISIBLE
        }
        v.findViewById<TextView>(R.id.tags).apply {
            text = r.tags
            visibility = if (r.tags.isNullOrEmpty()) View.GONE else View.VISIBLE
        }
        v.findViewById<ImageView>(R.id.viaIcon).apply {
            if (r.viaIcon != 0) { setImageResource(r.viaIcon); visibility = View.VISIBLE } else visibility = View.GONE
        }
        v.findViewById<ProgressBar>(R.id.progress).apply {
            if (r.pct > 0) { visibility = View.VISIBLE; progress = r.pct } else visibility = View.GONE
        }
        val root = v.findViewById<View>(R.id.rowRoot)
        root.setOnClickListener { onClick(a, r.via) }
        root.setOnLongClickListener { onLongClick(a, r.via); true }
    }
}

/** Lead-image thumbnail with rounded corners, or the region-coloured letter tile when there is none. */
fun bindThumb(tile: TextView, thumb: ImageView, a: Article, radiusDp: Float) {
    val dp = tile.resources.displayMetrics.density
    val bg = GradientDrawable()
    bg.cornerRadius = radiusDp * dp
    bg.setColor(regionColor(a.region))
    tile.background = bg
    tile.text = a.title.firstOrNull { it.isLetterOrDigit() }?.uppercase() ?: "R"
    val bmp = Thumbs.load(tile.context, a)
    if (bmp != null) {
        thumb.background = GradientDrawable().apply { cornerRadius = radiusDp * dp; setColor(Color.TRANSPARENT) }
        thumb.clipToOutline = true
        thumb.setImageBitmap(bmp)
        thumb.visibility = View.VISIBLE
        tile.text = ""
    } else {
        thumb.setImageDrawable(null)
        thumb.visibility = View.GONE
    }
}

/** A row of up to three small thumbnails for list and category rows. */
fun bindMosaic(box: LinearLayout, articles: List<Article>) {
    box.removeAllViews()
    val dp = box.resources.displayMetrics.density
    for (a in articles.take(3)) {
        val f = FrameLayout(box.context)
        val lp = LinearLayout.LayoutParams((40 * dp).toInt(), (40 * dp).toInt())
        lp.marginStart = (4 * dp).toInt()
        f.layoutParams = lp
        val tile = TextView(box.context).apply {
            gravity = android.view.Gravity.CENTER; setTextColor(Color.WHITE); textSize = 15f
            typeface = android.graphics.Typeface.SERIF
        }
        val img = ImageView(box.context).apply { scaleType = ImageView.ScaleType.CENTER_CROP; visibility = View.GONE }
        f.addView(tile, FrameLayout.LayoutParams(-1, -1))
        f.addView(img, FrameLayout.LayoutParams(-1, -1))
        bindThumb(tile, img, a, 8f)
        box.addView(f)
    }
}

fun shareArticle(act: Activity, a: Article) {
    val text = "${a.title}: ${a.subtitle}\n\n${Catalog.lead(act, a)}\n\nFrom the Railway History app."
    val send = Intent(Intent.ACTION_SEND).setType("text/plain")
        .putExtra(Intent.EXTRA_SUBJECT, a.title).putExtra(Intent.EXTRA_TEXT, text)
    act.startActivity(Intent.createChooser(send, "Share article"))
}

private val LONG_DAY = DateTimeFormatter.ofPattern("MMMM d, yyyy")

fun dayLabel(d: LocalDate, today: LocalDate = LocalDate.now()): String = when (d) {
    today -> "Today"
    today.minusDays(1) -> "Yesterday"
    else -> d.format(LONG_DAY)
}

fun formatDuration(seconds: Long): String {
    val m = seconds / 60
    return if (m >= 60) "${m / 60}h ${m % 60}m" else "${m}m"
}

/** Add-to-reading-list dialog: tick the lists the article belongs to, or make a new one. */
fun pickLists(ctx: Context, articleId: String, onDone: () -> Unit) {
    val lists = Lists(ctx)
    val all = lists.all()
    val names = all.keys.toList()
    if (names.isEmpty()) { newListDialog(ctx, articleId, onDone); return }
    val checked = BooleanArray(names.size) { all[names[it]]!!.contains(articleId) }
    AlertDialog.Builder(ctx)
        .setTitle("Add to reading list")
        .setMultiChoiceItems(names.toTypedArray(), checked) { _, i, on -> checked[i] = on }
        .setPositiveButton("Done") { _, _ ->
            names.forEachIndexed { i, n -> if (checked[i]) lists.add(n, articleId) else lists.remove(n, articleId) }
            onDone()
        }
        .setNeutralButton("New list…") { _, _ -> newListDialog(ctx, articleId, onDone) }
        .setNegativeButton("Cancel", null)
        .show()
}

fun newListDialog(ctx: Context, articleId: String?, onDone: () -> Unit) {
    val input = EditText(ctx).apply { hint = "List name"; setSingleLine() }
    val pad = (20 * ctx.resources.displayMetrics.density).toInt()
    val box = FrameLayout(ctx).apply { setPadding(pad, pad / 2, pad, 0); addView(input) }
    AlertDialog.Builder(ctx)
        .setTitle("New reading list")
        .setView(box)
        .setPositiveButton("Create") { _, _ ->
            val l = Lists(ctx)
            val n = input.text.toString().trim()
            if (l.create(n) && articleId != null) l.add(n, articleId)
            onDone()
        }
        .setNegativeButton("Cancel", null)
        .show()
}
