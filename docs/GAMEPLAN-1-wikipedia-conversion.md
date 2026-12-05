# Gameplan 1: Converting all 30 articles to Wikipedia style

Status: draft for review, 2026-12-05. Model article: **Jamaica Railway**.
Based on a structural audit of every page bundled in the app (v1, build 2).

---

## 1. What "Wikipedia style" means here (the target)

Taken from the Jamaica Railway page, which already has all of it:

| Component | Jamaica has it | Rest of the set |
|---|---|---|
| Hatnote (italic disambiguation line) | yes | **0 of 29** |
| Bold-title lead paragraph with a footnote | yes | none (most open with a "short version" or "headline findings" block) |
| Infobox (gauge, opened, peak system, owner, traffic, result) | yes | **0 of 29** |
| Auto-numbered contents box | yes | 1 of 29 (SF street railway) |
| Maintenance banner (`ambox`) for caveats | yes | **0 of 29** |
| Numbered H2/H3 outline with anchors | 8 H2 / 12 H3 | most have 8–12 H2, few H3 |
| Source tags on figures (R reported, D derived, S secondary, I inferred) | yes | partly (older pages use prose labels) |
| `fsrc` source line under every figure | yes | partly |
| "Conflicts and open points" section | yes | called "Source conflicts", "Where sources disagree", "What I could not find" |
| Notes + References with back-links | yes | footnote marks in about 20 of 29, many with no back-links |
| Light and dark theme | yes | 26 of 29 (three map pages lack it) |

Two things stand out in the audit: every page is **first-person in places** ("What I could not find", "What I found") and **report-shaped** (findings first) instead of encyclopedic (lead, then history).

### Standard skeleton (every article)

1. Hatnote (only where a sibling article exists)
2. Infobox (template chosen by article type, see section 4)
3. Lead: bold title, 3–4 sentences, the 2–3 numbers that matter, tagged
4. Contents (auto-generated)
5. **History**, in stages. The 2–3 **case studies** stay as H3 subsections ("Case study: ...") so the page keeps its worked examples
6. **Network** (route, stations) with the **stage maps**
7. **Operations and finances**: passengers, freight (by commodity), financial results, fares, labour. The **operating-statistics snapshot** stays here as a wikitable, because it is the part you value most
8. **Impact** on towns and industries
9. **Conflicts and open points** (what sources disagree on, what is missing), plus an `ambox` at the top if a gap is large
10. See also (links to sibling articles, added in Gameplan 2)
11. Notes, References (with back-links)

Style rules: neutral third person, no "I", no "findings"; at most 1–2 named people per article (your standing rule); every figure keeps its R/D/S/I tag and source line; nothing is re-researched during conversion.

---

## 2. What the 30 pages are, and what each becomes

30 source pages become **23 articles + 5 interactive-map companions + 2 animated explainers**.
Merging removes overlap and gives the link graph more to connect.

### A. Line and system histories (direct conversion)

| Source page | Becomes | Size | Effort | Notes |
|---|---|---|---|---|
| jamaica-railway | Jamaica Railway | 137 KB | S | Reference model; only add metadata and links |
| tacoma-rail | Tacoma Rail | 38 KB | S | **Pilot.** Clean outline, 3 case studies, stats snapshot |
| petaluma-santa-rosa | Petaluma and Santa Rosa Railway | 55 KB | S | **Pilot.** 2 stats blocks |
| plymouth-railways | Railways of Plymouth | 264 KB | M | 6 stage maps, 3 case studies |
| waverley-route | Waverley Route | 79 KB | M | 3 case studies, about 7 mentions of source conflicts to fold in |
| metropolitan-railway | Metropolitan Railway | 91 KB | M | 86 footnote marks |
| iowa-traction | Iowa Traction Railway | 47 KB | M | 12 H3 already, mile-scaled schematics |
| san-jose-streetcars | Street railways of San Jose | 124 KB | M | 137 footnote marks, best test of the references section |
| humboldt-bay-rails | Railways of Humboldt Bay | 84 KB | M | 12 figures, absorbs the map page |
| astoria-oregon | Astoria, Oregon (railways) | 164 KB | M | 8 conflict mentions; town history, keep rail focus |
| bay-area-freight | Freight in the Bay Area | 59 KB | M | No footnote marks: needs a references pass |
| cornwall-first-railways | Early railways of Cornwall | **548 KB** | L | Large: check what bulk (likely data tables) |
| us-military-railroads | United States Military Railroads | 389 KB | L | 17 figures, 25 SVGs, about 6 conflict mentions |
| tirisfal-glades | Railways of Tirisfal Glades | 145 KB | L | 32 SVGs, 9 tables; fictional, see decision D2 |

