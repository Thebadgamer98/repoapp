# Gameplan 2: Refining the app with Wikipedia trappings

Status: draft for review, 2026-12-05. Depends on the article schema from Gameplan 1.

Current app (v1): feed with featured article, continue reading, region chips, search over titles and blurbs, saved articles, random, text size, reading-progress bar, offline WebView reader, dark mode.

Main gaps against the Wikipedia app: **no links between articles, no map, no link previews, no contents drawer, no full-text search, no categories/portals, thin Explore feed.**

---

## 1. Hyperlinks between articles

### Link scheme
- Authoring syntax in article bodies: `[[tacoma-rail|Tacoma Rail]]` or `[[tacoma-rail#history|its history]]`.
- Rendered as a normal `<a href="rh://article/tacoma-rail#history">`; the reader intercepts `rh://`, pushes the target onto the back stack (back returns to the previous article and scroll position).
- Only link when the target exists (Wikipedia's blue-link rule); a build check fails on any broken link.

### Where links come from
1. **Hand-placed** links in lead paragraphs and "See also" (set during conversion).
2. **Entity index** (`links.json`): a list of names per article (places, companies, lines, concepts, people) built from the articles themselves. A script links the **first mention** in each article, never inside headings, figures or source lines.
3. **Hub and stub pages** (new, ~25–40): short sourced pages for entities that appear in several articles, so the web has real density. Seeds visible in the current set: GWR, LSWR, interurban, light railway, franchise, route availability, 4-4-0 locomotive, Cornwall, Plymouth, the Peninsula, Humboldt Bay, the 1896 Light Railways Act, Muni. Built only from text already in the articles (no new research); each links back to its sources.

### Wikipedia behaviours to copy
| Feature | How |
|---|---|
| **Link preview** (tap-hold or tap a link) | Bottom sheet: title, one-paragraph lead, infobox thumbnail, "Open" button. Data comes from `catalog.json` + a `leads.json` extracted at build time |
| **Footnote popovers** | `wiki.js` shows the note text in a small card when a `[n]` marker is tapped, instead of jumping |
| **See also** | Generated from `related` metadata plus shared categories |
| **What links here** | Backlinks screen built from the link graph |
| **Hatnotes** | Added where a sibling article exists ("For the animated version see …") |
| **Disambiguation** | Needed for "Cornwall", "Humboldt" style names |

---

## 2. Places: a map of the articles

### Data needed (added to each article's metadata during conversion)
- `coords`: one centre point per article (a reasonable seed is below).
- `extent`: a bounding box so the map can show the area an article covers.
- `places[]`: key named places inside the article with coordinates and a section anchor (towns, stations, junctions). Many already exist as town dictionaries in the toolkit's route files and the OHM data.
- `routes`: a simplified line geometry where one exists (Humboldt, Metropolitan, Waverley, Iowa and Cornwall examples in the toolkit; Astoria from OHM).
- `years`: `opened` / `closed` per route segment, which drives the time slider below.

### Seed centre points (approximate, to be verified during conversion)
| Article | Lat, Lon | Article | Lat, Lon |
|---|---|---|---|
| Jamaica | 18.1, -77.3 | Waverley Route | 55.4, -2.8 |
| Plymouth | 50.37, -4.14 | Iowa Traction (Mason City) | 43.15, -93.2 |
| Early Cornwall railways | 50.3, -5.0 | Humboldt Bay | 40.8, -124.15 |
| Tacoma | 47.25, -122.44 | Cuba | 21.8, -79.0 |
| Astoria | 46.19, -123.83 | Flint–Corunna | 43.0, -83.9 |
| Bay Area (peak) | 37.6, -122.2 | San Francisco street railways | 37.77, -122.43 |
| San Jose streetcars | 37.34, -121.89 | Isle of Man (Stanley) | 54.2, -4.5 |
| Petaluma–Santa Rosa | 38.35, -122.65 | SF and San Jose Railroad | 37.5, -122.3 |
| Metropolitan Railway | 51.55, -0.3 | US Military Railroads | multi-region (no single pin) |
| Light railways, England | multi-point | Tirisfal Glades, locomotive list, RA list | **no pin** (fictional or non-spatial); shown in the legend |

### Map technology: options
| Option | Offline | Size | Detail | Verdict |
|---|---|---|---|---|
| **A. Bundled Natural Earth + our own routes, drawn in a WebView/Canvas** | yes | ~1–3 MB | country/region level, with our own railway lines at any zoom | **Start here.** Matches the pixel-map look already used, no keys, no tile server |
| B. MapLibre + online vector tiles | no | small | street level | Optional later layer for street detail when online |
| C. osmdroid + OSM raster tiles | cache only | grows | street level | Possible, but bulk tile caching is discouraged by OSM's usage policy |
| D. MapLibre + bundled PMTiles extracts (Bay Area, UK) | yes | 30–150 MB | street level | Only if you want true offline street maps |

The sandbox can reach `raw.githubusercontent.com`, so Natural Earth data can be fetched at build time (the toolkit's `build_geo.mjs` already does this).

### Map features
1. **Places tab**: world view with clustered pins (colour = region), tap pin → card with the lead → open article. Pins for fictional/non-spatial articles are omitted and listed in the legend.
2. **Show the rails**: at regional zoom, draw each article's route lines (reuses the multi-stage route data).
3. **Time slider**: drag a year and see which lines were open, using `opened`/`closed`. This is something Wikipedia does not have and fits the project's stage-map priority.
4. **Nearby** (Wikipedia's feature): optional location permission → "articles within 25 km"; useful in the Bay Area. Off by default.
5. **Article-level map**: a "Map" button in each article opens the Places tab centred on its extent.

---

## 3. Wikipedia-app trappings (beyond links and maps)

| Feature | Notes |
|---|---|
| **Bottom navigation**: Explore · Places · Saved · Search | Replaces the current single screen |
| **Richer Explore feed** | Featured article of the day, **On this day** (dated events from `events.json`, e.g. April 10, 1938 last San Jose streetcar), **Did you know** (facts with tags), **Picture of the day** (a map or chart), **Because you read …**, **Most read** (local), Random |
| **Contents drawer** | Slide-in list of H2/H3 with jump; current section highlighted |
| **Collapsible sections** (mobile style) | Optional setting; default open because the pages are short |
| **Full-text search** | Prebuilt SQLite FTS index shipped in assets; results show a snippet and jump to the section |
| **Categories and portals** | By region, era, type (line, street railway, report, list, biography), topic (finance, freight, streetcars, maps); category pages generated at build time |
| **Reading lists** | Saved becomes named lists; history screen; "continue reading" for several articles |
| **Appearance** | Light, dark, sepia, black; font family and size |
| **Share** | Share title + lead + link to the repo's release page (no hosted site yet, see D2) |
| **Timeline view** | One scrolling timeline across all articles (unique to this app) |
| **Home-screen widget** | Featured article (nice to have) |

---

## 4. Architecture changes

- **Content pipeline outputs** (from Gameplan 1): `articles/*.html`, `catalog.json` (extended), `links.json`, `leads.json`, `events.json`, `places.geojson`, `search.db`.
- **App**: stays on classic Views (no Compose) for build stability; add Material (`BottomNavigationView`) and fragments. Reader gets a JavaScript bridge for link previews, footnote popovers and the contents list.
- **CI**: keep the APK build; add (1) a Python content check (links, metadata, numbers), (2) `gradle test` unit tests for catalog and link resolution, (3) an **emulator screenshot job** so I can see the real app UI and catch layout problems that I cannot see today. I have not yet been able to run the app on a device; the screenshot job fixes that.
- **Signing and updates**: unchanged; builds install over each other and keep saved articles.

---

## 5. Phases and effort

Estimates are working sessions, ±50%.

| Phase | Deliverable | Needs | Sessions |
|---|---|---|---|
| P0 | Article schema (`article.json`), `rh://` link handling, link preview sheet, footnote popovers, contents drawer, CI emulator screenshots | Gameplan 1 pilot articles | 2 |
| P1 | Links across all converted articles, hub/stub pages, See also, What links here | Gameplan 1 batches 1–3 | 2–3 |
| P2 | Places tab: bundled basemap, pins and clusters, article cards, per-article map button | `coords`/`extent` in metadata | 2 |
| P3 | Route lines on the map and the **time slider** | `routes` with years for each article that has them | 2–3 |
| P4 | Explore feed (On this day, Did you know, Picture of the day), categories/portals, bottom nav | `events.json`, facts list | 2 |
| P5 | Full-text search (FTS), reading lists, history, appearance options | built content | 1–2 |
| P6 | Nearby, widget, timeline view, optional street-level map layer | optional | 1–3 |

P0 and Gameplan 1's pilot go together; the schema is settled once and used by both.

---

## 6. Dependencies and order

1. **Gameplan 1 pilot** (Tacoma + Petaluma) and **P0** run first. They fix the schema, the link syntax and the template.
2. Conversion batches write metadata and `[[links]]` as they go, so there is no second pass.
3. P2–P3 (map) can start as soon as ~8 articles carry coordinates; route geometry is the slow part (hand-digitised in the original pages, so many are schematic).
4. P4–P5 come last because they need all content in final form.

---

## 7. Risks

- **I can't test on a real device yet.** The emulator screenshot job removes most of the blind spots; your feedback on the installed APK covers the rest.
- **Route geometry is schematic.** Most lines were hand-digitised for stage maps. Showing them on a real basemap needs a "schematic, not survey-accurate" label, and some will look off at street zoom. Hence Option A (regional zoom) first.
- **Time slider data.** Needs consistent `opened`/`closed` years per segment; some articles have only partial dates. Slider shows "date unknown" segments dashed.
- **Stub pages can drift into new claims.** Rule: stubs only restate what the articles already say, with the same tags and sources.
- **App size.** Currently ~8 MB. Option A map data and a search index add a few MB; Option D would add 30–150 MB.

---

## 8. Decisions needed from you

| # | Decision | Recommendation |
|---|---|---|
| D1 | Map style | Option A first (offline, our own look); add an online street layer later only if you want it |
| D2 | Sharing | Keep it local for now; a hosted web version (GitHub Pages) could give articles real shareable links later |
| D3 | Hub/stub pages | Yes, ~25–40, built only from existing article text |
| D4 | Nearby (location permission) | Yes, off by default |
| D5 | Which Wikipedia features matter most to you | My pick, in order: links and previews → Places map with time slider → Explore feed → full-text search |
