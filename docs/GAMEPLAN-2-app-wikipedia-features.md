# Gameplan 2: Refining the app with Wikipedia trappings

Status: revised 2026-12-05 after William's nine screenshots of the Wikipedia Android app (Home, Saved, Search, Activity x2, Places x4). Depends on the article schema from Gameplan 1. The first draft of this plan is in git history (commit 36efb20).

Current app (v1): feed with featured article, continue reading, region chips, search over titles and blurbs, saved articles, random, text size, reading-progress bar, offline WebView reader, dark mode, in-app article links, feed thumbnails from lead images (pilots only).

Main gaps against the Wikipedia app: **no bottom navigation, no map, no link previews, no contents drawer, no history or activity tracking, no reading lists, no full-text search, no categories, thin Home feed.**

**What changed in this revision**
- Added a screen-by-screen spec (section 3) taken from the screenshots: a 5-tab bottom nav (Home, Places, Saved, Search, Activity; William chose a Places tab on 2026-12-05), a Featured article hero card, a Community / For you split, a thumbnail map with clusters and a bottom sheet, a Search tab with dated history, Saved with reading lists, and an Activity tab with reading stats.
- One shared **article sheet** (thumbnail, title, short description, meta line, summary, Read / Save / Share) serves link previews, map pins and list long-press.
- New per-article field `shortDesc` ("Freight short line, Tacoma, Washington"), the grey one-liner under every title in the screenshots.
- **History and reading-time logging moves into P0**, so the Activity tab has weeks of data by the time it ships.
- **App shell (bottom nav + Home + Saved + Search) moves up to P1**, ahead of the links pass, because every later feature hangs off a tab.
- Thumbnails gain a large `hero` size for the Featured card, and a placeholder rule for articles that have no lead image yet.

---

## 1. Hyperlinks between articles

