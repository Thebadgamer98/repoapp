package com.railhistory.app

import android.Manifest
import android.annotation.SuppressLint
import android.content.Context
import android.content.pm.PackageManager
import android.graphics.Color
import android.graphics.drawable.GradientDrawable
import android.location.Location
import android.location.LocationListener
import android.location.LocationManager
import android.os.Bundle
import android.os.Handler
import android.os.Looper
import android.text.Editable
import android.text.TextWatcher
import android.view.LayoutInflater
import android.view.View
import android.view.ViewGroup
import android.view.inputmethod.InputMethodManager
import android.widget.EditText
import android.widget.ImageView
import android.widget.TextView
import android.widget.Toast
import androidx.activity.result.contract.ActivityResultContracts
import androidx.appcompat.app.AlertDialog
import androidx.core.content.ContextCompat
import androidx.fragment.app.Fragment
import androidx.recyclerview.widget.LinearLayoutManager
import androidx.recyclerview.widget.RecyclerView

/** One row in the Places list or search results: an article, or a place named inside one. */
sealed class PRow {
    data class Art(val a: Article, val km: Double?) : PRow()
    data class Pl(val a: Article, val p: Place, val km: Double?) : PRow()
}

/**
 * The Places tab (Gameplan 2, section 3.6), self-contained so the tab shell can host it as-is.
 * Arguments: "focus" = article id to centre on, "showBack" = show a back arrow (standalone use).
 * Everything here runs offline; the only optional extra is the phone's own location.
 */
class PlacesFragment : Fragment(R.layout.fragment_places) {
    private lateinit var map: PlacesMapView
    private lateinit var search: EditText
    private lateinit var list: RecyclerView
    private lateinit var results: RecyclerView
    private lateinit var empty: TextView
    private lateinit var tabMap: TextView
    private lateinit var tabList: TextView
    private lateinit var clear: View
    private lateinit var articles: List<Article>
    private val listAdapter = PlaceRowAdapter { open(it) }
    private val resultsAdapter = PlaceRowAdapter { open(it) }
    private var listMode = false
    private var me: Location? = null

    private val locPerm = registerForActivityResult(ActivityResultContracts.RequestMultiplePermissions()) { grants ->
        if (grants.values.any { it }) locate() else toast("Location permission is off. The map still works without it.")
    }

