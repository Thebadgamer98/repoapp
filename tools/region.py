#!/usr/bin/env python3
"""Zoomable real-map pack for one article region, from Overture Maps (OpenStreetMap-derived) over public S3.

Usage: python3 tools/region.py great-indian-peninsula      (needs: pip install pyarrow shapely rasterio numpy s3fs)
Writes app/src/main/assets/region-<id>.bin. Spec per article lives in SPECS below.
Layers (v2, zlib): magic 'RH2\\n'; int32 west,south,east,north *1e5 (origin = SW corner); layers urban, water(polygons), river, canal, road1, road2, rail,
route(highlighted historic line, found by routing along the rail network between waypoints; empty in world tiles); then labels:
varint count, each: zigzag lon/lat delta (1e-5 deg from previous, first from origin), rank byte (0 city,1 town), varint len + utf8 name.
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

BUILT_USE = ["residential", "developed", "construction", "institutional", "medical", "education"]
BUILT_DENS = 1000      # people / km2 (HRSL) that counts as built up where land-use polygons are missing
_HR = None

def _hrsl_density(W, S, E, N, fine=0.000277778 * 8):
    """People per km2 on a ~220 m grid for the bbox, or None when HRSL has no data there."""
    global _HR
    if _HR is None:
        b = "https://dataforgood-fb-data.s3.amazonaws.com/hrsl-cogs/hrsl_general/"
        v = urllib.request.urlopen(b + "hrsl_general-latest.vrt").read().decode()
        _HR = (b, re.findall(r'(v[0-9.]+/cog_globallat_-?\d+_lon_-?\d+_general[^<]*)', v))
    b, tiles = _HR
    nx = round((E - W) / fine); ny = round((N - S) / fine); a0 = np.zeros((ny, nx), np.float32); got = False
    for t in tiles:
        m = re.search(r'lat_(-?\d+)_lon_(-?\d+)', t); la, lo = int(m[1]), int(m[2])
        if not (la - 10 < N and la + 20 > S and lo - 10 < E and lo + 20 > W): continue
        with rasterio.open(b + t) as r:
            bb = r.bounds; w0, s0, e0, n0 = max(W, bb.left), max(S, bb.bottom), min(E, bb.right), min(N, bb.top)
            if w0 >= e0 or s0 >= n0: continue
            c0 = round((w0 - W) / fine); c1 = round((e0 - W) / fine); r0 = round((N - n0) / fine); r1 = round((N - s0) / fine)
            if c1 <= c0 or r1 <= r0: continue
            a = r.read(1, window=from_bounds(w0, s0, e0, n0, r.transform), out_shape=(r1 - r0, c1 - c0), resampling=Resampling.average, boundless=False)
            sub = a0[r0:r1, c0:c1]; np.maximum(sub, np.nan_to_num(a).astype(np.float32), out=sub); got = True
    if not got: return None
    lats = N - (np.arange(ny) + 0.5) * fine
    km2 = (fine * 111.32 * np.cos(np.radians(lats))) * (fine * 110.57)
    return a0 / km2[:, None]

def builtup(BB, chunk=2.0):
    """Built-up footprint (shapely geometry) = OSM land-use polygons (residential, commercial, industrial, ...) joined with
    HRSL cells >= BUILT_DENS people/km2, closed over ~100 m gaps. Overture base/land_cover 'urban' is NOT used: it is a coarse
    raster product that misses most cities and fills bays."""
    W, S, E, N = BB; parts_ = []; d = 0.001
    lon = W
    while lon < E - 1e-9:
        lat = S
        while lat < N - 1e-9:
            cb = (lon, lat, min(lon + chunk, E), min(lat + chunk, N)); m = 0.01
            xb = (cb[0] - m, cb[1] - m, cb[2] + m, cb[3] + m)
            f = ((pc.field("bbox","xmax")>xb[0])&(pc.field("bbox","xmin")<xb[2])&(pc.field("bbox","ymax")>xb[1])&(pc.field("bbox","ymin")<xb[3])&pc.field("subtype").isin(BUILT_USE))
            rs = ds.dataset(REL % ("base", "land_use"), filesystem=fs, format="parquet").to_table(columns=["geometry"], filter=f).to_pylist()
            gs = []
            for r in rs:
                g = wkb.loads(r["geometry"])
                if g.geom_type in ("Polygon", "MultiPolygon"): gs.append(g.buffer(d))
            try: dens = _hrsl_density(*xb)
            except Exception as e: print("no HRSL for chunk", cb, e); dens = None
            if dens is not None:
                mask = (dens >= BUILT_DENS).astype(np.uint8)
                if mask.any():
                    tr = rasterio.transform.from_bounds(*xb, mask.shape[1], mask.shape[0])
                    gs += [shape(g).buffer(0.0015) for g, v in shapes(mask, mask=mask > 0, transform=tr)]
            if gs:
                u = unary_union(gs).buffer(-d).intersection(box(*cb))
                if not u.is_empty: parts_.append(u)
            lat += chunk
        lon += chunk
    if not parts_: return Polygon()
    u = unary_union(parts_).simplify(4e-4)
    gs = [p for p in (u.geoms if hasattr(u, "geoms") else [u]) if isinstance(p, Polygon) and p.area > 1.5e-5]
    return MultiPolygon(gs) if gs else Polygon()

def build(BB, routes, dest, label=""):
    """Writes one pack (bbox = west, south, east, north) to dest; returns False when the area has no content."""
    S = {"routes": routes}; CLIP = box(*BB)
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
    L["urban"] += parts(builtup(BB), True)
    for r in rows("base","water",["geometry","class"]):
        g = wkb.loads(r["geometry"]); c = r["class"]
        if g.geom_type in ("Polygon","MultiPolygon"):
            if c == "ocean": L["water"] += parts(g.intersection(CLIP).simplify(2.5e-4), True)
            elif c in ("lake","reservoir","basin") and g.area > 1.2e-4:
                L["water"] += parts(g.intersection(CLIP).simplify(1.5e-4), True)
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
