package com.railhistory.app

import android.content.Context

class Store(ctx: Context) {
    private val sp = ctx.applicationContext.getSharedPreferences("rh", Context.MODE_PRIVATE)

    fun bookmarks(): Set<String> = HashSet(sp.getStringSet("bm", emptySet()) ?: emptySet())

    fun isBookmarked(id: String) = bookmarks().contains(id)

    fun toggleBookmark(id: String): Boolean {
        val s = HashSet(bookmarks())
        val now = if (s.contains(id)) { s.remove(id); false } else { s.add(id); true }
        sp.edit().putStringSet("bm", s).putLong("sat_$id", if (now) System.currentTimeMillis() else 0L).apply()
        return now
    }

    fun readSet(): Set<String> = HashSet(sp.getStringSet("read", emptySet()) ?: emptySet())

    fun markRead(id: String) {
        val s = HashSet(readSet()); s.add(id)
        sp.edit().putStringSet("read", s).putString("last", id).apply()
    }

    fun last(): String? = sp.getString("last", null)

    fun saveScroll(id: String, y: Int, pct: Float) {
        sp.edit().putInt("y_$id", y).putFloat("p_$id", pct).apply()
    }

    fun scrollY(id: String) = sp.getInt("y_$id", 0)
    fun scrollPct(id: String) = sp.getFloat("p_$id", 0f)

    var textZoom: Int
        get() = sp.getInt("zoom", 100)
        set(v) { sp.edit().putInt("zoom", v).apply() }

    /** When the article was saved (0 for saves made before this was recorded). */
    fun savedAt(id: String) = sp.getLong("sat_$id", 0L)

    /** Search History shows only visits after this time ("clear history"); the reading log itself is kept. */
    var historyClearedAt: Long
        get() = sp.getLong("histClear", 0L)
        set(v) { sp.edit().putLong("histClear", v).apply() }

    fun recentSearches(): List<String> =
        (sp.getString("recentQ", "") ?: "").split('\n').filter { it.isNotBlank() }

    fun addSearch(q: String) {
        val t = q.trim()
        if (t.length < 2) return
        val l = (listOf(t) + recentSearches().filter { !it.equals(t, true) }).take(12)
        sp.edit().putString("recentQ", l.joinToString("\n")).apply()
    }

    fun clearSearches() { sp.edit().remove("recentQ").apply() }

    /** Reading options (see Reading.kt). */
    var font: Int
        get() = sp.getInt("font", 0)
        set(v) { sp.edit().putInt("font", v).apply() }
    var lineSpacing: Int
        get() = sp.getInt("lineSp", 1)
        set(v) { sp.edit().putInt("lineSp", v).apply() }
    var pageWidth: Int
        get() = sp.getInt("pageW", 1)
        set(v) { sp.edit().putInt("pageW", v).apply() }
    var justify: Boolean
        get() = sp.getBoolean("justify", false)
        set(v) { sp.edit().putBoolean("justify", v).apply() }

    /** 0 follow the system, 1 light, 2 dark, 3 sepia, 4 black (AMOLED). */
    var themeMode: Int
        get() = sp.getInt("theme", 0)
        set(v) { sp.edit().putInt("theme", v).apply() }

    fun setBookmarks(ids: Set<String>) {
        val now = System.currentTimeMillis()
        val e = sp.edit().putStringSet("bm", HashSet(ids))
        for (id in ids) if (sp.getLong("sat_$id", 0L) == 0L) e.putLong("sat_$id", now)
        e.apply()
    }
}