### B. Primary-source digests (use a "source report" infobox: author, year, scope)

| Source page | Becomes | Effort | Notes |
|---|---|---|---|
| cuban-railroads | Cuban railroads, 1901 (Carlson report) | M | 26 H3, 58 footnotes |
| sf-street-railway | San Francisco street railways, 1927 (Wilcox report) | M | 17 figures; already has a contents box |
| flint-corunna | Flint–Corunna interurban survey (1916) | S | 22 KB |

### C. Reference and list pages

| Source page | Becomes | Effort | Notes |
|---|---|---|---|
| loco-stat-blocks | Comparison of locomotive and railcar types | M | 12 stat blocks become uniform infobox-style cards |
| class-leader-histories + british-ra-matrix | British locomotive route availability | M | **Merge**: matrix first, 12 class histories as sections |
| john-stanley-of-mann | Sir John Stanley (biography template) | S | Off-theme (not a railway); see decision D3 |

### D. Merges of overlapping explainers

| Source pages | Becomes | Effort | Notes |
|---|---|---|---|
| light-railways-cost + light-railways-england | Light railways in England and Cornwall | M | Both cover the 1896 Act; the animated "play the whole story" version is kept as an explainer companion |
| sf-sj-railroad + peninsula-railroad | San Francisco and San Jose Railroad | M | Flagged date conflict (1868 vs 1870) goes in Conflicts. Animation kept as explainer companion |
| bay-area-terrain-map + bay-area-pixel-map | Railways of the Bay Area at their peak | M | One article; both maps become interactive companions |

### E. Interactive-map companions (kept as separate full-screen pages, linked from their article)

Wikipedia opens big maps full screen from a small embedded one. Same pattern here, because three of these are over 1 MB and would swamp an article.

| Companion | Belongs to | Size |
|---|---|---|
| bay-area-terrain-map | Bay Area at their peak | 1.1 MB |
| bay-area-pixel-map | Bay Area at their peak | 79 KB |
| astoria-corridor-map | Astoria | 1.4 MB |
| humboldt-bay-map | Humboldt Bay | 46 KB |
| cornwall-pixel-map | Early railways of Cornwall | 13 KB |

Each article gets a small static preview (SVG or PNG) of its map in the infobox, tapping opens the interactive page.

---

## 3. Pipeline: convert at scale without rewriting everything by hand

The pages are mostly hand-built HTML with inline SVG, so a blind auto-converter would break figures. The plan is semi-automatic: scripts do the mechanical 70%, review does the rest.