    override fun onViewCreated(v: View, saved: Bundle?) {
        articles = spatial(requireContext())
        map = v.findViewById(R.id.placesMap)
        search = v.findViewById(R.id.placesSearch)
        list = v.findViewById(R.id.placesList)
        results = v.findViewById(R.id.placesResults)
        empty = v.findViewById(R.id.placesEmpty)
        tabMap = v.findViewById(R.id.tabMap)
        tabList = v.findViewById(R.id.tabList)
        clear = v.findViewById(R.id.placesClear)

        list.layoutManager = LinearLayoutManager(requireContext()); list.adapter = listAdapter
        results.layoutManager = LinearLayoutManager(requireContext()); results.adapter = resultsAdapter

        map.setData(articles)
        map.onArticle = { showSheet(it, null, null) }
        map.onPlace = { a, p -> showSheet(a, p.section, p.name) }
        map.onSettlement = { n, la, lo -> activity?.let { SettlementSheet.show(it, n, la, lo, articles) } }

        if (arguments?.getBoolean("showBack") == true) {
            v.findViewById<View>(R.id.placesBack).apply { visibility = View.VISIBLE; setOnClickListener { requireActivity().finish() } }
        }
        tabMap.setOnClickListener { setMode(false) }
        tabList.setOnClickListener { setMode(true) }
        v.findViewById<View>(R.id.btnLocate).setOnClickListener { locate() }
        v.findViewById<View>(R.id.btnInfo).setOnClickListener { showInfo() }
        MapTiles.onNeedStorage = { askStorage() }
        dlBtn = v.findViewById(R.id.btnDownload); dlBanner = v.findViewById(R.id.dlBanner)
        dlBtn.setOnClickListener { MapDownloadUi.open(requireActivity()) { updateDownload() } }
        dlBanner.setOnClickListener { MapDownloadUi.open(requireActivity()) { updateDownload() } }
        v.findViewById<View>(R.id.btnLayers).apply { visibility = View.VISIBLE; setOnClickListener { showLayers() } }
        setupLegend(v)
        clear.setOnClickListener { search.setText(""); hideKeyboard() }
        search.addTextChangedListener(object : TextWatcher {
            override fun beforeTextChanged(s: CharSequence?, st: Int, c: Int, a: Int) {}
            override fun onTextChanged(s: CharSequence?, st: Int, b: Int, c: Int) {}
            override fun afterTextChanged(s: Editable?) = onQuery(s?.toString()?.trim() ?: "")
        })

        val focus = arguments?.getString("focus")?.let { id -> articles.firstOrNull { it.id == id } }
        if (focus != null) { map.focusArticle(focus, false); map.selectedId = focus.id } else map.fitArticles()
        if (focus != null && StreetLayer.hasRegion(requireContext(), focus.id)) map.enableRegion(focus.id)
        if (arguments?.getBoolean("street") == true) {
            // Test: offline street-level map of San Francisco, for comparing with the coasts-and-borders basemap.
            map.enableStreets()
            map.focusPoint(37.775, -122.435, (arguments?.getFloat("z", 13.2f) ?: 13.2f).toDouble())
        }
        // Screenshot hook: --es rl 11110 = rail, roads, water, built-up, population switches (region maps).
        arguments?.getString("rl")?.takeIf { it.length == 5 && map.hasRegion }?.forEachIndexed { i, ch -> map.setLayer(i, ch == '1') }
        // Screenshot hook: --es at lat,lon --ef z N (region maps).
        arguments?.getString("at")?.split(",")?.takeIf { it.size == 2 }?.let { map.focusPoint(it[0].toDouble(), it[1].toDouble(), (arguments?.getFloat("z", 9f) ?: 9f).toDouble()) }
        setMode(arguments?.getString("mode") == "list")
        arguments?.getString("q")?.let { search.setText(it) }
        // Screenshot hook: --es settlement "Name,lat,lon" opens the town popup (the CI emulator cannot tap a map label reliably).
        arguments?.getString("settlement")?.split(",")?.takeIf { it.size == 3 }?.let { p -> SettlementSheet.show(requireActivity(), p[0], p[1].toDouble(), p[2].toDouble(), articles, arguments?.getInt("settlementPage", 0) ?: 0) }
        arguments?.getString("sheet")?.let { id -> articles.firstOrNull { it.id == id }?.let { map.focusArticle(it, false); showSheet(it, null, null) } }
    }

    private lateinit var dlBtn: View
    private lateinit var dlBanner: TextView
    private val dlHandler = Handler(Looper.getMainLooper())
    private val dlTick = object : Runnable { override fun run() { updateDownload(); dlHandler.postDelayed(this, 1500) } }

    /** Shows the "Download all map data" button and, while a download is queued, a banner with its progress. */
    private fun updateDownload() {
        val a = activity ?: return
        MapDownload.refresh(a)
        val txt = MapDownloadUi.summary(a)
        dlBanner.visibility = if (txt.isEmpty() || listMode) View.GONE else View.VISIBLE
        dlBanner.text = txt + "  ·  tap for options"
        dlBtn.visibility = if (listMode) View.GONE else View.VISIBLE
    }

    override fun onPause() { super.onPause(); dlHandler.removeCallbacks(dlTick) }

    private fun setMode(asList: Boolean) {
        listMode = asList
        map.visibility = if (asList) View.GONE else View.VISIBLE
        list.visibility = if (asList) View.VISIBLE else View.GONE
        styleTab(tabMap, !asList); styleTab(tabList, asList)
        if (asList) fillList()
    }

    private fun styleTab(t: TextView, on: Boolean) {
        t.setBackgroundResource(if (on) R.drawable.bg_chip_on else R.drawable.bg_chip)
        t.setTextColor(if (on) Color.WHITE else requireContext().getColor(R.color.ink))
    }

    private fun km(a: Article): Double? {
        val l = me ?: return null
        return distanceKm(l.latitude, l.longitude, a.lat ?: return null, a.lon ?: return null)
    }

    private fun fillList() {
        val rows = articles.map { PRow.Art(it, km(it)) }
        listAdapter.submit(if (me != null) rows.sortedBy { it.km } else rows.sortedBy { it.a.title.lowercase() })
    }

