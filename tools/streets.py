#!/usr/bin/env python3
"""Street-level test layer for one area, from Overture Maps (OpenStreetMap-derived roads, rail, water, parks).

Writes app/src/main/assets/streets-sf.bin, compact binary used only by the "Street map test" screen.
Needs: pip install pyarrow s3fs shapely   (reads the public Overture bucket directly).
Usage: python3 tools/streets.py
Format (zlib-compressed): int32 originLon*1e5, int32 originLat*1e5, then layers in order
  water, park, road-major, road-mid, road-minor, rail; each = varint feature count, then per feature
  varint point count, zigzag-varint lon/lat deltas (first point relative to the origin), units 1e-5 degrees.
"""
import pyarrow.dataset as ds, pyarrow.fs as pf, pyarrow.compute as pc, struct, zlib, pathlib
from shapely import wkb
from shapely.geometry import box, LineString, Polygon, MultiPolygon, MultiLineString

BB = (-122.52, 37.70, -122.37, 37.83)   # west, south, east, north: San Francisco
REL = "overturemaps-us-west-2/release/2026-11-18.0/theme=%s/type=%s/"
fs = pf.S3FileSystem(anonymous=True, region="us-west-2")
flt = ((pc.field("bbox", "xmax") > BB[0]) & (pc.field("bbox", "xmin") < BB[2]) &
       (pc.field("bbox", "ymax") > BB[1]) & (pc.field("bbox", "ymin") < BB[3]))   # overlaps the box; clipped below
CLIP = box(*BB)
def rows(theme, typ, cols):
    return ds.dataset(REL % (theme, typ), filesystem=fs, format="parquet").to_table(columns=cols, filter=flt).to_pylist()

MAJOR = {"motorway", "trunk", "primary"}
MID = {"secondary", "tertiary"}
MINOR = {"residential", "unclassified", "living_street"}
L = {k: [] for k in ("water", "park", "major", "mid", "minor", "rail")}
def parts(g, poly):
    if g.is_empty: return []
    if g.geom_type == 'GeometryCollection': return [q for x in g.geoms for q in parts(x, poly)]
    if poly:
        gs = g.geoms if isinstance(g, MultiPolygon) else [g]
        return [list(p.exterior.coords) for p in gs if isinstance(p, Polygon)] + \
               [list(r.coords) for p in gs if isinstance(p, Polygon) for r in p.interiors]
    gs = g.geoms if isinstance(g, MultiLineString) else [g]
    return [list(l.coords) for l in gs if isinstance(l, LineString)]
for r in rows("transportation", "segment", ["geometry", "subtype", "class"]):
    g = wkb.loads(r["geometry"]).intersection(CLIP)
    if r["subtype"] == "rail" and r["class"] in ("standard_gauge", "light_rail", "subway", "tram", "narrow_gauge", "funicular"):
        k = "rail"
    elif r["subtype"] == "road":
        k = "major" if r["class"] in MAJOR else "mid" if r["class"] in MID else "minor" if r["class"] in MINOR else None
    else:
        k = None
    if k: L[k] += parts(g.simplify(1.5e-5), False)
for r in rows("base", "water", ["geometry", "class"]):
    if r["class"] in ("ocean", "lake", "river", "reservoir", "bay", "sea", "basin", "pond"):
        L["water"] += parts(wkb.loads(r["geometry"]).intersection(CLIP).simplify(2e-5), True)
for r in rows("base", "land_use", ["geometry", "class"]):
    if r["class"] in ("park", "recreation_ground", "garden", "golf_course", "playground", "pitch", "cemetery", "nature_reserve", "protected"):
        L["park"] += parts(wkb.loads(r["geometry"]).intersection(CLIP).simplify(2e-5), True)

def vi(n, out):
    while n >= 0x80: out.append((n & 0x7F) | 0x80); n >>= 7
    out.append(n)
zz = lambda n: (n << 1) ^ (n >> 63)
ox, oy = round(BB[0] * 1e5), round(BB[1] * 1e5)
out = bytearray(struct.pack(">ii", ox, oy))
for k in ("water", "park", "major", "mid", "minor", "rail"):
    fl = [f for f in L[k] if len(f) >= 2]
    vi(len(fl), out)
    for f in fl:
        vi(len(f), out)
        px, py = ox, oy
        for x, y in f:
            qx, qy = round(x * 1e5), round(y * 1e5)
            vi(zz(qx - px), out); vi(zz(qy - py), out); px, py = qx, qy
    print(k, len(fl))
dest = pathlib.Path(__file__).resolve().parent.parent / "app/src/main/assets/streets-sf.bin"
dest.write_bytes(zlib.compress(bytes(out), 9))
print(dest, dest.stat().st_size // 1024, "KB")
