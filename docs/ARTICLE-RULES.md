# Standing rules for articles (William, 2026-12-09)

These apply to every article, including ones built from research dossiers.

1. **Original, authoritative prose.** Treat a dossier as a starting point: lightly research and confirm its facts
   (Wikipedia raw wikitext via `https://en.wikipedia.org/wiki/<Title>?action=raw` works from the build sandbox),
   then write the article in an ordinary encyclopedic voice.
2. **Never narrate the source material.** No "the dossier says/lists/flags/gives", no "NOT FOUND", "not found in
   the sources", "the source text breaks off", "pasted", "Converted from a research dossier", no "Gaps in the
   dossier" sections. Resolve a gap by confirming the fact, or drop the claim silently. Where something is genuinely
   uncertain, say so as an encyclopedia would ("sources differ", "estimates range from ...") under *Disputed points*.
   Empty table cells show "—", never "not found".
3. **Internet images are required.** Every article has at least one inline photo from Wikimedia Commons and a
   **Gallery** section (4-10 images), in addition to our own charts, maps, figures and tables.
   Only freely licensed files (public domain, CC0, CC BY, CC BY-SA, OGL) and always with the credit line.
4. **Never invent file names.** Dossier-suggested Commons names are often wrong; find real files from the
   Wikipedia article's own images, a Commons search, or a category, and let `tools/images/build.py` verify them.

## Image workflow

1. Write `content/<id>/images.json`: `{"items":[{"key","file":"File:Name.jpg","caption","gallery":true|false}]}`.
   `gallery: false` marks an inline image that is not repeated in the Gallery. Captions say what the picture
   shows, in plain terms, without claiming more than the Commons description supports.
2. In `body.html` put `{{image:key}}` after a heading for inline figures, and `{{gallery}}` once near the end
   (before See also / References).
3. `python3 tools/images/build.py <id>` queries the Commons API (throttled; the shared IP is rate limited, so run a
   few ids at a time) and fills in author, licence, licence URL, Commons page, and 960 px / 500 px thumbnail URLs.
   Missing or non-free files are dropped with a message.
4. `python3 tools/render.py <id>` renders figures and the Gallery. Images are **not bundled**: the reader loads the
   thumbnails from `upload.wikimedia.org` at runtime (WebView HTTP cache), so offline they show a short
   "Image unavailable" note. This keeps the APK size unchanged.
5. Finder helpers: `python3 tools/images/commons.py search "query"`, `... cat "Category:X"`, `... info "File:X"`.

The per-article spec scripts in `tools/dossiers/`, `tools/brill/` and `tools/liverpool/` are one-shot first-draft
generators; they refuse to run (REGEN=1 to override) because `content/<id>/` is now edited by hand.
