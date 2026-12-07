# Gameplan 3: Eleven new dossiers into articles

Status: 2026-12-07. Source material is in `docs/dossiers/` (kept as the comparison baseline, like `legacy/`).

## What these are
Eleven research dossiers in the 12-section format (identity, timeline, financing, operating statistics, finances, fares, impact, route and map data, lead image candidates, conflicts, gaps, sources). Unlike Batches 1 to 3 they are new material: there is no legacy page, so nothing to merge numbers from. An earlier upload named `bart_financing_and_construction_dossier.md` was game feedback, not a dossier, and was replaced by `bart_dossier.md`.

## Rules for this program
- Carry the dossier figures and keep their R/D/S/I/E tags and source numbers as footnotes.
- Section 10 (Conflicts) and 11 (Gaps) become "Conflicts and open points", with an ambox where a gap is large.
- Dossiers contain image URLs and Commons filenames that are unverified (some look invented, one has a placeholder hash). None are copied. Lead images are drawn as SVG from the route data in section 8, as in earlier batches.
- Anything doubtful (inconsistent dates, odd figures) is flagged in the article's open points and in the batch report, not silently corrected.
- Pipeline per article: `content/<id>/` (article.json, body.html, refs.json, lead.svg) then `thumbs.py`, `render.py`, `merge.py`, `check.py`, `shot.py`. Each article gets `shortDesc` (60 chars or fewer), categories, coords, `places[]`, and `events` for On this day where the dossier has dated events.
- Rendered output is committed to `app/src/main/assets`, so a merge to main ships it. One PR per batch, merged to main so William can test, one brief report per batch with screenshots.

## Batches and proposed ids
| Batch | Article id | Title | Coords (map pin) |
|---|---|---|---|
| A | stockton-darlington | Stockton and Darlington Railway | 54.55, -1.45 |
| A | liverpool-manchester | Liverpool and Manchester Railway | 53.45, -2.60 |
| A | gotthardbahn | Gotthard Railway | 46.65, 8.60 |
| B | central-pacific | Central Pacific Railroad | 39.30, -120.50 |
| B | canadian-pacific | Canadian Pacific Railway (1881 to 1890s) | 51.2, -116.0 |
| B | panama-railroad | Panama Railroad | 9.15, -79.75 |
| B | bart | Bay Area Rapid Transit (opening years, 1972 to 1976) | 37.80, -122.27 |
| B | key-system | Key System | 37.80, -122.27 |
| C | great-indian-peninsula | Great Indian Peninsula Railway | 19.0, 73.5 |
| C | tokaido-shinkansen | Tokaido Shinkansen | 35.2, 138.0 |
| C | uganda-railway | Uganda Railway | -1.0, 36.0 |

Pins and `places[]` are refined from each dossier's route data (section 8). Cross-links between new and existing articles (for example Key System to the Bay Area and San Jose articles, Central Pacific to USMRR, L&MR to Stockton and Darlington) go in `see_also`.

## Order and review
Batch B has five articles. Batch A first (shortest, cleanest data), then B, then C. After each batch the report lists what was drawn, what was flagged, and anything William should check before the next starts.
