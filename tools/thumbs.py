#!/usr/bin/env python3
"""Rasterise lead images into square feed thumbnails (light and dark).

Usage: python3 tools/thumbs.py [id ...]   (no ids = every content/<id> with a leadImage)
Writes app/src/main/assets/lead/<id>.png and <id>-dark.png (192 x 192 px square, rows and
map pins) and <id>-hero.jpg / <id>-hero-dark.jpg (720 x 540, Featured article card), then
re-run tools/render.py so catalog.json picks up the paths.
"""
import json, sys
from pathlib import Path
from playwright.sync_api import sync_playwright

ROOT = Path(__file__).resolve().parent.parent
CONTENT = ROOT / "content"
ASSETS = ROOT / "app/src/main/assets"
SIZE = 192
SHAPES = [("", 192, 192, "png"), ("-hero", 720, 540, "jpeg")]

targets = sys.argv[1:] or sorted(p.name for p in CONTENT.iterdir()
                                 if p.is_dir() and json.loads((p / "article.json").read_text()).get("leadImage"))
css = (ASSETS / "wiki" / "wiki.css").as_uri()
with sync_playwright() as p:
    b = p.chromium.launch(executable_path="/usr/bin/google-chrome", args=["--no-sandbox"])
    for id_ in targets:
        a = json.loads((CONTENT / id_ / "article.json").read_text(encoding="utf-8"))
        src = CONTENT / id_ / a["leadImage"]["file"]
        if src.suffix == ".svg":
            media = src.read_text(encoding="utf-8").replace("__ALT__", "")
            media = media.replace("<svg ", '<svg preserveAspectRatio="xMidYMid slice" ', 1)
        else:
            media = f'<img src="{src.as_uri()}" style="width:100%;height:100%;object-fit:cover">'
        for shape, w, h, fmt in SHAPES:
            page = (f'<!doctype html><html><head><link rel="stylesheet" href="{css}"><style>'
                    f'html,body{{margin:0;background:var(--land)}}#t{{width:{w}px;height:{h}px;overflow:hidden}}'
                    f'#t svg{{width:100%;height:100%}}</style></head><body><div id="t">{media}</div></body></html>')
            tmp = Path("/tmp") / f"thumb-{id_}{shape}.html"; tmp.write_text(page, encoding="utf-8")
            for scheme, dark in (("light", ""), ("dark", "-dark")):
                ctx = b.new_context(viewport={"width": w, "height": h}, device_scale_factor=1, color_scheme=scheme)
                pg = ctx.new_page(); pg.goto(tmp.as_uri()); pg.wait_for_timeout(200)
                out = ASSETS / "lead" / f"{id_}{shape}{dark}.{'jpg' if fmt == 'jpeg' else 'png'}"
                kw = {"type": "jpeg", "quality": 82} if fmt == "jpeg" else {}
                pg.locator("#t").screenshot(path=str(out), **kw)
                print(f"thumb {out.relative_to(ROOT)} {out.stat().st_size // 1024} KB")
                ctx.close()
    b.close()
