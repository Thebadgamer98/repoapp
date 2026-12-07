import json, math, html, re
from pathlib import Path
ROOT = Path('/home/user/repoapp')

def esc(s): return html.escape(s, quote=False)

def tbl(head, rows, left=(0,)):
    h = '<table><thead><tr>' + ''.join(f'<th class="l">{c}</th>' if i in left else f'<th>{c}</th>' for i, c in enumerate(head)) + '</tr></thead><tbody>\n'
    for r in rows:
        h += '<tr>' + ''.join(f'<td class="l">{c}</td>' if i in left else f'<td>{c}</td>' for i, c in enumerate(r)) + '</tr>\n'
    return h + '</tbody></table>'

def bars(n, title, cap, items, src, color='var(--accent)', unit=''):
    """items: [(label, value, text)]"""
    mx = max(v for _, v, _ in items) or 1
    H = 8 + 26 * len(items)
    g = ''
    for i, (lab, v, txt) in enumerate(items):
        y = 4 + 26 * i
        w = max(2, 170 * v / mx)
        g += (f'<g tabindex="0" data-tip="{esc(lab)}: {esc(txt)}"><title>{esc(lab)}: {esc(txt)}</title>'
              f'<text x="144" y="{y+12}" text-anchor="end" class="lbl">{esc(lab)}</text>'
              f'<rect x="150" y="{y}" width="{w:.1f}" height="16" fill="{color}"/>'
              f'<text x="{150+w+5:.1f}" y="{y+12}" class="val">{esc(txt)}</text></g>')
    return (f'<figure><figcaption><b>Figure {n}. {title}</b>{cap}</figcaption>'
            f'<svg viewBox="0 0 360 {H}" role="img" aria-label="Bar chart: {esc(title)}">{g}</svg>'
            f'<div class="fsrc">{src}</div></figure>')

def cols(n, title, cap, items, src, color='var(--accent)'):
    """vertical columns: items [(label, value, text)]"""
    mx = max(v for _, v, _ in items) or 1
    k = len(items); bw = min(40, 300 / k * .7); step = 300 / k
    g = ''
    for i, (lab, v, txt) in enumerate(items):
        h = max(2, 110 * v / mx); x = 30 + i * step + (step - bw) / 2
        g += (f'<g tabindex="0" data-tip="{esc(lab)}: {esc(txt)}"><title>{esc(lab)}: {esc(txt)}</title>'
              f'<rect x="{x:.1f}" y="{135-h:.1f}" width="{bw:.1f}" height="{h:.1f}" fill="{color}"/>'
              f'<text x="{x+bw/2:.1f}" y="{130-h:.1f}" text-anchor="middle" class="val">{esc(txt)}</text>'
              f'<text x="{x+bw/2:.1f}" y="150" text-anchor="middle" class="lbl">{esc(lab)}</text></g>')
    return (f'<figure><figcaption><b>Figure {n}. {title}</b>{cap}</figcaption>'
            f'<svg viewBox="0 0 360 158" role="img" aria-label="Column chart: {esc(title)}">{g}'
            f'<line x1="26" x2="340" y1="135" y2="135" stroke="var(--rule)"/></svg>'
            f'<div class="fsrc">{src}</div></figure>')