    private fun onQuery(q: String) {
        clear.visibility = if (q.isEmpty()) View.INVISIBLE else View.VISIBLE
        if (q.isEmpty()) { results.visibility = View.GONE; empty.visibility = View.GONE; return }
        val words = q.lowercase().split(" ").filter { it.isNotEmpty() }
        val rows = ArrayList<PRow>()
        articles.filter { a -> words.all { a.haystack.contains(it) } }.sortedBy { it.title.lowercase() }
            .forEach { rows.add(PRow.Art(it, km(it))) }
        for (a in articles) for (p in a.places) {
            val n = p.name.lowercase()
            if (words.all { n.contains(it) }) rows.add(PRow.Pl(a, p, me?.let { l -> distanceKm(l.latitude, l.longitude, p.lat, p.lon) }))
        }
        resultsAdapter.submit(rows)
        results.visibility = View.VISIBLE
        empty.visibility = if (rows.isEmpty()) View.VISIBLE else View.GONE
    }

    private fun open(r: PRow) {
        hideKeyboard()
        val a = if (r is PRow.Art) r.a else (r as PRow.Pl).a
        search.setText("")
        setMode(false)
        if (r is PRow.Pl) {
            map.focusPoint(r.p.lat, r.p.lon, 10.0)
            showSheet(a, r.p.section, r.p.name)
        } else {
            map.focusArticle(a)
            showSheet(a, null, null)
        }
    }

    private fun showSheet(a: Article, anchor: String?, detail: String?) {
        val act = activity ?: return
        map.selectedId = a.id
        val dlg = ArticleSheet.show(act, a, "places", detail, anchor)
        // Meta line: distance when the phone's location is on, otherwise region and years.
        km(a)?.let { d -> dlg.findViewById<TextView>(R.id.sheetMeta)?.text = formatDistance(d) + " · " + a.region }
        dlg.setOnDismissListener { map.selectedId = null }
    }

    override fun onResume() {
        super.onResume()
        MapTiles.migrate(requireContext())
        MapDownload.resumeIfNeeded(requireContext()); dlHandler.post(dlTick)
    }

    /** Offers once to keep map data in a folder that survives reinstalling (needs "All files access"). */
    private fun askStorage() {
        val ctx = context ?: return
        if (android.os.Build.VERSION.SDK_INT < 30 || MapTiles.persistent()) return
        val sp = ctx.getSharedPreferences("rh", android.content.Context.MODE_PRIVATE)
        if (sp.getBoolean("maps_asked", false)) return
        sp.edit().putBoolean("maps_asked", true).apply()
        AlertDialog.Builder(ctx).setTitle("Keep map data if you reinstall?")
            .setMessage("Map data is downloaded once per area. To keep it in a RailwayHistory folder on your phone, so a reinstall never needs a new download:\n\n1. Tap Open settings.\n2. Turn on \"Allow access to manage all files\" for Railway History.\n3. Press Back.\n\nNothing else needs doing. You can skip this; maps still work.")
            .setPositiveButton("Open settings") { _, _ ->
                runCatching { startActivity(android.content.Intent(android.provider.Settings.ACTION_MANAGE_APP_ALL_FILES_ACCESS_PERMISSION, android.net.Uri.parse("package:" + ctx.packageName))) }
                    .onFailure { startActivity(android.content.Intent(android.provider.Settings.ACTION_MANAGE_ALL_FILES_ACCESS_PERMISSION)) }
            }
            .setNegativeButton("Not now", null).show()
    }

