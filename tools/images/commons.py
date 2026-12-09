#!/usr/bin/env python3
"""Wikimedia Commons helper for article galleries (build time only).

  commons.py search "query" [n]     list candidate files (title, size, licence)
  commons.py info "File:Name.jpg"   metadata for one file
  commons.py cat "Category:Name" [n] files in a category

Only freely licensed files (PD / CC0 / CC BY / CC BY-SA / GFDL-ok) should be used;
resolve() returns None for anything else. Polite: identifies itself, throttles, retries on 429.
"""
import json, re, sys, time, html, urllib.parse, urllib.request

API = "https://commons.wikimedia.org/w/api.php"
UA = "RailwayHistoryApp-gallery-builder/1.0 (railway history reader app; build tool)"
OK = re.compile(r"^(public domain|pd|ogl|open government|cc0|cc[- ]by|cc[- ]by[- ]sa|gfdl|attribution|no restrictions|copyrighted free use)", re.I)
BAD = re.compile(r"(\bnc\b|non-?commercial|\bnd\b|noderiv|fair use|all rights reserved)", re.I)

def call(**p):
    p.update(format="json", formatversion="2")
    url = API + "?" + urllib.parse.urlencode(p)
    for i in range(6):
        try:
            r = urllib.request.urlopen(urllib.request.Request(url, headers={"User-Agent": UA}), timeout=40)
            time.sleep(1.2)
            return json.load(r)
        except urllib.error.HTTPError as e:
            if e.code in (429, 503):
                time.sleep(8 * (i + 1)); continue
            raise
    raise RuntimeError("rate limited")

def strip(s): return html.unescape(re.sub(r"<[^>]+>", "", s or "")).strip()

def parse(page, width=720):
    ii = (page.get("imageinfo") or [None])[0]
    if not ii: return None
    m = ii.get("extmetadata", {})
    g = lambda k: strip(m.get(k, {}).get("value", ""))
    lic = g("LicenseShortName") or g("License")
    ok = bool(OK.match(lic)) and not BAD.search(lic) and g("Restrictions") == "" and not g("NonFree")
    return {"title": page["title"], "licence": lic, "licence_url": g("LicenseUrl"), "free": ok,
            "author": g("Artist"), "credit": g("Credit"), "desc": g("ImageDescription")[:300],
            "date": g("DateTimeOriginal"), "w": ii.get("width"), "h": ii.get("height"),
            "mime": ii.get("mime"), "page": ii.get("descriptionurl"),
            "thumb": ii.get("thumburl"), "url": ii.get("url")}

PROPS = dict(prop="imageinfo", iiprop="url|size|mime|extmetadata", iiurlwidth=720)

def info(titles):
    out = {}
    for i in range(0, len(titles), 20):
        d = call(action="query", titles="|".join(titles[i:i+20]), redirects=1, **PROPS)
        for p in d["query"]["pages"]:
            if not p.get("missing"): out[p["title"]] = parse(p)
    return out

def search(q, n=15):
    d = call(action="query", generator="search", gsrsearch=q + " filetype:bitmap", gsrnamespace=6, gsrlimit=n, **PROPS)
    return [parse(p) for p in sorted(d.get("query", {}).get("pages", []), key=lambda p: p.get("index", 0)) if parse(p)]

def cat(c, n=40):
    d = call(action="query", generator="categorymembers", gcmtitle=c, gcmtype="file", gcmlimit=n, **PROPS)
    return [parse(p) for p in d.get("query", {}).get("pages", []) if parse(p)]

def show(rs):
    for r in rs:
        print(("OK " if r["free"] else "-- "), r["title"], f'{r["w"]}x{r["h"]}', "|", r["licence"], "|", r["author"][:40], "|", r["desc"][:80])

if __name__ == "__main__":
    c = sys.argv[1]
    if c == "search": show(search(sys.argv[2], int(sys.argv[3]) if len(sys.argv) > 3 else 15))
    elif c == "info": show(info(sys.argv[2:]).values())
    elif c == "cat": show(cat(sys.argv[2], int(sys.argv[3]) if len(sys.argv) > 3 else 40))