def mkmap(lines, towns, key, note, labels=(), size=330, shift=(0,0), kw=190, kpos='bl', m=38, vs=1.0):
    """lines: [(pts[(lat,lon)], cls, title)]; towns: [(name,lat,lon,anchor,bold)]; labels:[(text,lat,lon,italic)]"""
    allp = [p for l in lines for p in l[0]] + [(t[1], t[2]) for t in towns]
    la0 = min(p[0] for p in allp); la1 = max(p[0] for p in allp)
    lo0 = min(p[1] for p in allp); lo1 = max(p[1] for p in allp)
    cl = math.cos(math.radians((la0 + la1) / 2))
    w = (lo1 - lo0) * cl or 1e-6; h = (la1 - la0) or 1e-6
    sc = (size - 2 * m) / max(w, h)
    ox = (size - w * sc) / 2 + shift[0]; oy = (size - h * sc) / 2 - 12 + shift[1]
    def P(la, lo): return (ox + (lo - lo0) * cl * sc, oy + (la1 - la) * vs * sc)
    s = f'<svg class="lead-svg" viewBox="0 0 {size} {size}" role="img" aria-label="__ALT__"><rect width="{size}" height="{size}" fill="var(--land)" stroke="var(--rule)"/>'
    for t, la, lo, it in labels:
        x, y = P(la, lo)
        s += f'<text x="{x:.1f}" y="{y:.1f}" text-anchor="middle" class="sm-sub"{" font-style=\"italic\"" if it else ""}>{esc(t)}</text>'
    for pts, cls, title in lines:
        pp = ' '.join('%.1f,%.1f' % P(*p) for p in pts)
        s += f'<polyline points="{pp}" class="{cls}"><title>{esc(title)}</title></polyline>'
    for tw in towns:
        name, la, lo, anc, bold = tw[:5]
        ddy = tw[5] if len(tw) > 5 else 0
        x, y = P(la, lo)
        dx = 7 if anc == 'start' else -7
        s += (f'<circle cx="{x:.1f}" cy="{y:.1f}" r="4" class="sm-town"/>'
              f'<text x="{x+dx:.1f}" y="{y+4+ddy:.1f}" text-anchor="{anc}" class="sm-name"{" style=\"font-weight:700\"" if bold else ""}>{esc(name)}</text>')
    kh = 20 * len(key) + 6
    ky = size-kh-14 if kpos=='bl' else 10
    s += f'<g transform="translate(10,{ky})"><rect x="-4" y="-4" width="{kw}" height="{kh}" fill="var(--panel)" stroke="var(--rule)" opacity=".92"/>'
    for i, (cls, lab) in enumerate(key):
        s += f'<line x1="0" x2="22" y1="{i*20+8}" y2="{i*20+8}" class="{cls}"/><text x="28" y="{i*20+12}" class="sm-key">{esc(lab)}</text>'
    s += '</g>'
    s += f'<text x="{size-8}" y="{size-5}" text-anchor="end" class="sm-sub">{esc(note)}</text></svg>'
    return s

def parse_refs(md_path):
    """numbered list in the dossier's sources section -> [{n, html}] (links stripped to text)"""
    txt = Path(md_path).read_text()
    txt = txt[txt.rfind('SOURCES'):]
    out = []
    for m in re.finditer(r'^\s*(\d+)\.\s+(.*)$', txt, re.M):
        t = m.group(2)
        t = re.sub(r'\[([^\]]*)\]\([^)]*\)', r'\1', t)
        t = re.sub(r'`', '', t)
        t = re.sub(r'^\*{0,2}\[S?\d+\]\*{0,2}\s*', '', t)
        t = re.sub(r'\*\*([^*]+)\*\*', r'\1', t)
        t = re.sub(r'\*([^*]+)\*', r'<i>\1</i>', t)
        t = re.sub(r'\s*URL:.*?(?=Useful for)', ' ', t)
        t = re.sub(r'\s*URL:.*$', '', t)
        out.append({'n': int(m.group(1)), 'html': esc(t).replace('&lt;i&gt;', '<i>').replace('&lt;/i&gt;', '</i>')})
    return out

def write(id_, meta, body, tables=None, figures=None, refs=None, lead=None):
    d = ROOT / 'content' / id_
    (d / 'tables').mkdir(parents=True, exist_ok=True); (d / 'figures').mkdir(exist_ok=True)
    (d / 'article.json').write_text(json.dumps(meta, ensure_ascii=False, indent=1))
    (d / 'body.html').write_text(body)
    for k, v in (tables or {}).items(): (d / 'tables' / f'{k}.html').write_text(v)
    for k, v in (figures or {}).items(): (d / 'figures' / f'{k}.html').write_text(v)
    (d / 'refs.json').write_text(json.dumps(refs or [], ensure_ascii=False, indent=1))
    if lead: (d / 'lead.svg').write_text(lead)
