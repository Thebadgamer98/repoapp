#!/usr/bin/env python3
"""Apply article merges and companion pages to catalog.json and the asset folder.

Usage: python3 tools/merge.py            (run after tools/render.py)

article.json fields used
  "merged_from": ["old-id", ...]
      Legacy pages folded into this article. Each is removed from catalog.json and its
      asset page is replaced by a tiny redirect to the article, so old links still land.
  "companions": [{"id", "legacy", "title", "blurb", "kind"}]
      Interactive or animated pages kept beside the article (Gameplan 1, section 2E).
      The legacy page is copied to assets/articles/<id>.html (if not already there) and
      gets a catalog entry with "companionOf": <article id>.
"""
import json, shutil
from pathlib import Path

ROOT = Path(__file__).resolve().parent.parent
CONTENT = ROOT / "content"
ASSETS = ROOT / "app/src/main/assets"

REDIRECT = """<!doctype html><html lang="en"><head><meta charset="utf-8">
<meta name="viewport" content="width=device-width,initial-scale=1">
<meta http-equiv="refresh" content="0;url={to}.html"><title>{title}</title>
<link rel="stylesheet" href="../wiki/wiki.css"></head><body><div class="wrap">
<p class="hatnote">This page has been merged into <a class="rh" data-id="{to}" href="{to}.html">{title}</a>.</p>
</div></body></html>
"""

cpath = ASSETS / "catalog.json"
cat = json.loads(cpath.read_text(encoding="utf-8"))
for d in sorted(p for p in CONTENT.iterdir() if p.is_dir() and (p / "article.json").exists()):
    a = json.loads((d / "article.json").read_text(encoding="utf-8"))
    for old in a.get("merged_from", []):
        if old == d.name or any(c["id"] == old for c in a.get("companions", [])):
            continue
        cat = [c for c in cat if c["id"] != old]
        (ASSETS / "articles" / f"{old}.html").write_text(REDIRECT.format(to=d.name, title=a["title"]), encoding="utf-8")
        print(f"merged {old} -> {d.name}")
    for comp in a.get("companions", []):
        dst = ASSETS / "articles" / f"{comp['id']}.html"
        if comp["id"] != comp.get("legacy", comp["id"]) or not dst.exists():
            shutil.copy(ROOT / "legacy" / f"{comp.get('legacy', comp['id'])}.html", dst)
        e = next((c for c in cat if c["id"] == comp["id"]), None)
        if e is None:
            e = {"id": comp["id"], "region": a["region"], "era": a["era"], "tags": a.get("tags", [])}
            # keep companions next to their article in the feed order
            i = next(i for i, c in enumerate(cat) if c["id"] == d.name)
            cat.insert(i + 1, e)
        e.update({k: comp[k] for k in ("title", "blurb", "kind") if k in comp})
        e["companionOf"] = d.name
        e["sizeKb"] = dst.stat().st_size // 1024
        print(f"companion {comp['id']} of {d.name}")
cpath.write_text(json.dumps(cat, indent=1, ensure_ascii=False), encoding="utf-8")
print(len(cat), "catalog entries")
