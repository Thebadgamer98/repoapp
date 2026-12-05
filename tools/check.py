#!/usr/bin/env python3
"""QA gates for converted articles.

Usage: python3 tools/check.py [id ...]   (no ids = all folders in content/)
Exit code 1 if any gate fails.
"""
import json, re, sys
from collections import Counter
from pathlib import Path

ROOT = Path(__file__).resolve().parent.parent
CONTENT = ROOT / "content"
ASSETS = ROOT / "app/src/main/assets"


def text_tokens(h, drop_refs=True):
    h = re.sub(r"<(script|style)[^>]*>.*?</\1>", " ", h, flags=re.S)
    if drop_refs:
        h = re.sub(r"<sup[^>]*>.*?</sup>", " ", h, flags=re.S)
        h = re.sub(r'<ol class="(?:fn|refs|notes)".*?</ol>', " ", h, flags=re.S)
        h = re.sub(r'<ul class="notes".*?</ul>', " ", h, flags=re.S)
    h = re.sub(r"<[^>]+>", " ", h)
    h = re.sub(r"&(?:nbsp|thinsp);", " ", h)
    import html
    h = html.unescape(h)
    h = h.replace("−", "-").replace("–", "-").replace("—", "-")
    toks = re.findall(r"\d[\d,]*(?:\.\d+)?", h)
    return Counter(t.replace(",", "").rstrip(".") for t in toks)


