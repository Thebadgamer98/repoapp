"""Build app/src/main/assets/leads.json: the plain-text lead (first paragraphs) of every article.

The app's article sheet (link preview, long-press on a feed card) shows this summary
without opening the article. Articles that have no Wikipedia-style lead fall back to the
catalog blurb. Run after render.py and merge.py:  python3 tools/leads.py
"""
import html
import json
import re
from pathlib import Path

ASSETS = Path(__file__).resolve().parent.parent / "app" / "src" / "main" / "assets"
MAX = 700  # characters kept per lead; the sheet fades the end


def text_of(fragment: str) -> str:
    s = re.sub(r'<sup class="ref">.*?</sup>', "", fragment, flags=re.S)
    s = re.sub(r'<span class="tag[^"]*"[^>]*>.*?</span>', "", s, flags=re.S)
    s = re.sub(r"<[^>]+>", "", s)
    s = html.unescape(s)
    s = re.sub(r"\s+", " ", s).strip()
    return re.sub(r"\s+([,.;:)])", r"\1", s)


def lead_of(page: str) -> str:
    start = page.find('<div class="leadwrap">')
    if start < 0:
        return ""
    end = page.find('<div class="toc">', start)
    if end < 0:
        end = page.find("<h2", start)
    chunk = page[start:end if end > 0 else None]
    # Skip the infobox and maintenance boxes: lead paragraphs are top-level <p> after them.
    ib = chunk.rfind('class="infobox"')
    paras = re.findall(r"<p>(.*?)</p>", chunk[ib if ib > 0 else 0:], flags=re.S)
    out = ""
    for p in paras:
        t = text_of(p)
        if not t:
            continue
        out = (out + "\n\n" + t).strip() if out else t
        if len(out) >= MAX:
            break
    if len(out) > MAX:
        out = out[:MAX].rsplit(" ", 1)[0] + "…"
    return out


def main():
    cat = json.loads((ASSETS / "catalog.json").read_text(encoding="utf-8"))
    leads = {}
    for a in cat:
        f = ASSETS / "articles" / f"{a['id']}.html"
        t = lead_of(f.read_text(encoding="utf-8")) if f.exists() else ""
        leads[a["id"]] = t or a.get("blurb", "")
    (ASSETS / "leads.json").write_text(json.dumps(leads, indent=1, ensure_ascii=False), encoding="utf-8")
    n = sum(1 for a in cat if leads[a["id"]] != a.get("blurb", ""))
    print(f"leads.json: {len(leads)} entries, {n} from article leads, {len(leads) - n} from blurbs")


if __name__ == "__main__":
    main()
