#!/usr/bin/env python3
"""Phone-width screenshots (light and dark) plus overflow and console-error checks.
Usage: python3 tools/shot.py <id> [outdir]
"""
import sys
from pathlib import Path
from playwright.sync_api import sync_playwright

ROOT = Path(__file__).resolve().parent.parent
id_ = sys.argv[1]
out = Path(sys.argv[2] if len(sys.argv) > 2 else "/tmp/shots"); out.mkdir(parents=True, exist_ok=True)
url = (ROOT / "app/src/main/assets/articles" / f"{id_}.html").as_uri()
with sync_playwright() as p:
    b = p.chromium.launch(executable_path="/usr/bin/google-chrome", args=["--no-sandbox"])
    for scheme in ("light", "dark"):
        ctx = b.new_context(viewport={"width": 400, "height": 800}, device_scale_factor=2, color_scheme=scheme)
        pg = ctx.new_page(); errs = []
        pg.on("pageerror", lambda e: errs.append(str(e)))
        pg.goto(url); pg.wait_for_timeout(500)
        sw = pg.evaluate("document.documentElement.scrollWidth"); h = pg.evaluate("document.documentElement.scrollHeight")
        print(f"{id_} {scheme}: scrollWidth={sw} (viewport 400) height={h} errors={errs}")
        pg.screenshot(path=str(out / f"{id_}-{scheme}.png"), full_page=True)
        ctx.close()
    b.close()