def check(id_):
    errs, warns = [], []
    a = json.loads((CONTENT / id_ / "article.json").read_text(encoding="utf-8"))
    new = (ASSETS / "articles" / f"{id_}.html").read_text(encoding="utf-8")
    # companions shipped unchanged under their own id (interactive maps) are not part of the article text
    comp_src = [c["legacy"] for c in a.get("companions", []) if c.get("legacy", c["id"]) != c["id"]]
    sources = [ROOT / "legacy" / f"{s}.html" for s in [id_] + a.get("merged_from", []) + comp_src]
    sources = [p for p in sources if p.exists()]

    # 1. no figure lost (every legacy page folded into this article, companions included)
    cur = text_tokens(new)
    allow = set(a.get("drop_ok", []))
    for old_p in sources:
        old = text_tokens(old_p.read_text(encoding="utf-8"))
        missing = sorted(t for t in old if t not in cur and t not in allow)
        if missing:
            errs.append(f"numbers in {old_p.stem} but not in the new page ({len(missing)}): {', '.join(missing[:40])}")

    # 2. footnotes
    refs = {r["n"] for r in json.loads((CONTENT / id_ / "refs.json").read_text(encoding="utf-8"))}
    cited = {int(n) for m in re.findall(r'<a id="r(\d+)-\d+" href="#n\d+">', new) for n in [m]}
    for n in cited - refs:
        errs.append(f"footnote {n} cited but not defined")
    for n in refs - cited:
        warns.append(f"source {n} is never cited (listed under Further reading)")

    # 3. ids and anchors
    ids = re.findall(r'\sid="([^"]+)"', new)
    dup = [k for k, v in Counter(ids).items() if v > 1]
    if dup:
        errs.append(f"duplicate ids: {dup[:10]}")
    for h in set(re.findall(r'href="#([^"]+)"', new)):
        if h not in ids:
            errs.append(f"broken anchor #{h}")

    # 4. links to other articles
    existing = {p.stem for p in (ASSETS / "articles").glob("*.html")}
    for t in re.findall(r'class="rh" data-id="([^"]+)"', new):
        if t not in existing:
            errs.append(f"link to missing article {t}")
    if "[[" in new:
        errs.append("unresolved [[link]] syntax left in page")
    if "{{" in new:
        errs.append("unrendered {{...}} directive left in page")

    # 5. tags preserved
    if sources:
        old_tags = sum(len(re.findall(r'class="tag tag-', p.read_text(encoding="utf-8"))) for p in sources)
        legend = re.search(r'<p class="tagkey">.*?</p>', new, flags=re.S)
        new_tags = len(re.findall(r'class="tag tag-', new)) - (len(re.findall(r'class="tag tag-', legend.group(0))) if legend else 0)
        if new_tags < old_tags:
            errs.append(f"source tags dropped: {old_tags} -> {new_tags}")

    # 6. metadata
    spatial = a.get("spatial", True)
    for k in ("title", "shortDesc", "blurb", "region", "era", "kind", "infobox", "related", "categories") + (("coords", "places") if spatial else ()):
        if not a.get(k):
            errs.append(f"metadata missing: {k}")
    sd = a.get("shortDesc") or ""
    if len(sd) > 60 or sd.endswith("."):
        errs.append(f"shortDesc must be 60 characters or fewer with no full stop ({len(sd)}): {sd}")
    if not spatial and a.get("coords"):
        errs.append("spatial is false but coords are set")
    for pl in a.get("places") or []:
        if not all(k in pl for k in ("name", "lat", "lon")):
            errs.append(f"place needs name, lat, lon: {pl}")
        elif not (-90 <= pl["lat"] <= 90 and -180 <= pl["lon"] <= 180):
            errs.append(f"place out of range: {pl}")
        sec = pl.get("section")
        if sec and f'id="{sec}"' not in new:
            errs.append(f"place {pl['name']} points at missing section #{sec}")
    cat_all = json.loads((ASSETS / "catalog.json").read_text(encoding="utf-8"))
    for m in a.get("merged_from", []):
        if any(c["id"] == m for c in cat_all):
            errs.append(f"merged page {m} is still listed in catalog.json (run tools/merge.py)")
    if not re.search(r'class="infobox"', new):
        errs.append("no infobox rendered")
    if re.search(r"\bI (found|could not|did not|read|retrieved|recomputed|kept|flagged)\b|\bmy reading\b", re.sub(r"<[^>]+>", " ", new)):
        warns.append("first-person wording remains")

    # 7. lead image (required for every converted article; also the feed thumbnail)
    li = a.get("leadImage") or {}
    if not li.get("file"):
        errs.append("no leadImage in article.json (route map, hero chart or period figure, with caption and alt)")
    else:
        if not (CONTENT / id_ / li["file"]).exists():
            errs.append(f"leadImage file missing: content/{id_}/{li['file']}")
        for k in ("caption", "alt"):
            if not (li.get(k) or "").strip():
                errs.append(f"leadImage has no {k}")
        if not re.search(r'<div class="infobox"><div class="ib-title">.*?</div><div class="ib-img">', new):
            errs.append("lead image not rendered at the top of the infobox")
        cat = json.loads((ASSETS / "catalog.json").read_text(encoding="utf-8"))
        ce = next((c for c in cat if c["id"] == id_), {}).get("leadImage") or {}
        if not ce.get("file") or not (ASSETS / ce["file"]).exists():
            errs.append("leadImage not copied into catalog.json / assets/lead")
        for k in ("thumb", "thumbDark", "hero", "heroDark"):
            if not ce.get(k) or not (ASSETS / ce[k]).exists():
                errs.append(f"feed thumbnail {k} missing (run tools/thumbs.py, then tools/render.py)")

    # 8. size (guideline raised from 300 KB to 2 MB by William, 2026-12-05)
    kb = len(new.encode()) // 1024
    if kb > 2048:
        warns.append(f"large page: {kb} KB (guideline 2 MB)")
    return errs, warns


if __name__ == "__main__":
    targets = sys.argv[1:] or sorted(p.name for p in CONTENT.iterdir() if p.is_dir())
    bad = 0
    for t in targets:
        errs, warns = check(t)
        print(f"== {t}: {'FAIL' if errs else 'ok'}")
        for e in errs:
            print("  ERROR", e)
        for w in warns:
            print("  warn ", w)
        bad += bool(errs)
    sys.exit(1 if bad else 0)
