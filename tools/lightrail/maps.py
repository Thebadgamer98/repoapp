"""Detailed case-study maps for content/light-railways-england: real coast/rivers/roads/rail from Overture, with the light
lines drawn from station coordinates (Wikipedia station articles). Run from repo root: python3 tools/lightrail/maps.py [name ...]
Writes content/light-railways-england/figures/map-<name>.html (and lead.svg for 'lead'). Alignment between stations is straight-line: schematic."""
import sys, math, html
from pathlib import Path
sys.path.insert(0, str(Path(__file__).parent))
from ov import basemap
from specs import SPECS
OUT = Path(__file__).resolve().parents[2] / 'content/light-railways-england'
esc = lambda s: html.escape(html.unescape(s), quote=False)
W = 360

import heapq
def snap_route(rail, pts, maxd=0.012, ratio=1.9):
    """Follow the Overture rail graph between consecutive stations where it connects; else straight. pts are (lat, lon)."""
    adj = {}
    key = lambda x, y: (round(x, 6), round(y, 6))
    for c in rail:
        for a, b in zip(c, c[1:]):
            ka, kb = key(*a), key(*b); d = math.hypot(a[0] - b[0], (a[1] - b[1]))
            adj.setdefault(ka, []).append((kb, d)); adj.setdefault(kb, []).append((ka, d))
    nodes = list(adj)
    def near(la, lo):
        n = min(nodes, key=lambda n: (n[0] - lo) ** 2 + (n[1] - la) ** 2) if nodes else None
        return n if n and math.hypot(n[0] - lo, n[1] - la) < maxd else None
    out = [pts[0]]
    for a, b in zip(pts, pts[1:]):
        na, nb = near(*a), near(*b); path = None
        if na and nb:
            dist = {na: 0}; prev = {}; q = [(0, na)]
            while q:
                d, u = heapq.heappop(q)
                if u == nb: break
                if d > dist.get(u, 1e9): continue
                for v, w in adj[u]:
                    if d + w < dist.get(v, 1e9): dist[v] = d + w; prev[v] = u; heapq.heappush(q, (d + w, v))
            if nb in dist and dist[nb] < ratio * math.hypot(a[0] - b[0], (a[1] - b[1])) + 0.01:
                path = [nb]
                while path[-1] != na: path.append(prev[path[-1]])
                path = [(la, lo) for lo, la in reversed(path)]
        out += (path or []) + [b]
        if path is None: spec_log.append((a, b))
    return out
spec_log = []

