#!/usr/bin/env python3
"""Pull figures, tables and the source list out of a legacy page into content/<id>/.

Usage: python3 tools/extract.py <id>
Figures and tables are saved as fragments (refs and tags already converted to the
authoring DSL) so body.html can pull them in with {{figure:NAME}} / {{table:NAME}}.
"""
import json, re, sys
from pathlib import Path

ROOT = Path(__file__).resolve().parent.parent
TAGS = {"reported": "R", "derived": "D", "inferred": "I", "estimated": "E", "est": "E", "sec": "S", "secondary": "S"}


def dsl(h: str) -> str:
    """Convert legacy markup to the authoring DSL."""
    def sup(m):
        nums = re.findall(r'href="#fn?(\d+)"', m.group(1))
        return "{{r:%s}}" % ",".join(nums) if nums else m.group(0)
    h = re.sub(r"<sup[^>]*>(.*?)</sup>", sup, h, flags=re.S)
    h = re.sub(r'<span class="tag tag-(\w+)">\w+</span>',
               lambda m: "{{%s}}" % TAGS.get(m.group(1), m.group(1)[:1].upper()), h)
    return h


def left_first_cells(t: str) -> str:
    """Text-like first column: add class l to the first cell of every row that has none."""
    def row(m):
        r = m.group(0)
        return re.sub(r"<(td|th)(?![^>]*class=)([^>]*)>", r'<\1 class="l"\2>', r, count=1)
    return re.sub(r"<tr.*?</tr>", row, t, flags=re.S)


def main(id_: str):
    s = (ROOT / "legacy" / f"{id_}.html").read_text(encoding="utf-8")
    out = ROOT / "content" / id_
    (out / "figures").mkdir(parents=True, exist_ok=True)
    (out / "tables").mkdir(parents=True, exist_ok=True)

    body = s[s.find("<body"):]
    figs = re.findall(r"<figure.*?</figure>", body, flags=re.S)
    print("FIGURES")
    for i, f in enumerate(figs, 1):
        cap = re.search(r"<figcaption><b>(.*?)</b>", f, re.S)
        (out / "figures" / f"fig{i}.html").write_text(dsl(f), encoding="utf-8")
        print(f"  fig{i}: {re.sub('<[^>]+>', '', cap.group(1)) if cap else '?'}  ({len(f)//1024} KB)")

    nofig = re.sub(r"<figure.*?</figure>", "", body, flags=re.S)
    tbls = re.findall(r"<table.*?</table>", nofig, flags=re.S)
    print("TABLES")
    for i, t in enumerate(tbls, 1):
        first = re.sub(r"<[^>]+>", " ", t)[:90].split()
        (out / "tables" / f"t{i}.html").write_text(left_first_cells(dsl(t)), encoding="utf-8")
        print(f"  t{i}: {' '.join(first)}")

    # source list: <li id="f12"> / <li id="fn3">
    refs = []
    for m in re.finditer(r'<li id="fn?(\d+)">(.*?)</li>', body, flags=re.S):
        refs.append({"n": int(m.group(1)), "html": dsl(m.group(2).strip())})
    (out / "refs.json").write_text(json.dumps(refs, indent=1, ensure_ascii=False), encoding="utf-8")
    print("REFS", len(refs))


if __name__ == "__main__":
    main(sys.argv[1])
