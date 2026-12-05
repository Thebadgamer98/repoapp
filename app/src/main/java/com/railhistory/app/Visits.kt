package com.railhistory.app

import android.content.ContentValues
import android.content.Context
import android.database.sqlite.SQLiteDatabase
import android.database.sqlite.SQLiteOpenHelper

/**
 * Local reading log (never leaves the device). One row per article opening, with the
 * seconds the reader was in the foreground and actually being read, and how the article
 * was reached. Feeds the future Activity tab, Search history, "For you" and "Most read".
 *
 * via: feed | continue | search | saved | random | link | map
 * detail: the search query for "search", the article the link was in for "link".
 */
class Visits private constructor(ctx: Context) :
    SQLiteOpenHelper(ctx.applicationContext, "reading.db", null, 1) {

    override fun onCreate(db: SQLiteDatabase) {
        db.execSQL(
            "CREATE TABLE visits (_id INTEGER PRIMARY KEY AUTOINCREMENT, article TEXT NOT NULL, " +
                "openedAt INTEGER NOT NULL, seconds INTEGER NOT NULL DEFAULT 0, via TEXT NOT NULL, detail TEXT)"
        )
        db.execSQL("CREATE INDEX visits_opened ON visits(openedAt)")
        db.execSQL("CREATE INDEX visits_article ON visits(article)")
    }

    override fun onUpgrade(db: SQLiteDatabase, oldVersion: Int, newVersion: Int) {}

    fun start(article: String, via: String, detail: String?): Long {
        val v = ContentValues()
        v.put("article", article)
        v.put("openedAt", System.currentTimeMillis())
        v.put("via", via)
        if (detail != null) v.put("detail", detail)
        return writableDatabase.insert("visits", null, v)
    }

    fun setSeconds(rowId: Long, seconds: Long) {
        if (rowId < 0) return
        val v = ContentValues()
        v.put("seconds", seconds)
        writableDatabase.update("visits", v, "_id = ?", arrayOf(rowId.toString()))
    }

    data class Visit(val article: String, val openedAt: Long, val seconds: Long, val via: String, val detail: String?)

    fun recent(limit: Int = 50): List<Visit> {
        val out = ArrayList<Visit>()
        readableDatabase.rawQuery(
            "SELECT article, openedAt, seconds, via, detail FROM visits ORDER BY openedAt DESC LIMIT ?",
            arrayOf(limit.toString())
        ).use { c ->
            while (c.moveToNext()) out.add(Visit(c.getString(0), c.getLong(1), c.getLong(2), c.getString(3), c.getString(4)))
        }
        return out
    }

    /** Every visit since the given time (epoch ms), newest first. */
    fun since(since: Long): List<Visit> {
        val out = ArrayList<Visit>()
        readableDatabase.rawQuery(
            "SELECT article, openedAt, seconds, via, detail FROM visits WHERE openedAt >= ? ORDER BY openedAt DESC",
            arrayOf(since.toString())
        ).use { c ->
            while (c.moveToNext()) out.add(Visit(c.getString(0), c.getLong(1), c.getLong(2), c.getString(3), c.getString(4)))
        }
        return out
    }

    /** Most-read articles (by seconds, then visits) over all time. */
    fun mostRead(limit: Int): List<String> {
        val out = ArrayList<String>()
        readableDatabase.rawQuery(
            "SELECT article FROM visits GROUP BY article ORDER BY SUM(seconds) DESC, COUNT(*) DESC LIMIT ?",
            arrayOf(limit.toString())
        ).use { c -> while (c.moveToNext()) out.add(c.getString(0)) }
        return out
    }

    /** Sample visits for emulator screenshots only (rh.seed hook); skipped if a log already exists. */
    fun seedSample(ids: List<String>) {
        if (ids.isEmpty() || recent(5).size > 3) return
        val now = System.currentTimeMillis()
        val day = 24L * 3600 * 1000
        val vias = listOf("feed", "search", "link", "saved", "random")
        for (i in 0 until 14) {
            val v = ContentValues()
            v.put("article", ids[i % ids.size])
            v.put("openedAt", now - (i * 2L + (i % 3)) * day / 2 - i * 3600_000L)
            v.put("seconds", 120L + (i * 97L) % 900)
            v.put("via", vias[i % vias.size])
            if (vias[i % vias.size] == "search") v.put("detail", "tramway")
            writableDatabase.insert("visits", null, v)
        }
    }

    /** Total reading seconds since the given time (epoch ms). */
    fun secondsSince(since: Long): Long =
        readableDatabase.rawQuery("SELECT COALESCE(SUM(seconds), 0) FROM visits WHERE openedAt >= ?", arrayOf(since.toString()))
            .use { c -> if (c.moveToFirst()) c.getLong(0) else 0L }

    companion object {
        @Volatile private var inst: Visits? = null
        fun get(ctx: Context): Visits = inst ?: synchronized(this) { inst ?: Visits(ctx).also { inst = it } }
    }
}

/**
 * Counts reading time while the reader is in the foreground. A stretch with no touch or
 * scroll for more than IDLE_MS stops counting at IDLE_MS after the last interaction, so a
 * phone left open on an article does not inflate the total.
 */
class ReadingClock(private val now: () -> Long) {
    private var segStart = -1L
    private var lastTouch = 0L
    var totalMs = 0L
        private set

    fun resume() { val t = now(); segStart = t; lastTouch = t }

    fun touch() {
        if (segStart < 0) return
        val t = now()
        if (t - lastTouch > IDLE_MS) {
            totalMs += lastTouch + IDLE_MS - segStart
            segStart = t
        }
        lastTouch = t
    }

    fun pause() {
        if (segStart < 0) return
        val t = now()
        totalMs += minOf(t, lastTouch + IDLE_MS) - segStart
        segStart = -1
    }

    companion object { const val IDLE_MS = 5 * 60 * 1000L }
}
