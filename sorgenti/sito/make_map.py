"""Map of Italy for the 'Sedi' sections: ISTAT 2024 generalized region boundaries (CC BY 3.0 IT, UTM 32N),
simplified as a coverage (no gaps between regions), drawn as a static SVG; the 15 Logi83 sites projected
with the same transform. Writes img/italia.svg and map.json (viewBox, site coordinates)."""
import json, sys
import shapefile, shapely
from shapely.geometry import shape, MultiPolygon, Polygon
from pyproj import Transformer
SHP, OUT = sys.argv[1], sys.argv[2]
ACTIVE = {'Toscana', 'Liguria', 'Emilia-Romagna', 'Lombardia', 'Veneto', 'Marche'}
r = shapefile.Reader(SHP, encoding='utf-8')
names = [rec['DEN_REG'] for rec in r.records()]
geoms = [shape(s.__geo_interface__) for s in r.shapes()]
# drop tiny islands (keeps Sicily, Sardinia, Elba and the bigger ones)
def big(g, a=45e6):
    ps = [p for p in (g.geoms if isinstance(g, MultiPolygon) else [g]) if p.area >= a]
    return MultiPolygon(ps) if len(ps) > 1 else ps[0]
geoms = [big(g) for g in geoms]
geoms = list(shapely.coverage_simplify(geoms, 2200))
minx = min(g.bounds[0] for g in geoms); miny = min(g.bounds[1] for g in geoms)
maxx = max(g.bounds[2] for g in geoms); maxy = max(g.bounds[3] for g in geoms)
W = 600.0; PAD = 14.0; s = (W - 2 * PAD) / (maxx - minx); H = round((maxy - miny) * s + 2 * PAD, 1)
def P(x, y): return (PAD + (x - minx) * s, H - PAD - (y - miny) * s)
def path(g):
    d = []
    for poly in (g.geoms if isinstance(g, MultiPolygon) else [g]):
        for ring in [poly.exterior] + list(poly.interiors):
            pts = [P(x, y) for x, y in ring.coords]
            d.append('M' + ' '.join('%.0f %.0f' % p for p in pts[:-1]) + 'Z')
    return ''.join(d)
rows = sorted(zip(names, geoms), key=lambda t: t[0] in ACTIVE)   # active regions drawn last, on top
svg = ['<svg xmlns="http://www.w3.org/2000/svg" viewBox="0 0 %d %s">' % (W, H),
       '<defs><linearGradient id="on" x1="0" y1="0" x2="0" y2="1"><stop offset="0" stop-color="#d6e9f6"/><stop offset="1" stop-color="#c3ddf0"/></linearGradient></defs>',
       '<g stroke="#ffffff" stroke-width="1.1" stroke-linejoin="round">']
for n, g in rows:
    on = n in ACTIVE
    svg.append('<path fill="%s" d="%s"><title>%s</title></path>' % ('url(#on)' if on else '#e6ebef', path(g), n.split('/')[0]))
svg.append('</g>')
# coastline / outer border once, slightly darker
union = shapely.union_all(geoms)
svg.append('<path fill="none" stroke="#b7c6d1" stroke-width="1" stroke-linejoin="round" d="%s"/>' % path(union))
svg.append('</svg>')
open(OUT + 'italia.svg', 'w').write(''.join(svg))
# sites: name, lat, lon, label (1 = named on the map), label side
SITES = [('Prato', 43.8777, 11.1022, 1, 'r'), ('Verona', 45.4384, 10.9916, 1, 'r'), ('Mantova', 45.1564, 10.7914, 1, 'l'),
         ('Modena', 44.6471, 10.9252, 1, 'r'), ('La Spezia', 44.1025, 9.8241, 1, 'l'), ('Pistoia', 43.9336, 10.9173, 0, ''),
         ('Firenze', 43.7696, 11.2558, 0, ''), ('Pisa', 43.7228, 10.4017, 0, ''), ('Livorno', 43.5485, 10.3106, 1, 'l'),
         ('Arezzo', 43.4633, 11.8796, 1, 'r'), ('Siena', 43.3188, 11.3308, 0, ''), ('Grosseto', 42.7603, 11.1136, 1, 'l'),
         ('Pesaro', 43.9100, 12.9133, 1, 'r'), ('Urbino', 43.7262, 12.6365, 0, ''), ('Tolentino', 43.2090, 13.2840, 1, 'r')]
T = Transformer.from_crs('EPSG:4326', 'EPSG:32632', always_xy=True)
pts = []
for n, la, lo, lab, side in SITES:
    x, y = T.transform(lo, la); px, py = P(x, y); pts.append([n, round(px, 1), round(py, 1), lab, side])
json.dump({'w': W, 'h': H, 'sites': pts}, open(OUT + 'map.json', 'w'))
import os
print('italia.svg', os.path.getsize(OUT + 'italia.svg'), 'bytes; viewBox', W, H); print(pts[:3])