def render(spec, lead=False):
    BB = spec['bbox']; lo0, la0, lo1, la1 = BB
    cl = math.cos(math.radians((la0 + la1) / 2))
    k = W / ((lo1 - lo0) * cl); H = round((la1 - la0) * k)
    P = lambda la, lo: ((lo - lo0) * cl * k, (la1 - la) * k)
    def pts(c): return ' '.join('%.1f,%.1f' % (P(y, x)) for x, y in c)
    b = basemap(BB, **spec.get('bm', {}))
    s = f'<svg class="{"lead-svg" if lead else "fig-map"}" viewBox="0 0 {W} {H}" role="img" aria-label="{esc(spec["alt"])}">'
    s += f'<rect width="{W}" height="{H}" fill="var(--land)" stroke="var(--rule)"/>'
    for kind in ('sea', 'water'):
        for poly in b[kind]:
            d = ' '.join('M' + ' L'.join('%.1f,%.1f' % P(y, x) for x, y in ring) + 'Z' for ring in poly)
            st = '' if kind == 'sea' else ' stroke="var(--river)" stroke-width=".5" vector-effect="non-scaling-stroke"'
            s += f'<path d="{d}" fill="var(--water)" fill-rule="evenodd"{st}/>'
    if not spec.get('nobase'):
        for c in b['river']: s += f'<polyline points="{pts(c)}" fill="none" stroke="var(--river)" stroke-width=".7" vector-effect="non-scaling-stroke"/>'
        for c in b['road2']: s += f'<polyline points="{pts(c)}" fill="none" stroke="var(--rule)" stroke-width=".7" vector-effect="non-scaling-stroke"/>'
        for c in b['road']: s += f'<polyline points="{pts(c)}" fill="none" stroke="var(--muted)" stroke-width="1" opacity=".55" vector-effect="non-scaling-stroke"/>'
        for c in b['rail']: s += f'<polyline points="{pts(c)}" fill="none" stroke="var(--ink2)" stroke-width="1.1" stroke-dasharray="6 2" vector-effect="non-scaling-stroke"/>'
    for ln in spec['lines']:
        cls, title, c = ln[:3]
        if cls == 'sm-new' and not lead and not spec.get('nosnap'): c = snap_route(b['rail'], c)
        s += f'<polyline points="{" ".join("%.1f,%.1f" % P(*p) for p in c)}" class="{cls}"><title>{esc(title)}</title></polyline>'
    for t in spec.get('labels', []):
        x, y = P(t[1], t[2]); s += f'<text x="{x:.1f}" y="{y:.1f}" text-anchor="{t[3] if len(t)>3 else "middle"}" class="sm-sub" font-style="italic">{esc(t[0])}</text>'
    for st in spec['stations']:
        name, la, lo, anc = st[:4]; bold = st[4] if len(st) > 4 else False; dy = st[5] if len(st) > 5 else 0; dx = st[6] if len(st) > 6 else 0
        x, y = P(la, lo); r = 3.6 if bold else 2.6
        off = (6 if anc == 'start' else -6) + dx
        s += (f'<circle cx="{x:.1f}" cy="{y:.1f}" r="{r}" class="sm-town"/>'
              f'<text x="{x+off:.1f}" y="{y+4+dy:.1f}" text-anchor="{anc}" class="sm-name"{" style=\"font-weight:700\"" if bold else ""}>{esc(name)}</text>')
    for t in spec.get('ctx', []):   # context towns: small, muted
        x, y = P(t[1], t[2]); anc = t[3] if len(t) > 3 else 'start'; dy = t[4] if len(t) > 4 else 0
        s += f'<circle cx="{x:.1f}" cy="{y:.1f}" r="1.8" fill="var(--muted)"/><text x="{x+(5 if anc=="start" else -5):.1f}" y="{y+3.5+dy:.1f}" text-anchor="{anc}" class="sm-sub">{esc(t[0])}</text>'
    key = [k for k in spec['key'] if k[0] != 'sm-sub']; kh = (17 * len(key) + 6) if key else 0; kw = spec.get('kw', 190); kx, ky = 8, H + 12
    s = s.replace(f'viewBox="0 0 {W} {H}"', f'viewBox="0 0 {W} {H+(kh+16 if key else 0)}"', 1)
    if key: s += f'<g transform="translate({kx},{ky})"><rect x="-4" y="-4" width="{kw}" height="{kh}" fill="var(--panel)" stroke="var(--rule)" opacity=".93"/>'
    for i, (cls, lab) in enumerate(key):
        s += f'<line x1="0" x2="22" y1="{i*17+7}" y2="{i*17+7}" class="{cls}"/><text x="28" y="{i*17+11}" class="sm-key">{esc(lab)}</text>'
    if key: s += '</g>'
    km = spec.get('scale', 5); sw = km * k / 111.32
    s += (f'<g transform="translate({W-14-sw:.1f},{H-18})"><line x1="0" x2="{sw:.1f}" y1="0" y2="0" stroke="var(--ink)" stroke-width="2"/>'
          f'<line x1="0" x2="0" y1="-3" y2="3" stroke="var(--ink)"/><line x1="{sw:.1f}" x2="{sw:.1f}" y1="-3" y2="3" stroke="var(--ink)"/>'
          f'<text x="{sw/2:.1f}" y="-5" text-anchor="middle" class="sm-sub">{km} km</text></g>')
    s += f'<text x="{W-6}" y="{H-4}" text-anchor="end" class="sm-sub" style="font-size:9px">Map: Overture Maps (OSM){" · alignment approximate" if not spec.get('nobase') else ''}</text>'
    if not spec.get('nobase'): s += f'<text x="{W-6}" y="{H+kh+8}" text-anchor="end" class="sm-sub" style="font-size:9px">Dashes: existing railways (Overture)</text>'
    s += '</svg>'
    return s

def main():
    names = sys.argv[1:] or list(SPECS)
    for n in names:
        sp = SPECS[n]
        if n == 'lead':
            (OUT / 'lead.svg').write_text(render(sp, lead=True)); print('lead.svg'); continue
        svg = render(sp)
        fig = f'<figure><figcaption><b>Figure {sp["fig"]}. {esc(sp["title"])}</b>{sp["cap"]}</figcaption>{svg}</figure>'
        (OUT / 'figures' / f'map-{n}.html').write_text(fig); print(n, len(svg))
main()
