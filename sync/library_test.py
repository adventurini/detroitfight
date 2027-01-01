#!/usr/bin/env python3
"""Rehearsal of the Monday refresh on a copy of the data. Nothing on the site is touched."""
import json, os, shutil, sys, tempfile
sys.dont_write_bytecode = True; HERE = os.path.dirname(os.path.abspath(__file__)); sys.path.insert(0, HERE)
import library as L, library_refresh as R
tmp = tempfile.mkdtemp(); lib = os.path.join(tmp, 'library'); shutil.copytree(L.LIB, lib); L.LIB = lib
DAY = L.TODAY; n = 0
def ok(c, what):
    global n; n += 1; print(('ok    ' if c else 'WRONG ') + what)
    if not c: sys.exit(1)
def run(h):
    p = os.path.join(tmp, 'h.json'); json.dump(h, open(p, 'w')); return R.refresh(p, DAY)
data = lambda: L.load('events.json'); first = data(); E = {x['id']: x for x in first['events']}
sc = [x for x in first['events'] if R.owner(x) == 'smoothcomp' and x['end'] >= DAY]
every = lambda: [dict(source=R.owner(x), id=x['id']) for x in first['events'] if x['end'] >= DAY]
allok = {k: dict(ok=True, nothing_listed=True) for k in L.load('sources.json')}
for x in first['events']: x['verified'] = '2026-12-01'
first['checked'] = '2026-12-01'; json.dump(first, open(os.path.join(lib, 'events.json'), 'w'))
run(dict(sources=dict(allok, smoothcomp=dict(ok=False, note='outage')), events=[e for e in every() if e['source'] != 'smoothcomp'])); d = data()
ok(len(d['events']) == len(first['events']) and all(x['verified'] == '2026-12-01' for x in d['events'] if R.owner(x) == 'smoothcomp'), 'outage: every event stays, none is stamped as checked')
ok(d['checked'] == '2026-12-01', 'outage: the date at the top of the page does not move'); ok(all(x['status'] == 'confirmed' for x in d['events']), 'outage: nothing is cancelled')
run(dict(sources=allok | {'smoothcomp': dict(ok=True)}, events=[e for e in every() if e['source'] != 'smoothcomp'])); ok(all(x['verified'] == '2026-12-01' for x in data()['events'] if R.owner(x) == 'smoothcomp'), 'an empty answer counts as a failure')
moved = sc[0]['id']; h = dict(sources=allok, events=[dict(e, start='2027-05-08', end='2027-05-08') if e['id'] == moved else e for e in every()] + [dict(source='smoothcomp', id=sc[1]['id'])])
log = run(h); d = data(); m = next(x for x in d['events'] if x['id'] == moved)
ok(m['start'] == '2027-05-08' and m['original_start'] == E[moved]['original_start'] and m['seq'] == E[moved]['seq'] + 1, 'a new date: same id, old date kept, calendar entry gets a new version'); ok(len(d['events']) == len(first['events']), 'duplicates: no second entry')
ok(d['checked'] == DAY, 'a full run moves the date at the top'); a = json.dumps(d, sort_keys=True); run(h); ok(json.dumps(data(), sort_keys=True) == a, 'the same run again changes nothing')
new = dict(source='smoothcomp', id='smoothcomp-99999', org='Test Open', title='Test Open Ocala', start='2027-06-05', city='Ocala', state='FL', url='https://smoothcomp.com/en/event/99999')
run(dict(sources=allok, events=every() + [new])); ok(len(data()['events']) == len(first['events']) and any(r['id'] == new['id'] for r in L.load('review.json')), 'an uncertain find waits in review'); 
run(dict(sources=allok, events=every() + [dict(new, confirmed=True)])); ok(len(data()['events']) == len(first['events']) + 1 and not any(r['id'] == new['id'] for r in L.load('review.json')), 'a confirmed find is added')
run(dict(sources=allok, events=every() + [dict(new, confirmed=True)] + [dict(new, id='smoothcomp-99998', confirmed=True)])); ok(len(data()['events']) == len(first['events']) + 1, 'the same event under a second number is not added')
bad = dict(new, id='smoothcomp-5', city='Miami', url='javascript:alert(1)', confirmed=True); run(dict(sources=allok, events=every() + [bad])); ok(not any(x['id'] == 'smoothcomp-5' for x in data()['events']), 'an unsafe link never gets in')
a = open(os.path.join(lib, 'events.json')).read()
try: run(dict(sources=allok, events=[dict(e, start='2027-13-45', end='2027-13-45') if e['id'] == moved else e for e in every()])); ok(False, 'a bad date is refused')
except SystemExit as e: ok(e.code == 2 and open(os.path.join(lib, 'events.json')).read() == a, 'a date that does not exist stops the update and nothing is written')
# the search by city or ZIP code (owner, December 31, 2026: Orlando has to return Kissimmee)
P = L.PLACES; fl = [x for x in first['events'] if x['state'] == 'FL']; near = lambda at: {x['id'] for x in fl if L.miles(at, L.spot(x)) <= L.MILES}
ok(all(L.spot(x) for x in fl), 'search: every Florida event has a place on the map')
kissimmee = {x['id'] for x in fl if x['city'] == 'Kissimmee'}; ok(kissimmee <= near(P['c']['Orlando']) and kissimmee <= near(P['z']['32801']), 'search: Orlando and 32801 return every event in Kissimmee'); ok(L.miles(P['c']['Orlando'], P['c']['Kissimmee']) < 20, 'search: Orlando to Kissimmee is under 20 miles')
ok(all(x['id'] in near(P['c'][x['city']]) for x in fl if x['city'] in P['c']), 'search: every event is found by the name of its own city'); ok(not near(P['c']['Orlando']) & {x['id'] for x in fl if x['city'] in ('Tampa', 'Jacksonville', 'Miami')}, 'search: Orlando does not return Tampa, Jacksonville or Miami')
# the tournament rules pages (owner, December 31, 2026)
import copy, library_rules as RU
T = RU.tech(); every = RU.data()
ok(len(every) == len(RU.ORDER) == 8, 'rules: all eight organizers are there'); ok(not [b for r in every for b in RU.problems(r, T)], 'rules: every file is good')
ok(all(RU.lists(r, g) for r in every for g in RU.GROUPS), 'rules: every organizer has a chart for adults, masters and kids')
b = copy.deepcopy(every[0]); b['charts']['adults']['lists'][0]['rows'][0][1] = 'YY'; ok(RU.problems(b, T), 'rules: a row that is too short is found')
b = copy.deepcopy(every[0]); b['weights'][2]['rows'][0][3] = '999'; ok(RU.problems(b, T), 'rules: a weight that breaks the order is found')
b = copy.deepcopy(every[0]); b['sources'][0]['url'] = 'https://example.com/rules'; ok(RU.problems(b, T), 'rules: a source that is not the organizer is found')
cell = lambda slug, g, i, k: next(x[1] for x in RU.lists(next(r for r in every if r['slug'] == slug), g)[i]['rows'] if x[0] == k)
ok(all(set(cell(r['slug'], 'kids', i, 'heelhook')) == {'N'} for r in every for i in range(len(RU.lists(r, 'kids')))), 'rules: no organizer lets a child heel hook'); ok(all(set(cell(r['slug'], g, i, 'slam')) == {'N'} for r in every for g in RU.GROUPS for i in range(len(RU.lists(r, g)))), 'rules: a slam is illegal everywhere')
ok(all(RU.link(x['org']) for x in first['events'] if x['org'] in ('IBJJF', 'NAGA', 'JJWL', 'FUJI BJJ', 'Grappling Industries', 'AGF')), 'rules: the events of these organizers find their rules page')
# the legal moves finder (owner, January 1, 2027): one person, every tournament
import library_finder as FI
F = FI.load(); org = {r['slug'].removesuffix('-rules'): r for r in every}; spots = [ks[0] for _, k in F['rows'] for ks in k]
def legal(o, a, g, b, k): x = FI.answer(org[o], F['who'][o + '-rules'], F, a, g, b); return None if isinstance(x, str) else x[0][spots.index(k)]
ok(not FI.problems(every, T), 'finder: every mix of age, belt and style has exactly one place at every organizer')
hooks = {(o, a, g, b) for o in org for a in FI.AGES[:-2] for g in FI.STYLES for b in FI.belts(a) if legal(o, a, g, b, 'heelhook') not in ('N', None)}
ok(hooks == {('agf', '16', 'nogi', 'purple'), ('agf', '17', 'nogi', 'purple')}, 'finder: no heel hooks under 18, except at AGF, which puts purple belts of 16 and 17 on its adult No Gi list')
ok([legal('ibjjf', 'A', 'gi', 'white', 'footlock'), legal('ibjjf', '16', 'nogi', 'white', 'jumpguard'), legal('ibjjf', '16', 'nogi', 'blue', 'jumpguard'), legal('jjwl', '16', 'gi', 'white', 'guillotine'), legal('naga', '6', 'nogi', 'white', 'armbar'), legal('grappling-industries', 'A', 'nogi', 'purple', 'heelhook'), legal('grappling-industries', 'A', 'gi', 'purple', 'heelhook'), legal('adcc', 'A', 'gi', 'black', 'armbar'), legal('ibjjf', 'M', 'nogi', 'black', 'heelhook')] == list('NNYSSYN') + [None, 'N'], 'finder: nine known cases come out right')
ok([legal('fuji-bjj', '6', 'gi', 'white', 'rnc'), legal('agf', '6', 'gi', 'white', 'rnc'), legal('agf', 'A', 'gi', 'white', 'collar'), legal('fuji-bjj', '9', 'nogi', 'grey', 'rnc'), legal('naga', 'A', 'nogi', 'white', 'reap'), legal('naga', '15', 'nogi', 'white', 'reap')] == list('NSYYYN'), 'finder: a move that is not named is legal, but never in a division without submissions')
b = copy.deepcopy(every); b[0]['charts']['adults']['lists'][0]['cols'][0] = 'White belt'; ok(FI.problems(b, T), 'finder: a chart whose columns changed is found')
# the ways to the rules pages (owner, December 31, 2026, 10:23 PM): top bar, phone menu, top of the calendar, every footer
import glob, re
site = {p: open(p, encoding='utf-8').read() for p in glob.glob(os.path.join(L.ROOT, '*.html')) + glob.glob(os.path.join(L.ROOT, 'pt', '*.html'))}; full = {p: s for p, s in site.items() if '<footer' in s}; hub = 'href="/%s"' % L.HUB
ok(len(full) > 70 and all(hub in s[s.rfind('<footer'):] for s in full.values()), 'links: the rules are in the footer of every page, also of both home pages')
ok(all(s[s.find('<nav'):s.find('</nav>')].count(hub) == 2 for s in full.values()), 'links: the rules are in the top bar and in the phone menu of every page')
cal = [s for p, s in full.items() if os.path.basename(p) == L.CAL + '.html']; top = [s[s.find('class="tc-u"'):s.find('id="up-heading"')] for s in cal]
ok(len(cal) == 2 and all('href="/%s"' % a in t for t in top for a in RU.ORDER + [L.HUB]), 'links: both calendars name every organizer above the events')
ok(all('100dvh' in s and 'html:has(.nav-links.open){overflow:hidden}' in s for s in full.values()), 'menu: every page has the phone menu that fits the screen')
shutil.rmtree(tmp); print(n, 'checks passed')
