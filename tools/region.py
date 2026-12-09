#!/usr/bin/env python3
"""Zoomable real-map pack for one article region, from Overture Maps (OpenStreetMap-derived) over public S3.

Usage: python3 tools/region.py great-indian-peninsula      (needs: pip install pyarrow shapely rasterio numpy s3fs scipy)
Writes app/src/main/assets/region-<id>.bin. Spec per article lives in SPECS below.
Layers (v2, zlib): magic 'RH2\\n'; int32 west,south,east,north *1e5 (origin = SW corner); layers urban, water(polygons), river, canal, road1, road2, rail,
route(highlighted historic line, found by routing along the rail network between waypoints; empty in world tiles); then labels:
varint count, each: zigzag lon/lat delta (1e-5 deg from previous, first from origin), rank byte (0 city,1 town), varint len + utf8 name.
After the population grid: a 9th polygon layer, parks (same encoding), ignored by readers that predate it.
Geometry layers: varint feature count, then per feature varint point count, zigzag-varint deltas (first relative to origin).
"""
import sys, re, zlib, struct, heapq, math, pathlib, collections, urllib.request
import numpy as np, rasterio
from rasterio.enums import Resampling
from rasterio.features import shapes
from rasterio.windows import from_bounds
import pyarrow.dataset as ds, pyarrow.fs as pf, pyarrow.compute as pc
from shapely import wkb
from shapely.geometry import shape, box, LineString, Polygon, MultiPolygon, MultiLineString, Point
from shapely.ops import linemerge, substring, unary_union

SPECS = {
  "great-indian-peninsula": dict(
    bbox=(72.5, 16.0, 80.6, 23.6),
    # Historic GIPR routes (1853-1870s): Bombay-Kalyan, the two ghats, Bhusawal, Nagpur, Jubbulpore, Raichur.
    routes=[
      [(18.9398,72.8355),(19.186,72.9759),(19.2354,73.1305),(19.695,73.563),(19.949,73.836),(21.0455,75.7851)],
      [(21.0455,75.7851),(20.71,77.005),(20.84,77.73),(21.1458,79.0882)],
      [(21.0455,75.7851),(21.826,76.352),(22.617,77.762),(23.167,79.95)],
      [(19.2354,73.1305),(18.91,73.33),(18.7557,73.3688),(18.529,73.874),(18.46,74.58),(17.66,75.90),(17.07,76.99),(16.2008,77.3556)],
    ])
}
REL = "overturemaps-us-west-2/release/2026-11-18.0/theme=%s/type=%s/"
fs = pf.S3FileSystem(anonymous=True, region="us-west-2")

# Built-up area = ESA WorldCover 2021 (10 m, Sentinel-1/2) class 50 "built-up", public on AWS (no key). Per ~80 m cell we take the
# share of built-up pixels, smooth it, keep cells >= BUILT_MIN, close small gaps (streets, yards), fill holes smaller than ~0.8 km2
# (so a park inside a town does not punch a hole, but Hyde Park or a bay does) and drop specks. The result is one filled
# "urban footprint" polygon layer that follows real towns and cities and ignores hills, bays and farmland.
WC_URL = "https://esa-worldcover.s3.eu-central-1.amazonaws.com/v200/2021/map/ESA_WorldCover_10m_2021_v200_%s%02d%s%03d_Map.tif"
BUILT_F = 8            # 10 m pixels per cell edge -> ~80 m cells
BUILT_MIN = 0.2        # smoothed built-up share a cell needs
BUILT_HOLE = 120       # cells; holes smaller than this are filled (~0.8 km2)
BUILT_SPECK = 40       # cells; separate patches smaller than this are dropped (~0.25 km2)
OVERLAP = 0.0006       # polygons run this far past the tile edge so neighbouring tiles never show a seam

