package com.railhistory.app

import android.os.Bundle
import androidx.fragment.app.Fragment

/** The Places tab: the map fragment, without its back arrow (the bottom bar is the way out). */
object PlacesTab {
    fun create(): Fragment = PlacesFragment().apply { arguments = Bundle().apply { putBoolean("showBack", false) } }
}
