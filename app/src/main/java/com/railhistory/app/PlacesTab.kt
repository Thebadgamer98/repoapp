package com.railhistory.app

import androidx.fragment.app.Fragment

/**
 * The Places tab. Until the map lands this shows a placeholder; the Places work replaces
 * create() with the real map fragment and nothing else in the shell changes.
 */
object PlacesTab {
    fun create(): Fragment = PlacesPlaceholderFragment()
}

class PlacesPlaceholderFragment : Fragment(R.layout.fragment_placeholder)
