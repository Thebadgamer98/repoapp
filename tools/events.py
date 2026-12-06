#!/usr/bin/env python3
"""Collect dated events from content/*/article.json into app/src/main/assets/events.json.

Used by the Home tab's "On this day". Only full yyyy-mm-dd dates are kept. Run after
converting an article:  python3 tools/events.py
"""
import json, re, pathlib

root = pathlib.Path(__file__).resolve().parent.parent
out = []
for p in sorted((root / "content").glob("*/article.json")):
    a = json.loads(p.read_text())
    for e in a.get("events") or []:
        d = e.get("date", "")
        if re.fullmatch(r"\d{4}-\d{2}-\d{2}", d) and e.get("text"):
            out.append({"date": d, "text": e["text"], "article": a["id"]})
out.sort(key=lambda e: e["date"])
dest = root / "app/src/main/assets/events.json"
dest.write_text(json.dumps(out, ensure_ascii=False, indent=0) + "\n")
print(len(out), "events ->", dest)

# "Did you know" facts, one entry per fact, each taken from text already in the article.
facts = []
for p in sorted((root / "content").glob("*/article.json")):
    a = json.loads(p.read_text())
    for t in a.get("facts") or []:
        facts.append({"text": t, "article": a["id"]})
fdest = root / "app/src/main/assets/facts.json"
fdest.write_text(json.dumps(facts, ensure_ascii=False, indent=0) + "\n")
print(len(facts), "facts ->", fdest)
