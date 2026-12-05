# Railway History app: Wikipedia program handoff

Status as of 2026-12-05. Read this first, then the two gameplans in `docs/`.

## 1. Goal

Two parallel workstreams on the offline Android app (repo `Thebadgamer98/repoapp`):

1. Convert every Railway History article into a Wikipedia-style article, using the Jamaica Railway article as the model.
2. Make the app behave more like the Wikipedia app: links between articles, link previews, a map of article locations, an Explore feed, full-text search, categories.

The user wants to give feedback and guidance only. Everything else (build, QA, release) is on us.

## 2. User decisions (all approved)

- Merge overlapping pages as set out in Gameplan 1 (Railway Act / class pages, light railways, SF&SJ, and the others listed there).
- Tirisfal Glades gets an "In-universe" banner (ambox `.fiction`) and sits in a "Fictional / what-if" region.
- Sir John Stanley goes under a "Biographies" category.
- Keep the "Case study:" H3 labels.
- **New priority (2026-12-05): top-line images.** Every article must lead with a strong image at the top: the infobox lead image (route map, hero chart or period figure) with a caption. It must also appear as the thumbnail on feed cards. Pilot layout was approved otherwise.
- Pilot (Tacoma Rail, Petaluma & Santa Rosa) was reviewed: "they're okay".

## 3. What exists

Repo: `Thebadgamer98/repoapp`, branch `main`. Working copy used so far: `/home/claude/repoapp`.

**App (v1, shipped).** Kotlin, AppCompat Views, RecyclerView feed, WebView reader loading `file:///android_asset/articles/<id>.html`. minSdk 26, target 34, AGP 8.5.2, Kotlin 1.9.24, Java 17. 30 articles in `app/src/main/assets/catalog.json`. Offline. Tapping a link to another article now opens it in a new ReaderActivity (Catalog lookup by id).

**Build and release.** No Android SDK in the sandbox, and Google/Gradle hosts are blocked. CI (`.github/workflows/build.yml`) builds on push to main (ignores `docs/**` and `**.md`), uploads an artifact, and recreates release tag `latest` with `RailwayHistory.apk`. Fixed committed keystore `signing/railhistory.jks`. Latest APK (8.1 MB) is built and published with the pilot. Use `gh api repos/Thebadgamer98/repoapp/releases/tags/latest` (GraphQL is blocked).

**Content pipeline** (`tools/`):
- `content/<id>/`: `article.json` (metadata), `body.html` (Wikipedia structure, authoring DSL), `figures/`, `tables/`, `refs.json`.
- `render.py <id...>` builds `app/src/main/assets/articles/<id>.html` using shared `wiki/wiki.css` and `wiki/wiki.js`, and patches `catalog.json` (coords, related, categories, converted=true).
- `check.py`: QA gates. Every number in the legacy page must survive, footnotes must resolve, links must resolve, metadata must be complete. Warns on uncited sources.
- `shot.py <id>`: Playwright and Chrome phone screenshots (400 px, light and dark), overflow and console-error checks.
- `extract.py`, `manifest.py`, `build_catalog.py`: extraction and catalog helpers.
- `legacy/`: original 30 pages, kept as the comparison baseline.

**Authoring DSL**
- `{{r:2,4}}` footnotes.
- `{{R}} {{D}} {{S}} {{I}} {{E}}` source-quality tags (reported, derived, secondary, inferred, estimated).
- `[[id|text]]` and `[[id#section|text]]` cross-links, which become `<a class="rh" data-id href>`.
- `{{figure:figN}}`, `{{table:tN}}`.

**Wikipedia components in the template.** Hatnote, source-quality ambox, infobox, auto contents box, slug heading ids, References with back-links, Further reading, See also, tag key. Footnote popovers are done in `wiki.js`. Mobile CSS order is lead, then ambox, then infobox.

**Converted so far:** `tacoma-rail`, `petaluma-santa-rosa` (pilots), and Batch 1 (2026-12-05): `flint-corunna`, `john-stanley-of-mann` (Biographies), `loco-stat-blocks`, `british-ra-matrix` (absorbs `class-leader-histories`), `light-railways-england` (absorbs the text of `light-railways-cost`, which stays as the animated companion), `sf-sj-railroad` (absorbs `peninsula-railroad`; the old animated page moved to companion id `sf-sj-railroad-animated`). Catalog: 29 entries.

