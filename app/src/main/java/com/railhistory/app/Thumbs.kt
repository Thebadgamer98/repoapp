package com.railhistory.app

import android.content.Context
import android.content.res.Configuration
import android.graphics.Bitmap
import android.graphics.BitmapFactory

/** Lead-image thumbnails from assets/lead, light or dark to match the current theme. */
object Thumbs {
    private val cache = HashMap<String, Bitmap?>()

    fun isNight(ctx: Context) =
        (ctx.resources.configuration.uiMode and Configuration.UI_MODE_NIGHT_MASK) == Configuration.UI_MODE_NIGHT_YES

    fun load(ctx: Context, a: Article): Bitmap? {
        val path = (if (isNight(ctx)) a.thumbDark ?: a.thumb else a.thumb) ?: return null
        return synchronized(cache) {
            cache.getOrPut(path) {
                runCatching { ctx.assets.open(path).use { BitmapFactory.decodeStream(it) } }.getOrNull()
            }
        }
    }
}