def _wc_share(W, S, E, N):
    """Built-up share per cell on a grid covering bbox; (array, cell size in degrees) or None when WorldCover has no land here."""
    c = BUILT_F / 12000.0
    nx = max(1, round((E - W) / c)); ny = max(1, round((N - S) / c)); out = np.zeros((ny, nx), np.float32); got = False
    for la in range(math.floor(S / 3) * 3, math.ceil(N / 3) * 3, 3):
        for lo in range(math.floor(W / 3) * 3, math.ceil(E / 3) * 3, 3):
            try: r = rasterio.open(WC_URL % ("N" if la >= 0 else "S", abs(la), "E" if lo >= 0 else "W", abs(lo)))
            except Exception: continue          # ocean-only 3-degree squares have no file
            with r:
                w0, s0, e0, n0 = max(W, lo), max(S, la), min(E, lo + 3), min(N, la + 3)
                c0 = round((w0 - W) / c); c1 = round((e0 - W) / c); r0 = round((N - n0) / c); r1 = round((N - s0) / c)
                if c1 <= c0 or r1 <= r0: continue
                for y in range(r0, r1, 128):
                    y1 = min(y + 128, r1)
                    a = r.read(1, window=from_bounds(w0, N - y1 * c, e0, N - y * c, r.transform), out_shape=((y1 - y) * BUILT_F, (c1 - c0) * BUILT_F))
                    out[y:y1, c0:c1] = (a == 50).reshape(y1 - y, BUILT_F, c1 - c0, BUILT_F).mean((1, 3)); got = True
    return (out, c) if got else None

def _footprint_mask(f):
    from scipy import ndimage as ndi
    m = ndi.gaussian_filter(f, 1.0) >= BUILT_MIN
    m = ndi.binary_closing(np.pad(m, 3), structure=np.ones((3, 3)), iterations=3)[3:-3, 3:-3]
    lab, n = ndi.label(~m)
    if n:
        sz = ndi.sum(~m, lab, range(1, n + 1)); m |= np.isin(lab, [i + 1 for i, s in enumerate(sz) if s < BUILT_HOLE])
    lab, n = ndi.label(m)
    if n:
        sz = ndi.sum(m, lab, range(1, n + 1)); m = np.isin(lab, [i + 1 for i, s in enumerate(sz) if s >= BUILT_SPECK])
    return m

def builtup(BB, chunk=2.0):
    """Built-up footprint (shapely geometry) for bbox BB, from WorldCover; chunked so a 10-degree tile stays small in memory."""
    W, S, E, N = BB; parts_ = []; mg = 0.05
    lon = W
    while lon < E - 1e-9:
        lat = S
        while lat < N - 1e-9:
            cb = (lon, lat, min(lon + chunk, E), min(lat + chunk, N))
            xb = (cb[0] - mg, cb[1] - mg, cb[2] + mg, cb[3] + mg)
            got = _wc_share(*xb)
            if got is not None:
                f, c = got
                if f.max() > BUILT_MIN:
                    m = _footprint_mask(f)
                    if m.any():
                        from scipy import ndimage as ndi
                        up = ndi.zoom(ndi.gaussian_filter(m.astype(np.float32), 1.0), 2, order=1) >= 0.5   # rounded outline, 40 m steps
                        tr = rasterio.transform.from_origin(xb[0], xb[3], c / 2, c / 2)
                        gs = [shape(g).buffer(0) for g, v in shapes(up.astype(np.uint8), mask=up, transform=tr)]
                        u = unary_union(gs).simplify(1.0e-4)
                        u = u.intersection(box(cb[0] - OVERLAP, cb[1] - OVERLAP, cb[2] + OVERLAP, cb[3] + OVERLAP))
                        if not u.is_empty: parts_.append(u)
            lat += chunk
        lon += chunk
    if not parts_: return Polygon()
    u = unary_union(parts_)
    gs = [p for p in (u.geoms if hasattr(u, "geoms") else [u]) if isinstance(p, Polygon) and p.area > 1e-5]
    return MultiPolygon(gs) if gs else Polygon()