    /** "Key" button: pops a compact legend over the map and closes again; swatches use the renderer's own colours. */
    private fun setupLegend(v: View) {
        val panel = v.findViewById<View>(R.id.legendPanel)
        val scroll = v.findViewById<android.widget.ScrollView>(R.id.legendScroll)
        val btn = v.findViewById<View>(R.id.btnLegend)
        fun hide() { panel.visibility = View.GONE; btn.visibility = View.VISIBLE }
        btn.visibility = View.VISIBLE
        btn.setOnClickListener {
            val r = resources; val ctx = requireContext()
            val lv = MapLegendView(ctx, map.legend(), r.getColor(R.color.ink, null), r.getColor(R.color.muted, null), r.getColor(R.color.rule, null))
            scroll.removeAllViews(); scroll.addView(lv)
            val maxH = (v.findViewById<View>(R.id.placesMap).height - 120 * r.displayMetrics.density).toInt().coerceAtLeast(200)
            scroll.layoutParams = scroll.layoutParams.apply { height = maxH }
            lv.measure(View.MeasureSpec.makeMeasureSpec((280 * r.displayMetrics.density).toInt(), View.MeasureSpec.EXACTLY), View.MeasureSpec.UNSPECIFIED)
            if (lv.measuredHeight < maxH) scroll.layoutParams = scroll.layoutParams.apply { height = lv.measuredHeight }
            panel.visibility = View.VISIBLE; btn.visibility = View.GONE
        }
        v.findViewById<View>(R.id.legendClose).setOnClickListener { hide() }
        v.findViewById<View>(R.id.legendDownload).setOnClickListener {
            AlertDialog.Builder(requireContext()).setTitle("Download all map data?")
                .setMessage("Downloads the detailed map for the whole world (roughly 230 MB) so it works offline everywhere. It keeps going in the background, even when the app is closed, and shows its progress in a notification where you can pause or cancel. It waits for Wi-Fi by default; change that in Settings.")
                .setPositiveButton("Download") { _, _ -> MapDownload.start(requireContext()); hide() }
                .setNegativeButton("Not now", null).show()
        }
    }

    private fun showLayers() {
        val names = arrayOf("Other railway lines", "Roads", "Rivers and canals", "Built-up areas", "Population density")
        AlertDialog.Builder(requireContext()).setTitle("Map layers")
            .setMultiChoiceItems(names, map.layerState()) { _, i, on -> map.setLayer(i, on) }
            .setPositiveButton("Done", null).show()
    }

    private fun showInfo() {
        val none = Catalog.load(requireContext()).filter { it.lat == null }.filter { it.companionOf == null }.map { it.title }
        val msg = "Map data: Natural Earth (public domain), bundled in the app, so the map works offline. It shows coasts and borders, not streets.\n\n" +
            "Zoom in far enough (about the size of a state) and the detailed world map appears: railways, roads, rivers, canals, built-up areas and towns from OpenStreetMap contributors via Overture Maps Foundation (ODbL), simplified. It is downloaded for each 10-degree area the first time you look at it (about 2 to 4 MB) and then works offline. Saved in: " + MapTiles.where() + ". The layers button turns each kind of data on or off, including population density (optional) from the High Resolution Settlement Layer by Meta and CIESIN (CC BY 4.0), shown in about 1.7 km cells where that dataset has coverage.\n\n" +
            (if (map.hasRegion) "The red line is this article's historic route traced along today's railway lines, so it is approximate and may differ from the original alignment.\n\n" else "") +
            "Dashed lines join neighbouring places named in an article. They are schematic, not surveyed routes.\n\n" +
            "Pins are articles; small dots are places named inside them (tap one to jump to that section). " +
            "A number shows how many articles overlap there; tap to zoom in.\n\n" +
            (if (none.isEmpty()) "" else "Not on the map (fictional or not about one place): " + none.joinToString(", ") + ".")
        AlertDialog.Builder(requireContext()).setTitle("About this map").setMessage(msg).setPositiveButton("OK", null)
            .setNegativeButton("Download all map data") { _, _ -> MapDownloadUi.open(requireActivity()) { updateDownload() } }
            .also { b ->
                val used = MapTiles.usedBytes(requireContext())
                if (used > 0) b.setNeutralButton("Delete downloaded map data (" + (used / 1048576) + " MB)") { _, _ -> MapTiles.deleteAll(requireContext()) }
            }.show()
    }

