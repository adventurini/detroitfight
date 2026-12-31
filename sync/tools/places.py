#!/usr/bin/env python3
"""Writes sync/library/places.json, the towns and ZIP codes the calendar's 30 mile search knows. Run by hand, only when the list needs to be newer.

    npm pack all-the-cities zipcodes us-zips      (unpack each into its own folder)
    python3 -I sync/tools/places.py cities.pbf codes.js key-value.js places.json

  cities.pbf    all-the-cities: GeoNames, towns over 1,000 people (CC BY 4.0, credited on the page)
  codes.js      zipcodes: postal town names, and the ZIP codes that are only post office boxes
  key-value.js  us-zips: Census Bureau, the middle of every ZIP code area. It wins over codes.js

Out: {"c": {"Orlando": [28.538, -81.379]}, "z": {"32801": [28.542, -81.374]}}. Florida, plus ZIP codes of Georgia and Alabama within 40 miles of it.
"""
import json, math, re, sys


def miles(a, b):
    p, q = math.radians(a[0]), math.radians(b[0]); d = math.radians(b[1] - a[1])
    return 3958.8 * 2 * math.asin(math.sqrt(math.sin((q - p) / 2) ** 2 + math.cos(p) * math.cos(q) * math.sin(d / 2) ** 2))


def cities(raw):
    """The protobuf of all-the-cities: one record per town, coordinates as steps from the one before."""
    i, lat, lon = 0, 0, 0
    def var():
        nonlocal i; n = s = 0
        while True:
            b = raw[i]; i += 1; n |= (b & 127) << s; s += 7
            if b < 128: return n
    zig = lambda n: (n >> 1) ^ -(n & 1)
    while i < len(raw):
        end = var() + i; c = {}
        while i < end:
            k = var(); tag, kind = k >> 3, k & 7
            if kind == 0: c[tag] = var()
            elif kind == 2: n = var(); c[tag] = raw[i:i + n].decode('utf-8'); i += n
            else: raise ValueError('field type %d' % kind)
        lon += zig(c.get(10, 0)); lat += zig(c.get(11, 0)); yield c, (lat / 1e5, lon / 1e5)


def main(pbf, codes, census, out):
    town, pop = {}, {}
    for c, at in cities(open(pbf, 'rb').read()):
        if c.get(3) == 'US' and c.get(8) == 'FL' and c.get(7) != 'PPLX' and c.get(9, 0) >= pop.get(c[2], 0): town[c[2]] = at; pop[c[2]] = c.get(9, 0)
    s = open(codes, encoding='utf-8').read(); allz = json.JSONDecoder().raw_decode(s, s.index('{'))[0]
    mid = {m[1]: (float(m[2]), float(m[3])) for m in re.finditer(r'\["(\d{5})", \{latitude: (-?[\d.]+), longitude: (-?[\d.]+)\}\]', open(census, encoding='utf-8').read())}
    at = lambda z, r: mid.get(z) or (r['latitude'], r['longitude'])
    fl = {z: at(z, r) for z, r in allz.items() if r['state'] == 'FL' and r['latitude']}
    for z, p in mid.items():
        if re.match(r'3[234]', z) and z not in allz: fl[z] = p
    near = {z: at(z, r) for z, r in allz.items() if r['state'] in ('GA', 'AL') and r['latitude'] and min(miles(at(z, r), p) for p in fl.values()) <= 40}
    group = {}
    for z, r in allz.items():
        if r['state'] == 'FL' and z in fl: group.setdefault(r['city'], []).append((z in mid, fl[z]))
    key = lambda n: re.sub(r'\bsaint\b', 'st', re.sub(r'\bfort\b', 'ft', re.sub(r'[^a-z ]', '', n.lower().replace('-', ' '))))
    have = {key(n) for n in town}
    for n, v in sorted(group.items()):
        if key(n) in have: continue
        v = [p for real, p in v if real] or [p for _, p in v]; town[n] = (sum(p[0] for p in v) / len(v), sum(p[1] for p in v) / len(v)); have.add(key(n))
    for n, z in {'Lake Buena Vista': '32830'}.items(): town.setdefault(n, fl[z])      # the Disney hotels: too small for either list
    r3 = lambda p: [round(p[0], 3), round(p[1], 3)]
    doc = {'c': {n: r3(p) for n, p in sorted(town.items())}, 'z': {z: r3(p) for z, p in sorted({**near, **fl}.items())}}
    open(out, 'w', encoding='utf-8').write(json.dumps(doc, ensure_ascii=False, separators=(',', ':')).replace('"z":', '\n"z":') + '\n')
    print(len(town), 'towns,', len(fl), 'Florida ZIP codes,', len(near), 'near Florida')


if __name__ == '__main__': main(*sys.argv[1:5])
