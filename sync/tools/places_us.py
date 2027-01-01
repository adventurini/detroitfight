#!/usr/bin/env python3
"""Writes the place files of the national tournament search into sync/library/assets/calendar/us. Run by hand, only when the lists need to be newer.

    npm pack all-the-cities zipcodes us-zips      (unpack each into its own folder)
    python3 -I sync/tools/places_us.py cities.pbf codes.js key-value.js sync/library/assets/calendar/us

  z0.json to z9.json   every ZIP code by its first digit: {"32708": [28.68, -81.27]}. Census Bureau centers first, then the postal list for post office box ZIP codes.
  c-a.json to c-z.json every town by the first letter of its plain name: {"springfield": [["MO", 37.22, -93.3], ["MA", 42.1, -72.59]]}, the biggest town first.
                       Towns over 1,000 people (GeoNames, CC BY 4.0, credited on the page), then postal town names the first list does not have.
The build reads the same files to know where an event is (sync/library_us.py).

The plain name of a town: small letters, no marks, "saint" is "st", "fort" is "ft", "mount" is "mt". The page does the same to what a visitor types.
"""
import json, os, re, sys, unicodedata
sys.path.insert(0, os.path.dirname(os.path.abspath(__file__)))
import places as P

ALIAS = {('washington', 'DC'): 'washington dc', ('dc', 'DC'): 'washington dc', ('new york', 'NY'): 'new york city', ('nyc', 'NY'): 'new york city', ('vegas', 'NV'): 'las vegas', ('philly', 'PA'): 'philadelphia', ('la', 'CA'): 'los angeles'}      # what people type for a big city
STATES = 'AL AK AZ AR CA CO CT DE DC FL GA HI ID IL IN IA KS KY LA ME MD MA MI MN MS MO MT NE NV NH NJ NM NY NC ND OH OK OR PA RI SC SD TN TX UT VT VA WA WV WI WY'.split()


def plain(n):
    n = unicodedata.normalize('NFKD', n).encode('ascii', 'ignore').decode().lower().replace('-', ' ')
    n = re.sub(r'[^a-z ]', '', n); n = re.sub(r'\bsaint\b', 'st', n); n = re.sub(r'\bfort\b', 'ft', n); n = re.sub(r'\bmount\b', 'mt', n)
    return re.sub(r' +', ' ', n).strip()


def main(pbf, codes, census, out):
    town = {}                                            # (plain name, state) -> (people, place)
    for c, at in P.cities(open(pbf, 'rb').read()):
        if c.get(3) != 'US' or c.get(8) not in STATES or c.get(7) == 'PPLX': continue
        k = (plain(c[2]), c[8])
        if k[0] and c.get(9, 0) >= town.get(k, (-1,))[0]: town[k] = (c.get(9, 0), at)
    s = open(codes, encoding='utf-8').read(); allz = json.JSONDecoder().raw_decode(s, s.index('{'))[0]
    mid = {m[1]: (float(m[2]), float(m[3])) for m in re.finditer(r'\["(\d{5})", \{latitude: (-?[\d.]+), longitude: (-?[\d.]+)\}\]', open(census, encoding='utf-8').read())}
    zips = {z: (r['latitude'], r['longitude']) for z, r in allz.items() if r['state'] in STATES and r['latitude']}
    zips.update({z: p for z, p in mid.items() if z not in allz or allz[z]['state'] in STATES})
    group = {}
    for z, r in allz.items():
        if r['state'] in STATES and z in zips: group.setdefault((plain(r['city']), r['state']), []).append((z in mid, zips[z]))
    added = 0
    for k, v in sorted(group.items()):
        if not k[0] or k in town: continue
        v = [p for real, p in v if real] or [p for _, p in v]; town[k] = (0, (sum(p[0] for p in v) / len(v), sum(p[1] for p in v) / len(v))); added += 1
    for (n, st), real in ALIAS.items(): town[(n, st)] = town[(real, st)]
    r2 = lambda p: [round(p[0], 2), round(p[1], 2)]
    os.makedirs(out, exist_ok=True); dump = lambda x: json.dumps(x, ensure_ascii=False, separators=(',', ':')) + '\n'
    for d in '0123456789':
        open(os.path.join(out, 'z%s.json' % d), 'w', encoding='utf-8').write(dump({z: r2(p) for z, p in sorted(zips.items()) if z[0] == d}))
    by = {}
    for (n, st), (people, p) in town.items(): by.setdefault(n, []).append((people, st, p))
    for a in 'abcdefghijklmnopqrstuvwxyz':
        open(os.path.join(out, 'c-%s.json' % a), 'w', encoding='utf-8').write(dump({n: [[st] + r2(p) for people, st, p in sorted(v, key=lambda x: (-x[0], x[1]))] for n, v in sorted(by.items()) if n[0] == a}))
    sizes = sorted(os.path.getsize(os.path.join(out, f)) for f in os.listdir(out))
    print(len(town), 'towns,', added, 'of them postal names,', len(zips), 'ZIP codes,', len(sizes), 'files, biggest', sizes[-1] // 1024, 'KB, all', sum(sizes) // 1024, 'KB')


if __name__ == '__main__': main(*sys.argv[1:5])
