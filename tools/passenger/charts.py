"""Small SVG chart helpers for the Thompson book-review article (phone width, 360 px viewBox)."""
import sys
from pathlib import Path
sys.path.insert(0, str(Path(__file__).resolve().parent.parent / 'dossiers'))
from lib import esc

COL = {'1': 'var(--s1)', '2': 'var(--s2)', '3': 'var(--s3)', '4': 'var(--s4)', '5': 'var(--s5)', 'hot': 'var(--hot)', 'ink': 'var(--ink)', 'muted': 'var(--muted)'}


def _fmt(v, f):
    return f.format(v)


def line(n, title, cap, xs, series, src, ymin, ymax, yticks, yfmt='{:g}', xticks=None, ytitle='', H=230, ref=None, tipfmt='{:g}', xfmt='{}', right=76):
    """series: [(label, colorkey, [values or None], dash(bool))]; xs numeric or str categories."""
    L, R, T, B = 40, right, 14, 30
    W = 360
    pw, ph = W - L - R, H - T - B
    cat = isinstance(xs[0], str)
    if cat:
        X = lambda i: L + pw * i / (len(xs) - 1)
        xt = list(range(len(xs)))
        xtl = {i: xs[i] for i in xt}
    else:
        x0, x1 = xs[0], xs[-1]
        X = lambda i: L + pw * (xs[i] - x0) / (x1 - x0)
        xt = [i for i, x in enumerate(xs) if (xticks and x in xticks)]
        xtl = {i: xfmt.format(xs[i]) for i in xt}
    Y = lambda v: T + ph * (1 - (v - ymin) / (ymax - ymin))
    g = []
    for t in yticks:
        y = Y(t)
        g.append(f'<line x1="{L}" x2="{L+pw}" y1="{y:.1f}" y2="{y:.1f}" stroke="var(--rule)" stroke-width="{1 if t != ymin else 1.4}"/>'
                 f'<text x="{L-5}" y="{y+4:.1f}" text-anchor="end" class="axis" style="fill:var(--muted)">{esc(yfmt.format(t))}</text>')
    for i in xt:
        g.append(f'<text x="{X(i):.1f}" y="{H-12}" text-anchor="middle" class="axis" style="fill:var(--muted)">{esc(str(xtl[i]))}</text>')
        g.append(f'<line x1="{X(i):.1f}" x2="{X(i):.1f}" y1="{T+ph}" y2="{T+ph+4}" stroke="var(--muted)"/>')
    if ytitle:
        g.append(f'<text x="{L}" y="9" class="axis" style="fill:var(--muted)">{esc(ytitle)}</text>')
    if ref:
        v, lab = ref
        g.append(f'<line x1="{L}" x2="{L+pw}" y1="{Y(v):.1f}" y2="{Y(v):.1f}" stroke="var(--ink2)" stroke-width="1" stroke-dasharray="4 3"/>'
                 f'<text x="{L+3}" y="{Y(v)-4:.1f}" class="axis" style="fill:var(--ink2)">{esc(lab)}</text>')
    ends = []
    for lab, ck, vals, dash in series:
        c = COL.get(ck, ck)
        pts = [(X(i), Y(v), xs[i], v) for i, v in enumerate(vals) if v is not None]
        d = 'M' + ' L'.join(f'{x:.1f},{y:.1f}' for x, y, _, _ in pts)
        g.append(f'<path d="{d}" fill="none" stroke="{c}" stroke-width="2.4" stroke-linejoin="round" stroke-linecap="round"{" stroke-dasharray=\"6 4\"" if dash else ""}/>')
        for x, y, xv, v in pts:
            tip = f'{lab}, {xv}: {tipfmt.format(v)}'
            g.append(f'<g tabindex="0" data-tip="{esc(tip)}"><title>{esc(tip)}</title><circle cx="{x:.1f}" cy="{y:.1f}" r="{2.3 if len(pts) < 16 else 1.6}" fill="{c}"/><circle cx="{x:.1f}" cy="{y:.1f}" r="8" fill="transparent"/></g>')
        ends.append([pts[-1][1], lab, c])
    ends.sort(key=lambda e: e[0])
    for i in range(1, len(ends)):
        if ends[i][0] - ends[i-1][0] < 12:
            ends[i][0] = ends[i-1][0] + 12
    for y, lab, c in ends:
        g.append(f'<text x="{L+pw+6}" y="{y+4:.1f}" class="lbl" style="font-size:11px;fill:{c};font-weight:600">{esc(lab)}</text>')
    return (f'<figure><figcaption><b>Figure {n}. {title}</b>{cap}</figcaption>'
            f'<svg viewBox="0 0 {W} {H}" role="img" aria-label="Line chart: {esc(title)}">{"".join(g)}</svg>'
            f'<div class="fsrc">{src}</div></figure>')