### Link scheme
- Authoring syntax in article bodies: `[[tacoma-rail|Tacoma Rail]]` or `[[tacoma-rail#history|its history]]`.
- Rendered as `<a class="rh" data-id href>`; the reader intercepts it and opens the target in a new reader (back returns to the previous article and scroll position). Done for the pilots.
- Only link when the target exists (Wikipedia's blue-link rule); `check.py` fails on any broken link.

### Where links come from
1. **Hand-placed** links in lead paragraphs and "See also" (set during conversion).
2. **Entity index** (`links.json`): names per article (places, companies, lines, concepts, people) built from the articles. A script links the **first mention** in each article, never inside headings, figures or source lines.
3. **Hub and stub pages** (~25–40): short sourced pages for entities that appear in several articles (GWR, LSWR, interurban, light railway, franchise, route availability, 4-4-0, Cornwall, Plymouth, the Peninsula, Humboldt Bay, the 1896 Light Railways Act, Muni). Built only from text already in the articles; each links back to its sources.

### Wikipedia behaviours to copy
| Feature | How |
|---|---|
| **Link preview** (tap a link) | The shared **article sheet** (section 3.0). Data from `catalog.json` + `leads.json` built at build time |
| **Footnote popovers** | Done in `wiki.js` |
| **See also** | Generated from `related` plus shared categories |
| **What links here** | Backlinks screen built from the link graph |
| **Hatnotes** | Where a sibling article exists |
| **Disambiguation** | For "Cornwall", "Humboldt" style names |

---

## 2. Places: data and map technology

### Data needed (added to each article's metadata during conversion)
- `coords`: one centre point per article (seeds below).
- `extent`: a bounding box for the area an article covers.
- `places[]`: key named places inside the article (stations, junctions, towns) with coordinates and a section anchor. These become **secondary pins** so the map has the density seen in the screenshots, not just 30 dots.
- `routes`: simplified line geometry where one exists.
- `years`: `opened` / `closed` per route segment, for the time slider.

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
| Light railways, England | multi-point | Tirisfal Glades, locomotive list, RA list | **no pin** (fictional or non-spatial); listed under the map's info button |

### Map technology
| Option | Offline | Size | Detail | Verdict |
|---|---|---|---|---|
| **A. Bundled Natural Earth + our own routes, drawn in a WebView/Canvas** | yes | ~1–3 MB | country/region level, with our own lines and `places[]` at any zoom | **Start here.** No keys, no tile server, matches the stage-map look |
| B. MapLibre + online vector tiles | no | small | street level | Optional later layer, when online only |
| C. osmdroid + OSM raster tiles | cache only | grows | street level | Bulk caching is against OSM's usage policy |
| D. MapLibre + bundled PMTiles extracts (Bay Area, UK) | yes | 30–150 MB | street level | Only if you want true offline street maps |

The screenshots show Wikipedia's street-level basemap (Oakland, San Jose). Option A will not show streets; it shows coastlines, regions, our railway lines and station pins in a dark/light style that matches the app. Option D is the way to get the screenshot look fully offline if the size is acceptable later.

---

## 3. Screens, from the Wikipedia app screenshots

All five tabs work fully offline. Wikipedia features that need a server (notifications bell, language picker, edit counter badge, community feeds) are dropped or replaced by local equivalents.

### 3.0 Shared pieces

**Article sheet** (map pin tap, link preview, long-press on any list row). Modelled on the Places bottom sheet:
- Square thumbnail (left), serif title, then a meta line. The meta line shows **distance** ("0.08 mi") when location is on, otherwise **region · years** ("Bay Area · 1904–1932").
- Summary: the article's lead paragraph from `leads.json`, with the title in bold, fading at the bottom.
- Action row: **Read · Save · Share**; overflow menu: Add to reading list, Show on map.
- Draggable: half height by default, full height shows the whole lead.

**Article row** (Saved, Search history, Activity timeline, map List view, category pages): title, `shortDesc` in grey, square thumbnail at right with rounded corners, optional reading-list chips under the text. Activity rows add a leading icon for how you got there (search or link).

**Thumbnails and placeholders** (depends on the lead-image pipeline):
| Use | Size | Source |
|---|---|---|
| Rows, sheet | 192 px square | `assets/lead/<id>.png` / `<id>-dark.png` (exists) |
| Map pins | 192 px, cropped to a circle in the app | same files |
| Featured hero card | **new** 720 px wide, ~4:3 crop | `thumbs.py` gains a `-hero` output (light and dark) |

Articles without a lead image (legacy pages not yet converted: 28 of 30 today) get a **placeholder**: the region-coloured tile already used on feed cards, as a circle on the map with a small rail glyph (our equivalent of Wikipedia's grey "W" pins). The placeholder count drops as Batches 1–3 land; no separate thumbnail backfill is planned for legacy pages.

**Logging** (local only, never leaves the device): a small SQLite table `visits(id, openedAt, seconds, via)` where `via` is `feed | search | link | map | saved`. ReaderActivity records time while the page is in the foreground. This feeds Search history, Activity, "For you" and "Most read".

### 3.1 Bottom navigation
Five tabs, Material `BottomNavigationView`: **Home · Places · Saved · Search · Activity**. William chose (2026-12-05) to make the map a bottom tab, unlike the Wikipedia app. Android caps a bottom nav at five, so Wikipedia's **More** tab becomes a **menu button (☰) at the top right of Home** that opens the same settings screen (3.7). Each article also keeps a map button that opens the Places tab centred on it.

### 3.2 Home
- Header: app wordmark (serif), no bell or badge.
- **Community / For you** tabs at the top:
  - **Community** (curated, same for everyone): date line ("Today – Dec 05, 2026"), **Featured article** hero card (large lead image, Save and Share buttons over the image, title, `shortDesc`, rule, first lines of the lead), then **On this day**, **Did you know**, **Picture of the day** (a map or chart), and a small **Places** preview card that jumps to the Places tab.
  - **For you** (local, from logging): Continue reading, Because you read …, Most read, Random, Nearby (if location is on).
- Featured article rotates daily through **converted articles that have a lead image** (date-seeded, no server). Until Batch 1 lands the pool is the two pilots plus Jamaica, so it repeats often; flagged.
- Existing v1 feed content (region chips, continue reading, random) moves into these two tabs.

### 3.3 Saved
- Top tabs **All articles / Reading lists**; header actions: filter/sort, search within saved, overflow.
- All articles: article rows with thumbnail and the reading-list chips the article belongs to (as in the screenshot: "Medieval", "Church lands").
- Reading lists: named lists with a count and a thumbnail mosaic; create, rename, delete, add from the sheet.
- Migration: existing bookmarks become "All articles", no list. Stored locally; survives updates (same signing key).

### 3.4 Search
- Search bar ("Search Railway History") with a **mic** button. The mic uses Android's speech recognizer; it is hidden when the device has no offline recognizer, so the tab never needs the network.
- Empty state shows **History**: past searches and opened articles **grouped by date**, each an article row with thumbnail and `shortDesc`; filter and clear-all (trash) actions.
- Results: title and `shortDesc` matches first (works today), then full-text hits with a snippet once the FTS index ships (P4).

### 3.5 Activity
Local reading stats, styled after the screenshot:
- **Time spent reading this week** (big figure, "0h 39m").
- **Articles read this month** with a small bar chart by week; **Articles saved this month**.
- **Top categories read this month** (needs `categories` in metadata from the batches).
- **Timeline** below: every visit grouped by day ("Yesterday", "December 3, 2026"), article rows with a search or link icon showing how it was opened.
- Later: a "Year in review" card (P6), built entirely from the local log.

### 3.6 Places (bottom tab)
- Top bar: **Search places** (searches article titles and `places[]` names offline), clear.
- **Map / List** toggle under the bar. List shows the same pins as article rows, sorted by distance (location on) or by name.
- **Pins**: circular lead-image thumbnails; placeholder circles for articles without one; smaller dots for `places[]` secondary pins (tap opens the parent article at that section).
- **Clusters**: grey circles with a count when pins overlap; tap zooms in.
- Tap a pin: the **article sheet** slides up (3.0).
- Locate-me button bottom right (only when location permission is granted; off by default per D4), info button bottom left (attribution, legend of non-spatial articles, "routes are schematic").
- Route lines and the **time slider** come in P5.

### 3.7 More (menu on Home)
Settings (appearance: light, dark, sepia, black; text size; font), Categories browse, Timeline view, Random article, Source-quality tag key, About and sources, Export/import saved lists (a JSON file, so lists survive a reinstall).

### 3.8 Not copied
Notifications, language switcher, the "100" edit badge, editing, donation prompts, account sign-in.

---

## 4. Architecture changes

- **Content pipeline outputs**: `articles/*.html`, `catalog.json` (extended with `shortDesc`, `leadImage` incl. `hero`, `coords`, `categories`), `links.json`, `leads.json`, `events.json`, `places.geojson`, `search.db`, `assets/lead/<id>{,-dark,-hero,-hero-dark}.png`.
- **`check.py` gates added**: converted article must have `shortDesc` (≤ 60 characters, no full stop, like Wikipedia's short descriptions) and hero thumbnails.
- **App**: classic Views (no Compose) for build stability; Material `BottomNavigationView` and one fragment per tab; a shared `ArticleSheet` (BottomSheetDialogFragment) and `ArticleRowAdapter`; SQLite (plain `SQLiteOpenHelper`, no Room, to keep the build simple) for visits and reading lists. Reader gets a JavaScript bridge for link previews and the contents list.
- **CI**: keep the APK build; add (1) the Python content check, (2) `gradle test` unit tests for catalog, link resolution and stats maths, (3) an **emulator screenshot job** that captures each of the five tabs, the map and the sheet, so every phase can be reviewed from screenshots like William's.
- **Signing and updates**: unchanged; builds install over each other and keep saved articles and history.

---

## 5. Phases and effort (revised order)

Estimates are working sessions, ±50%.

| Phase | Deliverable | Needs | Sessions |
|---|---|---|---|
| **P0** Foundations | `shortDesc` in schema and catalog, link preview using the **article sheet**, contents drawer, **visit and reading-time logging**, CI emulator screenshots | Pilot articles; lead-image pipeline (done) | 2 |
| **P1** App shell | **5-tab bottom nav** (Places and Activity tabs show a simple placeholder until P2 and P4); **Home** with Community / For you, the **Featured hero card** and the ☰ settings menu; **Saved** with All articles tab and thumbnail rows; **Search** tab with dated History | P0; `-hero` thumbnails from `thumbs.py` | 2 |
| **P2** Places tab | Bundled basemap, **circular thumbnail pins**, placeholders, **clusters**, **Map/List toggle**, Search places, article sheet, per-article map button, Places preview card on Home | `coords`/`extent`/`places[]` (pilots + Batch 1 give ~8 articles) | 2 |
| **P3** Links | Links across all converted articles, hub/stub pages, See also, What links here | Runs alongside Batches 1–3; finishes after Batch 3 | 2–3 |
| **P4** Activity and lists | **Activity tab** (time this week, read and saved this month, top categories, timeline), **Reading lists** tab, categories browse, full-text search, On this day / Did you know / Picture of the day | `categories`, `events.json`, facts list; P0 log has been collecting | 2–3 |
| **P5** Routes and time | Route lines on the map and the **time slider** | `routes` with years (mostly Batches 2–3) | 2–3 |
| **P6** Extras | Distance and Nearby (location, off by default), appearance themes, widget, timeline view, Year in review, optional street-level layer | optional | 1–3 |

What moved and why:
- **Logging into P0**: Activity, Search history and For you are worthless without past data; starting the log early costs little.
- **App shell up from P4 to P1**: the screenshots make the shell the frame for everything else, and most of it rearranges features the app already has.
- **Places stays early (P2)** but **route lines and the time slider drop to P5**, because route geometry with years mostly arrives with Batches 2–3.
- **Links pass from P1 to P3**: it cannot finish until all batches are converted, so it runs in the background of the batches instead of blocking the visible features.

---

## 6. Dependencies and order across both gameplans

1. Lead-image backfill (done) → **Batch 1** → **P0** → **P1**. Batch 1 articles must carry `shortDesc`, `categories`, `coords`, `places[]` and hero thumbnails, so P1 and P2 have real content.
2. **P2** after Batch 1 (about 8 articles with coordinates and thumbnails).
3. **Batch 2** and **P3** run together; **P4** after Batch 2 (categories and events are dense enough).
4. **Batch 3**, then **P5** (routes with years), then **P6**.
5. William reviews after each batch or phase, as now.

**Lead-image dependency summary.** Featured hero card, map pins, Saved rows, Search history rows, Activity timeline rows and the article sheet all show the lead-image thumbnail. Each falls back to the placeholder, so nothing is blocked, but the app looks sparse until most articles are converted. The Featured rotation only uses articles that have a lead image.

---

## 7. Risks

- **Sparse thumbnails early.** 28 of 30 articles have no lead image today, so the map and lists will be mostly placeholders until Batch 2. Mitigation: placeholders use region colour, so they still read as a designed set.
- **Map looks less detailed than Wikipedia's.** Option A has no streets. `places[]` secondary pins add density; Option D is the fallback if William wants the street look.
- **I can't test on a real device.** The emulator screenshot job covers each tab; William's feedback on the APK covers the rest.
- **Route geometry is schematic.** Label it "schematic, not survey-accurate".
- **Time slider data.** Partial dates show dashed as "date unknown".
- **Stub pages drifting into new claims.** Stubs only restate article text.
- **Mic needs a recognizer.** Some phones only recognise speech online; the mic hides when no offline recognizer is installed.
- **App size.** ~8 MB now; hero thumbnails (~60 KB each), basemap and search index add a few MB; Option D would add 30–150 MB.

---

## 8. Decisions

| # | Decision | Recommendation |
|---|---|---|
| D1 | Map style | Option A first (offline, our own look); street detail later only if wanted |
| D2 | Sharing | Share title, short description and lead as text; a hosted site could give real links later |
| D3 | Hub/stub pages | Yes, ~25–40, from existing text only |
| D4 | Nearby and distance (location permission) | Yes, off by default; the sheet shows region and years when off |
| D5 | Feature priority | Now taken from the screenshots: app shell and Home → map → Activity and lists → routes and time slider |
| D6 | Places as a bottom tab | **Decided 2026-12-05: yes.** Tabs are Home, Places, Saved, Search, Activity; More moves to a ☰ menu on Home |
