#!/usr/bin/env python3
"""Delar upp Sveriges bilvägar (OpenStreetMap) i rutor om 0,1 x 0,1 grader för PICapp.
Utdata: <ut>/<lat10>_<lon10>.json = {"w":[[id, klass, ref, namn, [lat0, lon0, dlat, dlon, ...]], ...]}
Koordinater i 1e-5 grader, första punkten absolut och resten som skillnader. Källa: OpenStreetMap (ODbL)."""
import json, sys, os, math, collections
CLS = {'motorway':0,'trunk':1,'primary':2,'secondary':3,'tertiary':4,'unclassified':5,'residential':6,
       'motorway_link':7,'trunk_link':7,'primary_link':7,'secondary_link':7,'tertiary_link':7,'living_street':8,'road':9}
def main(src, out):
    os.makedirs(out, exist_ok=True)
    tiles = collections.defaultdict(list); n = 0
    with open(src, encoding='utf8') as f:
        for ln in f:
            ln = ln.strip().lstrip('\x1e')
            if not ln: continue
            try: ft = json.loads(ln)
            except Exception: continue
            g = ft.get('geometry') or {}
            if g.get('type') != 'LineString': continue
            t = ft.get('properties') or {}
            c = CLS.get(t.get('highway'))
            if c is None: continue
            wid = str(ft.get('id', '')).lstrip('w')
            try: wid = int(wid)
            except ValueError: continue
            pts = [(round(p[1]*1e5), round(p[0]*1e5)) for p in g['coordinates']]
            enc = [pts[0][0], pts[0][1]]
            for a, b in zip(pts, pts[1:]): enc += [b[0]-a[0], b[1]-a[1]]
            rec = [wid, c, t.get('ref', ''), t.get('name', ''), enc]
            keys = {(math.floor(la/1e4), math.floor(lo/1e4)) for la, lo in pts}
            for k in keys: tiles[k].append(rec)
            n += 1
    for (a, b), rows in tiles.items():
        with open(f'{out}/{a}_{b}.json', 'w', encoding='utf8') as f:
            json.dump({'w': rows}, f, ensure_ascii=False, separators=(',', ':'))
    print(f'{n} vägar i {len(tiles)} rutor')
if __name__ == '__main__':
    main(sys.argv[1], sys.argv[2])
