# Railway History (Android)

Offline reader for the Railway History artifacts, in a Wikipedia-app style:
a feed with a featured article, "continue reading", region filters, search,
saved articles, random article, reading progress and adjustable text size.

Each article is a self-contained HTML page bundled in `app/src/main/assets/articles/`
and shown in a WebView. `catalog.json` holds the titles, blurbs, regions and eras.

## Install
Open the repo's **Releases** page on your phone, download `RailwayHistory.apk` from
the `latest` release and install it (allow "install unknown apps" for your browser).
Every push to `main` rebuilds the APK through GitHub Actions.

The APK is signed with the committed personal key in `signing/`, so new builds
install over old ones and keep your saved articles.

## Adding articles
`tools/manifest.py` + `tools/build_catalog.py` show how the current set was built:
export an artifact's `index.html`, add an entry to the catalog metadata, copy it into
`app/src/main/assets/articles/<id>.html` and push.

Not yet included: the Satellite Edition Bay Area map (over 4 MB).

## Wikipedia-style articles (in progress)
Converted articles live in `content/<id>/` (`article.json`, `body.html`, `figures/`, `tables/`, `refs.json`)
and are rendered into `app/src/main/assets/articles/` with shared `wiki/wiki.css` and `wiki/wiki.js`:

    python3 tools/render.py <id>     # build the page and update catalog.json
    python3 tools/merge.py           # merges and companion pages
    python3 tools/leads.py           # leads.json: plain-text leads for the app's article sheet
    python3 tools/check.py           # QA gates (numbers kept, footnotes, links, metadata)
    python3 tools/shot.py <id>       # phone screenshots, light and dark

Original pages are kept in `legacy/` for comparison. All articles are converted. Page-size guideline: 2 MB.
See `docs/` for the full gameplans.
