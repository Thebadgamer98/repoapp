package com.railhistory.app

import android.content.Context

class Store(ctx: Context) {
    private val sp = ctx.applicationContext.getSharedPreferences("rh", Context.MODE_PRIVATE)

    fun bookmarks(): Set<String> = HashSet(sp.getStringSet("bm", emptySet()) ?: emptySet())

    fun isBookmarked(id: String) = bookmarks().contains(id)

    fun toggleBookmark(id: String): Boolean {
        val s = HashSet(bookmarks())
        val now = if (s.contains(id)) { s.remove(id); false } else { s.add(id); true }
        sp.edit().putStringSet("bm", s).apply()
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
}