def gcols(n, title, cap, cats, series, src, fmt='{:g}', H=210, ymax=None, unit=''):
    """grouped columns: cats [str]; series [(label, colorkey, [values])]"""
    W = 360; L, R, T, B = 8, 8, 22, 44
    k = len(series); ng = len(cats)
    mx = ymax or max(v for _, _, vs in series for v in vs if v is not None)
    gw = (W - L - R) / ng; bw = min(30, gw * .8 / k)
    ph = H - T - B
    g = []
    for gi, c in enumerate(cats):
        x0 = L + gi * gw + (gw - bw * k) / 2
        for si, (lab, ck, vs) in enumerate(series):
            v = vs[gi]
            if v is None: continue
            h = max(1.5, ph * v / mx); x = x0 + si * bw; y = T + ph - h
            tip = f'{c}, {lab}: {fmt.format(v)}{unit}'
            g.append(f'<g tabindex="0" data-tip="{esc(tip)}"><title>{esc(tip)}</title><rect x="{x:.1f}" y="{y:.1f}" width="{bw-1:.1f}" height="{h:.1f}" fill="{COL.get(ck, ck)}"/>'
                     f'<text x="{x+bw/2-.5:.1f}" y="{y-3:.1f}" text-anchor="middle" class="val" style="font-size:9.5px;fill:var(--ink)">{esc(fmt.format(v))}</text></g>')
        parts = c.split('\n')
        for pi, part in enumerate(parts):
            g.append(f'<text x="{L+gi*gw+gw/2:.1f}" y="{H-B+14+pi*12}" text-anchor="middle" class="lbl" style="font-size:10.5px">{esc(part)}</text>')
    g.append(f'<line x1="{L}" x2="{W-R}" y1="{T+ph}" y2="{T+ph}" stroke="var(--rule)"/>')
    leg = ''.join(f'<span><i style="background:{COL.get(ck, ck)}"></i>{esc(lab)}</span>' for lab, ck, _ in series)
    return (f'<figure><figcaption><b>Figure {n}. {title}</b>{cap}</figcaption><div class="legend">{leg}</div>'
            f'<svg viewBox="0 0 {W} {H}" role="img" aria-label="Column chart: {esc(title)}">{"".join(g)}</svg>'
            f'<div class="fsrc">{src}</div></figure>')


def hbars(n, title, cap, items, src, color='var(--s1)', lab_w=118, scale=None, fmt=None):
    """items [(label, value, text, colorkey or None)]"""
    mx = scale or max(i[1] for i in items)
    W = 360; bar_w = W - lab_w - 62
    H = 8 + 24 * len(items)
    g = ''
    for i, it in enumerate(items):
        lab, v, txt = it[:3]; ck = COL.get(it[3], it[3]) if len(it) > 3 and it[3] else color
        y = 4 + 24 * i; w = max(2, bar_w * v / mx)
        tip = f'{lab}: {txt}'
        g += (f'<g tabindex="0" data-tip="{esc(tip)}"><title>{esc(tip)}</title>'
              f'<text x="{lab_w-6}" y="{y+13}" text-anchor="end" class="lbl" style="font-size:11px">{esc(lab)}</text>'
              f'<rect x="{lab_w}" y="{y}" width="{w:.1f}" height="17" fill="{ck}"/>'
              f'<text x="{lab_w+w+5:.1f}" y="{y+13}" class="val">{esc(txt)}</text></g>')
    return (f'<figure><figcaption><b>Figure {n}. {title}</b>{cap}</figcaption>'
            f'<svg viewBox="0 0 {W} {H}" role="img" aria-label="Bar chart: {esc(title)}">{g}</svg>'
            f'<div class="fsrc">{src}</div></figure>')