**Batch 3 (2026-12-05):** `cornwall-first-railways` (companion `cornwall-pixel-map`), `us-military-railroads` (source-report infobox), `tirisfal-glades` (region "Fictional / what-if", `spatial: false`, In-universe ambox `.fiction`, new `{{F}}` invented-figure tag rendered as `.tag-fic`), and new article `bay-area-peak` (written from the two map pages' data; companions `bay-area-terrain-map` and `bay-area-pixel-map`). Wide legacy charts were redrawn at 360 px; `table.wikitable.wide` (min-width 880 px, scrolls) and `figure.scroll` (svg min-width 640 px, scrolls) were added to wiki.css for very wide tables and schematics.

**Batch 1 tooling (2026-12-05):** `article.json` now carries `shortDesc` (<= 60 chars), `places[]` ({name, lat, lon, section}), `coords` (or `"spatial": false, "coords": null` for lists), `merged_from`, `companions`, `drop_ok` (legacy numbers that were only citation labels or URL ids). `tools/merge.py` (run after render) drops merged ids from the catalog, leaves a redirect page, and adds companion entries with `companionOf`. `thumbs.py` also writes `<id>-hero.jpg` / `-hero-dark.jpg` (720x540). `check.py` checks numbers from every merged/companion legacy page and gates shortDesc, places and hero thumbnails. Run order: thumbs, render, merge, leads, check, shot (`tools/leads.py` builds `leads.json` for the app's article sheet). Legacy charts drawn at 720-900 px wide are unreadable on phones; Batch 1 redrew them at a 360 px viewBox.

**Docs:** `docs/GAMEPLAN-1-wikipedia-conversion.md` and `docs/GAMEPLAN-2-app-wikipedia-features.md`. Both are also in the Railway History project docs (`claude/gameplan-wikipedia-conversion.md`, `claude/gameplan-app-wikipedia-features.md`).

## 4. Lessons already learned

- Wide tables clip on phones. The `wikitable txt` variant (min-width 0, wrapping) is chosen automatically when a table has 3 columns or fewer, or 4 columns with long text.
- Infobox plus ambox dominated the top of the phone view. Fixed with flex ordering.
- `check.py` caught a lost number. Always run it.
- The Satellite Edition map exceeds the 4 MiB artifact export limit, so it was left out of v1. Add it later as a compressed or tiled asset.
- Artifact export uses `mcp__claude-artifacts__read_file` with `paths` (4 MiB cap per file).

## 5. Remaining work

**Workstream A: article conversion** (per Gameplan 1)
- Batch 1: flint-corunna, Sir John Stanley (Biography), loco comparison, Railway Act / class merge, light railways merge, SF&SJ merge.
- Batch 2 and Batch 3 as in Gameplan 1. Tirisfal Glades is in Batch 3 with the "In-universe" banner.
- Every converted article ships with a lead image (see section 6) and, from Batch 1, a `shortDesc` (one-line description, max 60 characters) plus `categories`, `coords` and `places[]`.

**Workstream B: app features** (per Gameplan 2)
- Revised 2026-12-05 from William's Wikipedia app screenshots (see Gameplan 2, sections 3 and 5).
- P0: `shortDesc` field, link preview via the shared article sheet, contents drawer, visit and reading-time logging, emulator screenshot CI.
- P1: 5-tab shell (Home, Places, Saved, Search, Activity; William chose a Places tab, More becomes a ☰ menu on Home), Home with Community / For you and Featured hero card, Saved rows, Search history.
- P2: Places map with circular thumbnail pins, clusters, Map/List, article sheet. P3: links pass. P4: Activity tab, reading lists, categories, full-text search, On this day. P5: route lines and time slider. P6: extras.
- Feed cards, map pins and all list rows use the lead image thumbnail; placeholder when none. `thumbs.py` needs a `-hero` size for the Featured card.

## 6. Top-line image requirement

- Each article needs one lead image that works at phone width, in light and dark mode, with a caption and alt text.
- Preferred order: route or network map, then the hero chart (traffic, finances), then a period figure from the original artifact.
- Reuse existing figures from the legacy page where they are good. Otherwise generate a clean SVG.
- The image goes at the top of the infobox, so on mobile it sits right after the lead and ambox.
- `article.json` gets a `leadImage` field (file, caption, alt). `render.py` puts it in the infobox. `build_catalog.py` copies it to catalog.json for feed thumbnails.
- `check.py` gains a gate: fail if a converted article has no lead image.
- Backfill the two pilot articles first. **Done 2026-12-05.**

**How it works now (built 2026-12-05)**
- `content/<id>/lead.svg` (or .png/.jpg) plus `"leadImage": {"file", "caption", "alt"}` in `article.json`. Write `__ALT__` as the SVG's aria-label; render fills it in. Use the `sm-*` map classes and CSS variables so the map follows light and dark, avoid ids inside the SVG, and keep the viewBox near square (it is cropped square for thumbnails).
- `render.py` inlines the SVG under the infobox title with the caption, writes a standalone copy to `assets/lead/<id>.svg` (palette embedded), and copies `leadImage` (file, caption, alt, thumb, thumbDark) into `catalog.json`.
- `tools/thumbs.py <id>` makes 192 px square PNG thumbnails `assets/lead/<id>.png` and `<id>-dark.png` (Android cannot draw SVG natively). Order: `thumbs.py`, then `render.py`, then `check.py`, then `shot.py`.
- `check.py` fails a converted article with no lead image, no caption or alt, no image at the top of the infobox, or missing catalog entry or thumbnails.
- The feed card shows the thumbnail (dark variant in night mode) in place of the coloured letter tile when the catalog has one.
- Pilot choices: Tacoma Rail uses a single-panel network map (Tideflats and Lakewood lines run today, Mountain Division dashed as sold 2016–23). Petaluma & Santa Rosa uses the 1913 greatest-extent map with the steamer route. Both reuse the geometry of the article's own staged map (Figure 1).
- Sandbox note: Python Playwright is not preinstalled; `pip install playwright` and both scripts use `/usr/bin/google-chrome`.

## 7. Working agreements

- Pilot, then user review, then batch. Show the user each batch for feedback before starting the next.
- Preserve every number from the original. Tag source quality.
- Commit trailers: `Co-Authored-By: Claude Sonnet 5.5 <noreply@anthropic.com>` and the `Claude-Session` link.
- Push to `main`. Confirm the CI build is green and `latest` has a fresh APK, then tell the user.
- Save durable docs to the Railway History project (`claude/...`).
- Follow the project's own instructions: read `claude/railway-viz-playbook.md` and `claude/toolkit/README.md` before building any new artifact.
