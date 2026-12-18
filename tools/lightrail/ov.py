"""Fetch a basemap (coast, rivers, roads, rail) for a bbox from Overture Maps over public S3; cached as JSON in /tmp/lrcache."""
import json, hashlib, pathlib
import pyarrow.dataset as ds, pyarrow.fs as pf, pyarrow.compute as pc
from shapely import wkb
from shapely.geometry import box, LineString, MultiLineString, Polygon, MultiPolygon
REL = "overturemaps-us-west-2/release/2026-11-18.0/theme=%s/type=%s/"
_fs = pf.S3FileSystem(anonymous=True, region="us-west-2")
CACHE = pathlib.Path('/tmp/lrcache'); CACHE.mkdir(exist_ok=True)

def _rows(theme, typ, cols, BB, extra=None):
    f = ((pc.field("bbox","xmax")>BB[0])&(pc.field("bbox","xmin")<BB[2])&(pc.field("bbox","ymax")>BB[1])&(pc.field("bbox","ymin")<BB[3]))
    if extra is not None: f = f & extra
    return ds.dataset(REL % (theme, typ), filesystem=_fs, format="parquet").to_table(columns=cols, filter=f).to_pylist()

def _lines(g, clip):
    g = g.intersection(clip)
    if g.is_empty: return []
    gs = list(g.geoms) if hasattr(g, 'geoms') else [g]
    out = []
    for x in gs:
        if isinstance(x, LineString): out.append(list(x.coords))
        elif hasattr(x, 'geoms'): out += [list(y.coords) for y in x.geoms if isinstance(y, LineString)]
    return out

def basemap(BB, road_classes=("motorway","trunk","primary","secondary"), simp=2.5e-4, water_min=1.5e-5, minlen=0.0, rivlen=0.02):
    key = hashlib.md5(repr((BB, road_classes, simp, water_min, minlen, rivlen)).encode()).hexdigest()
    p = CACHE / (key + '.json')
    if p.exists(): return json.loads(p.read_text())
    clip = box(*BB); out = {"sea": [], "water": [], "river": [], "road": [], "road2": [], "rail": []}
    for r in _rows("base","water",["geometry","class","subtype"], BB):
        g = wkb.loads(r["geometry"]); c = r["class"]
        if g.geom_type in ("Polygon","MultiPolygon"):
            gg = g.intersection(clip).simplify(simp)
            if gg.is_empty: continue
            polys = list(gg.geoms) if hasattr(gg,'geoms') else [gg]
            for q in polys:
                if isinstance(q, Polygon) and q.area > water_min:
                    if not road_classes and not (c in ("ocean","sea") or r["subtype"]=="ocean"): continue
                    out["sea" if c in ("ocean","sea") or r["subtype"]=="ocean" else "water"].append([list(q.exterior.coords)] + [list(i.coords) for i in q.interiors if Polygon(i).area > water_min])
        elif c in ("river","stream","canal") and road_classes:
            for l in _lines(g, clip):
                ls = LineString(l)
                if ls.length > rivlen: out["river"].append(ls.simplify(simp).coords[:])
    if not road_classes: p.write_text(json.dumps(out)); return out
    for r in _rows("transportation","segment",["geometry","subtype","class"], BB, pc.field("subtype").isin(["road","rail"])):
        g = wkb.loads(r["geometry"])
        if r["subtype"]=="rail":
            if r["class"] in ("standard_gauge","narrow_gauge","unknown","light_rail"):
                for l in _lines(g, clip): out["rail"].append(LineString(l).simplify(simp).coords[:])
        elif r["class"] in road_classes[:3]:
            for l in _lines(g, clip): out["road"].append(LineString(l).simplify(simp).coords[:])
        elif r["class"] in road_classes:
            for l in _lines(g, clip): out["road2"].append(LineString(l).simplify(simp).coords[:])
    from shapely.ops import linemerge
    for k in ("road","road2","rail"):
        if not out[k]: continue
        m = linemerge(MultiLineString([LineString(c) for c in out[k]]))
        ls = list(m.geoms) if hasattr(m,'geoms') else [m]
        out[k] = [l.simplify(simp).coords[:] for l in ls if l.length > (0 if k=="rail" else minlen)]
    p.write_text(json.dumps(out)); return out
