#!/usr/bin/env python3
"""Resolve content/<id>/images.json against Wikimedia Commons.

images.json is hand-written: {"items":[{"file":"File:Name.jpg","key":"short","caption":"...",
"alt":"...","gallery":true,"inline":false}]}
Run:  python3 tools/images/build.py <id> [id ...]
It fills in (and rewrites) per item: licence, licence_url, author, page, w, h, thumb (960px), tile (500px).
Items that are missing on Commons or are not freely licensed are dropped with a message; nothing is
bundled in the APK - the reader loads the thumbnails from upload.wikimedia.org at runtime (HTTP-cached).
tools/render.py turns {{image:key}} into an inline figure and {{gallery}} into a Gallery section.
"""
import json, re, sys
from pathlib import Path
sys.path.insert(0, str(Path(__file__).parent))
import commons

ROOT = Path(__file__).resolve().parents[2]

def resize(orig_url, orig_w, w):
    """Standard-width thumbnail URL on upload.wikimedia.org (the original if it is no wider than w)."""
    orig_url = orig_url.split("?")[0]
    m = re.match(r"https://upload\.wikimedia\.org/wikipedia/commons/(\w/\w\w)/(.+)$", orig_url)
    if not m or orig_w <= w:
        return orig_url
    shard, name = m.groups()
    ext = ".png" if name.lower().endswith((".svg", ".tif", ".tiff")) else ""
    return f"https://upload.wikimedia.org/wikipedia/commons/thumb/{shard}/{name}/{w}px-{name}{ext}"

def build(id_):
    p = ROOT / "content" / id_ / "images.json"
    spec = json.loads(p.read_text(encoding="utf-8"))
    titles = [it["file"] if it["file"].startswith("File:") else "File:" + it["file"] for it in spec["items"]]
    got = commons.info([t.replace("_", " ") for t in titles])
    out = []
    for it, t in zip(spec["items"], titles):
        r = got.get(t.replace("_", " "))
        if not r:
            print(f"  {id_}: MISSING {t}"); continue
        if not r["free"]:
            print(f"  {id_}: NOT FREE ({r['licence']}) {t}"); continue
        if not re.search(r"image/(jpeg|png|svg|webp|gif)", r["mime"] or ""):
            print(f"  {id_}: unsupported mime {r['mime']} {t}"); continue
        it = dict(it, file=r["title"], licence=r["licence"], licence_url=r["licence_url"], author=r["author"] or "Unknown author",
                  page=r["page"], w=r["w"], h=r["h"], thumb=resize(r["url"], r["w"], 960), tile=resize(r["url"], r["w"], 500))
        out.append(it)
    spec["items"] = out
    p.write_text(json.dumps(spec, indent=1, ensure_ascii=False) + "\n", encoding="utf-8")
    print(f"{id_}: {len(out)}/{len(titles)} images resolved")

if __name__ == "__main__":
    for i in sys.argv[1:]: build(i)
