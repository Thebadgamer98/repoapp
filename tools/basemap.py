#!/usr/bin/env python3
"""Build app/src/main/assets/basemap.json, the offline Places basemap, from Natural Earth (public domain).

Usage: basemap.py land.geojson lakes.geojson borders.geojson admin1_lines.geojson out.json
Inputs: ne_50m_land, ne_50m_lakes, ne_50m_admin_0_boundary_lines_land, ne_10m_admin_1_states_provinces_lines.
Output: {"land":[ring..],"lakes":[ring..],"borders":[line..],"states":[line..]}, each ring/line a flat
list of integers in hundredths of a degree: [lon0, lat0, lon1, lat1, ...].
"""
import json, sys

def dp(pts, eps):
    if len(pts) < 3: return pts
    keep = [False] * len(pts); keep[0] = keep[-1] = True
    stack = [(0, len(pts) - 1)]
    while stack:
        a, b = stack.pop()
        (ax, ay), (bx, by) = pts[a], pts[b]
        dx, dy = bx - ax, by - ay
        n = dx * dx + dy * dy
        best, bi = -1, -1
        for i in range(a + 1, b):
            px, py = pts[i]
            if n == 0: d = (px - ax) ** 2 + (py - ay) ** 2
            else:
                t = max(0, min(1, ((px - ax) * dx + (py - ay) * dy) / n))
                d = (px - ax - t * dx) ** 2 + (py - ay - t * dy) ** 2
            if d > best: best, bi = d, i
        if best > eps * eps:
            keep[bi] = True; stack += [(a, bi), (bi, b)]
    return [p for p, k in zip(pts, keep) if k]

def flat(pts):
    out, last = [], None
    for x, y in pts:
        q = (round(x * 100), round(y * 100))
        if q != last: out += [q[0], q[1]]; last = q
    return out

def lines(geom):
    t, c = geom["type"], geom["coordinates"]
    if t == "LineString": return [c]
    if t == "MultiLineString": return c
    if t == "Polygon": return c
    if t == "MultiPolygon": return [r for p in c for r in p]
    return []

def load(path, eps, keep=lambda p: True, minpts=4):
    out = []
    for f in json.load(open(path))["features"]:
        if not keep(f["properties"]): continue
        for ln in lines(f["geometry"]):
            s = flat(dp([(p[0], p[1]) for p in ln], eps))
            if len(s) >= minpts * 2: out.append(s)
    return out

land_p, lakes_p, borders_p, admin1_p, out = sys.argv[1:6]
keep1 = lambda p: (p.get("adm0_a3") or p.get("ADM0_A3")) in ("USA", "CAN", "GBR", "CUB", "JAM", "MEX")
data = {
    "land": load(land_p, 0.012),
    "lakes": load(lakes_p, 0.02, minpts=5),
    "borders": load(borders_p, 0.015),
    "states": load(admin1_p, 0.03, keep1),
}
json.dump(data, open(out, "w"), separators=(",", ":"))
print({k: (len(v), sum(map(len, v)) // 2) for k, v in data.items()})