    @SuppressLint("MissingPermission")
    private fun locate() {
        val ctx = requireContext()
        val ok = listOf(Manifest.permission.ACCESS_FINE_LOCATION, Manifest.permission.ACCESS_COARSE_LOCATION)
            .any { ContextCompat.checkSelfPermission(ctx, it) == PackageManager.PERMISSION_GRANTED }
        if (!ok) {
            locPerm.launch(arrayOf(Manifest.permission.ACCESS_FINE_LOCATION, Manifest.permission.ACCESS_COARSE_LOCATION))
            return
        }
        val lm = ctx.getSystemService(Context.LOCATION_SERVICE) as LocationManager
        val providers = runCatching { lm.getProviders(true) }.getOrDefault(emptyList())
        val best = providers.mapNotNull { runCatching { lm.getLastKnownLocation(it) }.getOrNull() }.maxByOrNull { it.time }
        if (best != null) { useLocation(best); return }
        val p = providers.firstOrNull { it != LocationManager.PASSIVE_PROVIDER }
        if (p == null) { toast("Location is switched off on this phone."); return }
        toast("Finding your location…")
        runCatching {
            lm.requestSingleUpdate(p, object : LocationListener {
                override fun onLocationChanged(l: Location) { if (isAdded) useLocation(l) }
                @Deprecated("Deprecated in Java") override fun onStatusChanged(provider: String?, status: Int, extras: Bundle?) {}
                override fun onProviderEnabled(provider: String) {}
                override fun onProviderDisabled(provider: String) {}
            }, Looper.getMainLooper())
        }.onFailure { toast("Could not get your location.") }
    }

    private fun useLocation(l: Location) {
        me = l
        map.setMe(l.latitude, l.longitude)
        if (listMode) fillList() else map.focusPoint(l.latitude, l.longitude, 9.0)
    }

    private fun toast(s: String) { context?.let { Toast.makeText(it, s, Toast.LENGTH_LONG).show() } }

    private fun hideKeyboard() {
        val imm = requireContext().getSystemService(Context.INPUT_METHOD_SERVICE) as InputMethodManager
        imm.hideSoftInputFromWindow(search.windowToken, 0)
    }
}

class PlaceRowAdapter(private val onClick: (PRow) -> Unit) : RecyclerView.Adapter<PlaceRowAdapter.VH>() {
    private var rows: List<PRow> = emptyList()

    fun submit(r: List<PRow>) { rows = r; notifyDataSetChanged() }
    override fun getItemCount() = rows.size
    override fun onCreateViewHolder(parent: ViewGroup, viewType: Int) =
        VH(LayoutInflater.from(parent.context).inflate(R.layout.item_place, parent, false))
    override fun onBindViewHolder(h: VH, position: Int) = h.bind(rows[position], onClick)

    class VH(v: View) : RecyclerView.ViewHolder(v) {
        private val title = v.findViewById<TextView>(R.id.pTitle)
        private val desc = v.findViewById<TextView>(R.id.pDesc)
        private val meta = v.findViewById<TextView>(R.id.pMeta)
        private val tile = v.findViewById<TextView>(R.id.pTile)
        private val thumb = v.findViewById<ImageView>(R.id.pThumb)

        fun bind(r: PRow, onClick: (PRow) -> Unit) {
            val a = if (r is PRow.Art) r.a else (r as PRow.Pl).a
            val km = if (r is PRow.Art) r.km else (r as PRow.Pl).km
            if (r is PRow.Art) {
                title.text = a.title
                desc.text = a.subtitle
                meta.text = if (km != null) formatDistance(km) else listOf(a.region, a.era).joinToString(" · ")
            } else {
                val p = (r as PRow.Pl).p
                title.text = p.name
                desc.text = "In " + a.title
                meta.text = if (km != null) formatDistance(km) else a.region
            }
            val dp = itemView.resources.displayMetrics.density
            val bg = GradientDrawable().apply { cornerRadius = 10 * dp; setColor(regionColor(a.region)) }
            tile.background = bg
            tile.text = a.title.firstOrNull { it.isLetterOrDigit() }?.uppercase() ?: "R"
            val bmp = Thumbs.load(itemView.context, a)
            if (bmp != null) {
                thumb.background = GradientDrawable().apply { cornerRadius = 10 * dp; setColor(Color.TRANSPARENT) }
                thumb.clipToOutline = true
                thumb.setImageBitmap(bmp); thumb.visibility = View.VISIBLE; tile.text = ""
            } else { thumb.setImageDrawable(null); thumb.visibility = View.GONE }
            itemView.setOnClickListener { onClick(r) }
        }
    }
}