def build(BB, routes, dest, label=""):
    """Writes one pack (bbox = west, south, east, north) to dest; returns False when the area has no content."""
    S = {"routes": routes}; CLIP = box(*BB); PCLIP = box(BB[0]-OVERLAP, BB[1]-OVERLAP, BB[2]+OVERLAP, BB[3]+OVERLAP)
    flt = ((pc.field("bbox","xmax")>BB[0])&(pc.field("bbox","xmin")<BB[2])&(pc.field("bbox","ymax")>BB[1])&(pc.field("bbox","ymin")<BB[3]))
    def rows(theme, typ, cols, extra=None):
        f = flt if extra is None else flt & extra
        return ds.dataset(REL % (theme, typ), filesystem=fs, format="parquet").to_table(columns=cols, filter=f).to_pylist()
    def parts(g, poly):
        if g.is_empty: return []
        if g.geom_type == 'GeometryCollection': return [q for x in g.geoms for q in parts(x, poly)]
        if poly:
            gs = g.geoms if isinstance(g, MultiPolygon) else [g]
            return [list(p.exterior.coords) for p in gs if isinstance(p, Polygon)] + \
                   [list(r.coords) for p in gs if isinstance(p, Polygon) for r in p.interiors]
        gs = g.geoms if isinstance(g, MultiLineString) else [g]
        return [list(l.coords) for l in gs if isinstance(l, LineString)]
    LAYERS = ("urban","water","river","canal","road1","road2","rail","route")
    L = {k: [] for k in LAYERS}
    roads = {"road1": [], "road2": []}
    rail_edges = []
    for r in rows("transportation","segment",["geometry","subtype","class","connectors"], (pc.field("subtype") == "rail") | ((pc.field("subtype") == "road") & pc.field("class").isin(["motorway","trunk","primary"]))):
        g = wkb.loads(r["geometry"])
        if r["subtype"] == "rail" and r["class"] in ("standard_gauge","narrow_gauge","unknown","light_rail"):
            cs = sorted(r["connectors"] or [], key=lambda c: c["at"])
            if g.geom_type == "LineString":
                for x, y in zip(cs, cs[1:]):
                    if x["connector_id"] != y["connector_id"] and y["at"] > x["at"]:
                        rail_edges.append((substring(g, x["at"], y["at"], normalized=True), x["connector_id"], y["connector_id"]))
            L["rail"] += parts(g.intersection(CLIP).simplify(2.5e-4), False)
        elif r["subtype"] == "road" and r["class"] in ("motorway","trunk"):
            roads["road1"].append(g)
        elif r["subtype"] == "road" and r["class"] == "primary":
            roads["road2"].append(g)
    for k, gl in roads.items():
        ml = []
        for g in gl:
            ml += list(g.geoms) if g.geom_type == "MultiLineString" else [g]
        m = linemerge(MultiLineString(ml)) if ml else None
        if m is not None:
            for l in (m.geoms if m.geom_type == "MultiLineString" else [m]):
                l = l.intersection(CLIP)
                if l.length > (0.04 if k == "road2" else 0.02): L[k] += parts(l.simplify(5e-4 if k == "road1" else 7e-4), False)
    L["urban"] += parts(builtup(BB).intersection(box(BB[0]-OVERLAP, BB[1]-OVERLAP, BB[2]+OVERLAP, BB[3]+OVERLAP)), True)
    # Parks and public green space (Overture land_use: park, recreation ground); drawn green. Stored after the population grid so older apps ignore it.
    park = []
    for r in rows("base","land_use",["geometry","subtype","class"], (pc.field("subtype") == "park") | (pc.field("class") == "recreation_ground")):
        g = wkb.loads(r["geometry"])
        if g.geom_type in ("Polygon","MultiPolygon") and g.area > 4e-6:
            park += parts(g.intersection(PCLIP).simplify(6e-5), True)
    for r in rows("base","water",["geometry","class"]):
        g = wkb.loads(r["geometry"]); c = r["class"]
        if g.geom_type in ("Polygon","MultiPolygon"):
            if c == "ocean": L["water"] += parts(g.intersection(PCLIP).simplify(2.5e-4), True)
            elif (c in ("lake","reservoir","basin") and g.area > 1.2e-4) or (c == "river" and g.area > 8e-6):
                L["water"] += parts(g.intersection(PCLIP).simplify(1.5e-4), True)
        elif c == "canal" and g.length > 0.12:
            L["canal"] += parts(g.intersection(CLIP).simplify(6e-4), False)
        elif c == "river" and g.length > 0.1:
            L["river"] += parts(g.intersection(CLIP).simplify(6e-4), False)
    # route: Dijkstra over the rail network between waypoints
    adj = collections.defaultdict(list); pos = {}
    for g, ca, cb in rail_edges:
        for l in (g.geoms if g.geom_type == "MultiLineString" else [g]):
            c = list(l.coords)
            if ca == cb: continue
            w = l.length
            adj[ca].append((cb, w, c)); adj[cb].append((ca, w, c[::-1])); pos[ca] = c[0]; pos[cb] = c[-1]
    nodes = list(pos)
    def snap(lat, lon):
        return min(nodes, key=lambda n: (pos[n][0]-lon)**2 + (pos[n][1]-lat)**2)
    def path(a, b):
        dist = {a: 0}; prev = {}; h = [(0, a)]
        while h:
            d, u = heapq.heappop(h)
            if u == b: break
            if d > dist[u]: continue
            for v, w, c in adj[u]:
                if d + w < dist.get(v, 1e9): dist[v] = d + w; prev[v] = (u, c); heapq.heappush(h, (d + w, v))
        if b not in prev: return None
        out = []; u = b
        while u != a: u, c = prev[u]; out.append(c)
        return out[::-1]
    for ri, wps in enumerate(S["routes"]):
        for (a, b) in zip(wps, wps[1:]):
            sa, sb = snap(*a), snap(*b)
            p = path(sa, sb)
            if p is None: print("NO ROUTE", a, b); continue
            line = linemerge(MultiLineString([LineString(c) for c in p])) if len(p) > 1 else LineString(p[0])
            km = sum(distance_km(c) for c in p)
            print("route", ri, a, "->", b, "%.0f km" % km, "snap err", round(math.hypot(pos[sa][0]-a[1], pos[sa][1]-a[0]), 3), round(math.hypot(pos[sb][0]-b[1], pos[sb][1]-b[0]), 3))
            L["route"] += parts(line.simplify(8e-5), False)
    # labels
    labs = []
    for r in rows("divisions","division",["names","class","population","geometry"], pc.field("subtype")=="locality"):
        if r["class"] not in ("city","town"): continue
        g = wkb.loads(r["geometry"]); n = r["names"]["primary"]
        en = dict(r["names"].get("common") or []).get("en") or n
        if not CLIP.contains(g) or not en.isascii(): continue
        labs.append((0 if r["class"]=="city" else 1, -(r["population"] or 0), en, g.x, g.y))
    labs.sort(); labs = labs[:400]
    def vi(n, out):
        while n >= 0x80: out.append((n & 0x7F) | 0x80); n >>= 7
        out.append(n)
    zz = lambda n: (n << 1) ^ (n >> 63)
    ox, oy = round(BB[0]*1e5), round(BB[1]*1e5)
    out = bytearray(b"RH2\n" + struct.pack(">iiii", ox, oy, round(BB[2]*1e5), round(BB[3]*1e5)))
    for k in LAYERS:
        fl = [f for f in L[k] if len(f) >= 2]
        vi(len(fl), out)
        for f in fl:
            vi(len(f), out); px, py = ox, oy
            for x, y in f:
                qx, qy = round(x*1e5), round(y*1e5)
                vi(zz(qx-px), out); vi(zz(qy-py), out); px, py = qx, qy
        print(k, len(fl), "features", len(out)//1024, "KB cumulative")
    vi(len(labs), out); px, py = ox, oy
    for rk, _, n, x, y in labs:
        qx, qy = round(x*1e5), round(y*1e5)
        vi(zz(qx-px), out); vi(zz(qy-py), out); px, py = qx, qy
        out.append(rk); b = n.encode(); vi(len(b), out); out += b
    print("labels", len(labs))
    # Optional population-density block: varint w, h (0 = none) then w*h level bytes (see tools/popdens.py).
    try:
        import popdens
        w, h, lev = popdens.density_grid(BB)
    except Exception as e:
        print("no population grid:", e); w = h = 0; lev = b""
    vi(w, out); vi(h, out); out += lev
    park = [f for f in park if len(f) >= 3]
    vi(len(park), out)
    for f in park:
        vi(len(f), out); px, py = ox, oy
        for x, y in f:
            qx, qy = round(x*1e5), round(y*1e5)
            vi(zz(qx-px), out); vi(zz(qy-py), out); px, py = qx, qy
    print("park", len(park), "features")
    if not any(L[k] for k in ("rail", "road1", "road2", "urban", "river", "canal")) and not any(lev):
        print("empty tile", label); return False
    pathlib.Path(dest).write_bytes(zlib.compress(bytes(out), 9))
    print(dest, pathlib.Path(dest).stat().st_size // 1024, "KB")
    return True

def main(aid):
    S = SPECS[aid]
    build(S["bbox"], S["routes"], pathlib.Path(__file__).resolve().parent.parent / f"app/src/main/assets/region-{aid}.bin", aid)

def distance_km(c):
    return sum(math.hypot((b[0]-a[0])*math.cos(math.radians(a[1]))*111.2, (b[1]-a[1])*111.2) for a, b in zip(c, c[1:]))

if __name__ == "__main__":
    if sys.argv[1] == "tile":      # python3 tools/region.py tile LON0 LAT0 OUTDIR   (10 x 10 degree world tile)
        lon0, lat0 = int(sys.argv[2]), int(sys.argv[3])
        build((lon0, lat0, lon0 + 10, lat0 + 10), [], pathlib.Path(sys.argv[4]) / f"t_{lon0}_{lat0}.bin", f"{lon0},{lat0}")
    else:
        main(sys.argv[1])