1. **Freeze v1.** Tag the current repo `v1-artifacts` so nothing is lost.
2. **Shared assets.** Pull Jamaica's CSS (infobox, toc, ambox, wikitable, tags, `sm-*` map classes, `chart` classes) into one `wiki.css` plus a small `wiki.js` (tooltips, footnote popovers). Pages shrink by roughly 10–25 KB each and theming is fixed in one place.
3. **`split_article.py`** reads an old page and writes `content/<id>/draft.json`: sections (by H2/H3), figures (SVG + caption + source line), tables, footnote list, tags, plus a report of anything it could not place.
4. **`article.json` per article** holds metadata (infobox fields, `shortDesc` one-line description like Wikipedia's, coordinates, `places[]`, aliases, stages, related articles, categories, `leadImage`). This is also what Gameplan 2 needs, so it is filled in once, during conversion.
5. **`body.html` per article** is the Wikipedia-structured body, written from the draft with the section remap, using `[[article-id|text]]` for links.
6. **`render.py`** merges template + metadata + body: builds the contents box, numbers footnotes with back-links, resolves links, adds hatnote, "See also" and the `ambox`, and writes the final HTML to `app/src/main/assets/articles/`.
7. **CI** runs the QA gates below on every push and fails the build on a violation.

### Per-article conversion recipe

- Old "short version / headline findings / findings" becomes the **lead** and the **infobox**.
- Old "what I could not find / what's missing" becomes **Conflicts and open points** (third person), and an `ambox` if a whole data series is missing.
- Old "operating statistics snapshot" is kept as a wikitable in **Operations and finances**.
- Stage maps stay as a figure series under **Network**, with one caption listing the stage years.
- First-person text is rewritten; numbers and tags are untouched.

### QA gates (automated where possible)

| Gate | How |
|---|---|
| No figure lost | Extract every number, year and money amount from old and new; the new page must contain all of them (report differences for review) |
| Footnotes intact | Every in-text marker has a note; every note is cited; back-links work |
| Tags preserved | R/D/S/I tag counts equal or higher than before |
| Links valid | Every `[[...]]` and `rh:` link resolves; no orphan articles |
| Metadata complete | Infobox, coordinates, region, era, at least 2 related articles |
| Renders on a phone | Playwright screenshot at 400 px, light and dark, no horizontal overflow, no console errors |
| Size budget | Warn above 2 MB per article (excluding map companions); raised from 300 KB by William on 2026-12-05 |

---

## 4. Infobox templates (so articles look alike)

- **Rail line / system:** gauge, opened, closed, length (peak and last), owner(s), traffic, passengers (peak year), freight (peak year), financial result (year)
- **Street railway / interurban:** same plus power (horse, electric, voltage), fleet
- **Source report:** author, year, scope, pages, what it covers, what it lacks
- **Locomotive comparison / list:** types covered, countries, cost range
- **Biography:** born, died, offices, income (where found)
- **Fictional (Tirisfal):** "In-universe" banner plus real-world analogue

---

## 5. Order of work and rough effort

Estimates are working sessions, not hours; treat them as ±50%.

| Batch | Contents | Sessions |
|---|---|---|
| 0. Pilot | Shared CSS/JS, `split_article.py`, `render.py`, then **Tacoma Rail + Petaluma** converted. **You review these two before anything else** | 1–2 |
| 1. Short and clean | flint-corunna, John Stanley, loco comparison, RA/class merge, light railways merge, SF&SJ merge | 2 |
| 2. Medium narratives | Plymouth, Waverley, Metropolitan, Iowa, San Jose, Humboldt (+map), Astoria (+map), Bay Area freight, Cuban, SF street railway | 3–4 |
| 3. Heavy | Cornwall, USMRR, Tirisfal, Bay Area peak + 2 map companions | 2–3 |
| 4. Finish | Jamaica metadata, link pass, QA sweep, republish | 1 |

About 9–12 sessions in total. After Batch 0 the work needs only your feedback; Batches 1–3 can run one after another with a short check-in at the end of each.

---

## 6. Risks

- **Figure CSS collisions.** Old pages use different class names (`sm-*`, `chart`, `axis`, …). Mitigation: port Jamaica's CSS first and map old classes to it; screenshot every page.
- **Facts drifting during rewording.** Mitigation: the number-preservation gate, and no new research in this phase.
- **Heavy pages.** Cornwall (548 KB) and USMRR (389 KB) may carry embedded data; keep it, but look for savings.
- **Source tags on older pages are uneven.** Where a figure has no tag, conversion marks it `needs tag` and lists them for you instead of guessing.
- **Pages with no footnote marks** (freight, class histories, RA matrix): references are rebuilt from the existing source lines, and anything unsourced is flagged.

---

## 7. Decisions needed from you

| # | Decision | Recommendation |
|---|---|---|
| D1 | Merge overlapping pages (light railways, SF&SJ, Bay Area maps, class/RA) | Yes; fewer, richer articles |
| D2 | Tirisfal Glades: fictional article with an "In-universe" banner, or treat like a real article | Banner + a "real-world analogue" paragraph, placed in its own "Fictional / what-if" region |
| D3 | Sir John Stanley is a biography, not a railway | Keep it, under a "Biographies" category |
| D4 | Keep "Case study:" labels as H3 headings | Yes, they carry your 2–3 examples rule |
| D5 | Drop the first-person voice everywhere | Yes |
