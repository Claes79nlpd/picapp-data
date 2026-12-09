#!/usr/bin/env python3
"""Bygger PICapps platsfiler (data/<kategori>.json) ur en GeoJSON-sekvens från osmium export.
Källa: OpenStreetMap-bidragsgivare, ODbL. Kör: python3 scripts/build.py poi.geojsonseq"""
import json, re, sys, datetime, collections
CAT = {
 'mat':    lambda t: re.fullmatch(r'supermarket|convenience', t.get('shop','')),
 'centrum':lambda t: t.get('shop')=='mall' or t.get('amenity')=='marketplace',
 'syst':   lambda t: t.get('shop')=='alcohol',
 'apo':    lambda t: t.get('amenity')=='pharmacy',
 'bens':   lambda t: t.get('amenity')=='fuel',
 'bank':   lambda t: re.fullmatch(r'bank|atm', t.get('amenity','')),
 'sk':     lambda t: t.get('amenity')=='school',
 'fs':     lambda t: t.get('amenity')=='kindergarten',
 'sh':     lambda t: t.get('amenity')=='hospital',
 'vc':     lambda t: re.fullmatch(r'clinic|doctors', t.get('amenity','')),
 'ab':     lambda t: t.get('amenity')=='nursing_home' or re.fullmatch(r'nursing_home|assisted_living', t.get('social_facility','')),
 'po':     lambda t: t.get('amenity')=='police',
 'br':     lambda t: t.get('amenity')=='fire_station',
 'amb':    lambda t: t.get('emergency')=='ambulance_station',
 'krog':   lambda t: re.fullmatch(r'bar|pub|nightclub', t.get('amenity','')),
 'arena':  lambda t: re.fullmatch(r'stadium|sports_centre', t.get('leisure','')),
 'hotell': lambda t: re.fullmatch(r'hotel|hostel', t.get('tourism','')),
 'park':   lambda t: t.get('amenity')=='parking' and re.fullmatch(r'multi-storey|underground', t.get('parking','')),
 'ladd':   lambda t: t.get('amenity')=='charging_station',
 'heli':   lambda t: t.get('aeroway')=='helipad',
}
def centre(g):
    if not g: return None
    ty, c = g['type'], g['coordinates']
    if ty == 'Point': return c[1], c[0]
    ring = c[0] if ty == 'Polygon' else c[0][0] if ty == 'MultiPolygon' else None
    if not ring: return None
    pts = ring[:-1] if len(ring) > 1 and ring[0] == ring[-1] else ring
    return sum(p[1] for p in pts)/len(pts), sum(p[0] for p in pts)/len(pts)
def main(src, outdir='data'):
    out = collections.defaultdict(list); seen = set()
    with open(src, encoding='utf8') as f:
        for ln in f:
            ln = ln.strip().lstrip('\x1e')
            if not ln: continue
            try: ft = json.loads(ln)
            except Exception: continue
            t = ft.get('properties') or {}
            for k, fn in CAT.items():
                if not fn(t): continue
                ce = centre(ft.get('geometry'))
                if not ce: break
                la, lo = round(ce[0], 5), round(ce[1], 5)
                key = (k, la, lo)
                if key in seen: break
                seen.add(key)
                name = t.get('name') or t.get('brand') or t.get('operator') or ''
                adr = ' '.join(x for x in [t.get('addr:street',''), t.get('addr:housenumber','')] if x)
                out[k].append([la, lo, name, t.get('opening_hours',''), adr, t.get('ref',''), t.get('operator') or t.get('network') or ''])
                break
    now = datetime.datetime.now(datetime.timezone.utc).strftime('%Y-%m-%d')
    for k in CAT:
        rows = out.get(k, [])
        rows.sort(key=lambda r: (r[0], r[1]))
        # trimma tomma fält i slutet av raden
        rows = [r[:max(i for i, v in enumerate(r) if v != '' or i < 2) + 1] for r in rows]
        with open(f'{outdir}/{k}.json', 'w', encoding='utf8') as f:
            json.dump({'u': now, 'r': rows}, f, ensure_ascii=False, separators=(',', ':'))
    with open(f'{outdir}/meta.json', 'w', encoding='utf8') as f:
        json.dump({'u': now, 'n': {k: len(out.get(k, [])) for k in CAT}, 'src': 'OpenStreetMap-bidragsgivare (ODbL), Geofabrik'}, f, ensure_ascii=False, indent=1)
    print({k: len(out.get(k, [])) for k in CAT})
if __name__ == '__main__':
    main(sys.argv[1], sys.argv[2] if len(sys.argv) > 2 else 'data')
