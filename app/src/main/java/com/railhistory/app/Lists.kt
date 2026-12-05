package com.railhistory.app

import android.content.Context
import org.json.JSONArray
import org.json.JSONObject

/** Named reading lists, stored locally in the same preferences as bookmarks. Order is creation order. */
class Lists(ctx: Context) {
    private val sp = ctx.applicationContext.getSharedPreferences("rh", Context.MODE_PRIVATE)

    fun all(): LinkedHashMap<String, MutableList<String>> {
        val out = LinkedHashMap<String, MutableList<String>>()
        val o = runCatching { JSONObject(sp.getString("lists", "{}") ?: "{}") }.getOrDefault(JSONObject())
        for (k in o.keys()) {
            val a = o.getJSONArray(k)
            out[k] = MutableList(a.length()) { a.getString(it) }
        }
        return out
    }

    private fun save(m: Map<String, List<String>>) {
        val o = JSONObject()
        for ((k, v) in m) o.put(k, JSONArray(v))
        sp.edit().putString("lists", o.toString()).apply()
    }

    fun create(name: String): Boolean {
        val n = name.trim()
        if (n.isEmpty()) return false
        val m = all()
        if (m.keys.any { it.equals(n, true) }) return false
        m[n] = ArrayList(); save(m); return true
    }

    fun rename(old: String, new: String) {
        val n = new.trim()
        if (n.isEmpty()) return
        val m = all()
        val ids = m[old] ?: return
        val out = LinkedHashMap<String, MutableList<String>>()
        for ((k, v) in m) if (k == old) out[n] = ids else out[k] = v
        save(out)
    }

    fun delete(name: String) { val m = all(); m.remove(name); save(m) }

    fun add(name: String, id: String) {
        val m = all(); val l = m[name] ?: return
        if (!l.contains(id)) { l.add(id); save(m) }
    }

    fun remove(name: String, id: String) {
        val m = all(); if (m[name]?.remove(id) == true) save(m)
    }

    fun listsOf(id: String): List<String> = all().filter { it.value.contains(id) }.keys.toList()
}
