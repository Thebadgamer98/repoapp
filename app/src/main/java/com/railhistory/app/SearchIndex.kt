package com.railhistory.app

import android.content.ContentValues
import android.content.Context
import android.database.sqlite.SQLiteDatabase
import java.io.File

/**
 * Offline full-text index over the article bodies. Built on the device the first time it is
 * needed after an install or update (a few seconds, off the main thread), into search.db,
 * using SQLite FTS4. Nothing leaves the device.
 */
object SearchIndex {
    data class Hit(val id: String, val snippet: String)

    @Volatile private var db: SQLiteDatabase? = null
    @Volatile var ready = false
        private set
    private var building = false
    private val waiting = ArrayList<() -> Unit>()

    /** Starts (or finishes) the index build; onReady runs on the main thread when it can be queried. */
    fun ensure(ctx: Context, onReady: () -> Unit = {}) {
        val app = ctx.applicationContext
        synchronized(this) {
            if (ready) { onReady(); return }
            waiting.add(onReady)
            if (building) return
            building = true
        }
        Thread {
            val d = runCatching { openOrBuild(app) }.getOrNull()
            android.os.Handler(android.os.Looper.getMainLooper()).post {
                synchronized(this) {
                    db = d; ready = d != null; building = false
                    val w = ArrayList(waiting); waiting.clear()
                    w.forEach { it() }
                }
            }
        }.start()
    }

    private fun openOrBuild(ctx: Context): SQLiteDatabase {
        val stamp = ctx.packageManager.getPackageInfo(ctx.packageName, 0).let {
            @Suppress("DEPRECATION") it.versionCode.toString()
        }
        val file = File(ctx.filesDir, "search.db")
        val stampFile = File(ctx.filesDir, "search.stamp")
        if (file.exists() && stampFile.exists() && stampFile.readText() == stamp) {
            return SQLiteDatabase.openDatabase(file.path, null, SQLiteDatabase.OPEN_READONLY)
        }
        file.delete()
        val d = SQLiteDatabase.openOrCreateDatabase(file, null)
        d.execSQL("CREATE VIRTUAL TABLE docs USING fts4(id, title, body, notindexed=id, tokenize=unicode61)")
        d.beginTransaction()
        try {
            for (a in Catalog.load(ctx)) {
                val html = runCatching { ctx.assets.open("articles/${a.id}.html").bufferedReader().use { it.readText() } }
                    .getOrDefault("")
                val v = ContentValues()
                v.put("id", a.id); v.put("title", a.title); v.put("body", plainText(html))
                d.insert("docs", null, v)
            }
            d.setTransactionSuccessful()
        } finally { d.endTransaction() }
        d.close()
        stampFile.writeText(stamp)
        return SQLiteDatabase.openDatabase(file.path, null, SQLiteDatabase.OPEN_READONLY)
    }

    private val SCRIPT = Regex("(?is)<(script|style)[^>]*>.*?</\\1>")
    private val TAG = Regex("(?s)<[^>]*>")
    private val WS = Regex("\\s+")

    fun plainText(html: String): String {
        var t = SCRIPT.replace(html, " ")
        t = TAG.replace(t, " ")
        t = t.replace("&nbsp;", " ").replace("&amp;", "&").replace("&lt;", "<").replace("&gt;", ">")
            .replace("&quot;", "\"").replace("&#39;", "'").replace("&ndash;", "–").replace("&mdash;", "—")
        t = Regex("&#(\\d+);").replace(t) { m -> m.groupValues[1].toIntOrNull()?.let { String(Character.toChars(it)) } ?: " " }
        return WS.replace(t, " ").trim()
    }

    /** Words of the query as FTS tokens (letters and digits only, last one as a prefix). */
    fun ftsQuery(q: String): String? {
        val words = q.lowercase().split(Regex("[^\\p{L}\\p{Nd}]+")).filter { it.isNotEmpty() }
        if (words.isEmpty()) return null
        return words.joinToString(" ") { "$it*" }
    }

    /** Snippets wrap matches in \u0001 and \u0002; callers turn those into bold. */
    fun search(q: String, limit: Int = 25): List<Hit> {
        val d = db ?: return emptyList()
        val m = ftsQuery(q) ?: return emptyList()
        val out = ArrayList<Hit>()
        runCatching {
            d.rawQuery(
                "SELECT id, snippet(docs, '\u0001', '\u0002', '…', 2, 22) FROM docs WHERE docs MATCH ? LIMIT ?",
                arrayOf(m, limit.toString())
            ).use { c -> while (c.moveToNext()) out.add(Hit(c.getString(0), c.getString(1) ?: "")) }
        }
        return out
    }
}
