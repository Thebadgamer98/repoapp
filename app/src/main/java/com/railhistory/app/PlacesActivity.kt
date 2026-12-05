package com.railhistory.app

import android.content.Context
import android.content.Intent
import android.os.Bundle
import android.widget.FrameLayout
import androidx.appcompat.app.AppCompatActivity

/**
 * Hosts [PlacesFragment] on its own. Used by each article's map button until the Places tab is in the
 * bottom navigation, and by the emulator screenshot job:
 * adb shell am start -n <pkg>/com.railhistory.app.PlacesActivity --es sheet tacoma-rail --es mode list --es q derby
 */
class PlacesActivity : AppCompatActivity() {
    override fun onCreate(savedInstanceState: Bundle?) {
        super.onCreate(savedInstanceState)
        val root = FrameLayout(this).apply { id = R.id.placesHost }
        setContentView(root)
        if (savedInstanceState == null) {
            val f = PlacesFragment()
            f.arguments = Bundle(intent.extras ?: Bundle()).apply { putBoolean("showBack", true) }
            supportFragmentManager.beginTransaction().replace(R.id.placesHost, f).commit()
        }
    }

    companion object {
        fun open(ctx: Context, focusId: String? = null) {
            val i = Intent(ctx, PlacesActivity::class.java)
            if (focusId != null) i.putExtra("focus", focusId)
            ctx.startActivity(i)
        }
    }
}
