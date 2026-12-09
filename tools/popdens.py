#!/usr/bin/env python3
"""Population density grid for one region pack, from Meta/CIESIN High Resolution Settlement Layer (HRSL, CC BY 4.0,
public S3 bucket dataforgood-fb-data). Writes app/src/main/assets/popdens-<id>.bin.
Used by tools/region.py (needs: pip install rasterio numpy); the grid is stored inside the region pack.
Grid: w*h uint8 levels row-major from the north; rows are evenly spaced in Web Mercator y so the app can stretch the picture directly.
Levels: 0 <25 people/km2 (not drawn), 1 25-100, 2 100-300, 3 300-1000, 4 1k-3k, 5 3k-10k, 6 >10k.
"""
import sys, re, math, zlib, struct, pathlib, urllib.request
import numpy as np, rasterio
from rasterio.enums import Resampling
from rasterio.windows import from_bounds
sys.path.insert(0, str(pathlib.Path(__file__).parent))
B = "https://dataforgood-fb-data.s3.amazonaws.com/hrsl-cogs/hrsl_general/"
_TILES = None
BOXES = {"great-indian-peninsula": (72.5, 16.0, 80.6, 23.6)}
STEP = 0.016   # output cell width in degrees (~1.7 km); 10-degree tiles use the same step
FINE = 0.000277778 * 16   # read at overview level 16

def mercy(lat): return math.log(math.tan(math.pi/4 + math.radians(lat)/2))
def unmercy(y): return math.degrees(2*math.atan(math.exp(y)) - math.pi/2)

def density_grid(BB):
    """Returns (w, h, level bytes) for bbox (west, south, east, north); (0, 0, b'') when HRSL has no data there."""
    W, S, E, N = BB
    global _TILES
    if _TILES is None:
        v = urllib.request.urlopen(B + "hrsl_general-latest.vrt").read().decode()
        _TILES = re.findall(r'(v[0-9.]+/cog_globallat_-?\d+_lon_-?\d+_general[^<]*)', v)
    tiles = _TILES
    nx = round((E - W) / FINE); ny = round((N - S) / FINE)
    fine = np.zeros((ny, nx), np.float32)       # people per read cell (HRSL overviews are sums)
    for t in tiles:
        m = re.search(r'lat_(-?\d+)_lon_(-?\d+)', t); la, lo = int(m[1]), int(m[2])
        if not (la - 10 < N and la + 20 > S and lo - 10 < E and lo + 20 > W): continue
        with rasterio.open(B + t) as r:
            bb = r.bounds
            w0, s0, e0, n0 = max(W, bb.left), max(S, bb.bottom), min(E, bb.right), min(N, bb.top)
            if w0 >= e0 or s0 >= n0: continue
            c0 = round((w0 - W) / FINE); c1 = round((e0 - W) / FINE); r0 = round((N - n0) / FINE); r1 = round((N - s0) / FINE)
            win = from_bounds(w0, s0, e0, n0, r.transform)
            a = r.read(1, window=win, out_shape=(r1 - r0, c1 - c0), resampling=Resampling.average, boundless=False)
            a = np.nan_to_num(a, nan=0.0).astype(np.float32)
            sub = fine[r0:r1, c0:c1]; np.maximum(sub, a, out=sub)
            print("tile", t, "read", a.shape, "max", float(a.max()))
    # people per km2 per fine row (cell area shrinks with cos(lat))
    lats = N - (np.arange(ny) + 0.5) * FINE
    cell_km2 = (FINE * 111.32 * np.cos(np.radians(lats))) * (FINE * 110.57)
    dens = fine / cell_km2[:, None]
    # resample to the output grid: columns uniform in lon, rows uniform in mercator y
    w = round((E - W) / STEP); y0, y1 = mercy(N), mercy(S)
    h = round((y0 - y1) / math.radians(STEP))
    colidx = np.linspace(0, nx, w + 1).round().astype(int)
    out = np.zeros((h, w), np.float32)
    edges = [unmercy(y0 + (y1 - y0) * i / h) for i in range(h + 1)]
    for i in range(h):
        ra = int(round((N - edges[i]) / FINE)); rb = max(ra + 1, int(round((N - edges[i + 1]) / FINE)))
        ra = min(max(ra, 0), ny - 1); rb = min(rb, ny)
        band = dens[ra:rb].mean(axis=0)
        out[i] = np.add.reduceat(band, colidx[:-1]) / np.diff(colidx)
    lev = np.digitize(out, [25, 100, 300, 1000, 3000, 10000]).astype(np.uint8)
    print("pop grid", w, h, "levels", np.bincount(lev.ravel(), minlength=7).tolist())
    if not lev.any(): return 0, 0, b""
    return w, h, lev.tobytes()
