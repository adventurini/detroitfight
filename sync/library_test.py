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
# where an event is (owner, January 1, 2027: "I don't think the calendar is getting the addresses of the tournaments right for most of the tournaments.")
import copy, html, urllib.parse
ok(all(x.get('zip') and x.get('at') or x['id'] == 'fitfest-grapplerz-2027' for x in fl if L.street(x)) and not [x['id'] for x in fl if x['venue'] and not L.street(x)], 'address: every Florida hall has its street, its ZIP code and its pin')
ok(sum(L.street(x) for x in fl) >= len(fl) * .8, 'address: four of five Florida events have a street address')
a = E['smoothcomp-36361'] if 'smoothcomp-36361' in E else fl[-1]; pin = next((x for x in fl if not x['venue'] and x.get('at')), None)
ok(L.address(dict(venue='Arnold High School, 550 Alf Coleman Rd', city='Panama City Beach', state='FL', zip='32407')) == 'Arnold High School, 550 Alf Coleman Rd, Panama City Beach, FL 32407' and L.address(dict(venue='', city='Odessa', state='FL', zip='33556')) == 'Odessa, FL', 'address: it reads like an envelope')
ok(all(urllib.parse.unquote_plus(L.maplink(x).split('query=')[1]) == (L.address(x) if L.street(x) else '%s,%s' % tuple(x['at'])) for x in fl if L.maplink(x)), 'address: the map opens the street, or the pin when there is no street')
cals = [open(os.path.join(L.ROOT, p + '.html'), encoding='utf-8').read() for p in (L.CAL, 'pt/' + L.CAL)]; now = [x for x in L.upcoming()]
ok(all(html.escape(L.address(x), quote=True) in s and html.escape(L.maplink(x), quote=True) in s for s in cals for x in json.load(open(os.path.join(HERE, 'library', 'events.json')))['events'] if x['end'] >= DAY), 'address: both calendars print it and link it to the map')
bad = lambda **k: L.problems({'events': [dict(copy.deepcopy(a), **k)]})
ok(not bad() and bad(at=[40.0, -80.0]) and bad(at=[25.77, -80.31]) and L.problems({'events': [dict(copy.deepcopy(a), id='smoothcomp-26221')]}, [dict(id='w', status='postponed', url='https://smoothcomp.com/en/event/26221')]), 'address: a pin in another state or another city is found, and a postponed event with a day too')
def one(**k):
    shutil.copy(os.path.join(HERE, 'library', 'events.json'), os.path.join(lib, 'events.json')); run(dict(sources=allok, events=[dict(e, **k) if e['id'] == a['id'] else e for e in every()] + k.pop('more', []))); return next(x for x in data()['events'] if x['id'] == a['id'])
was = one(); hall = a['venue'].split(', ')[0]
ok(all(one(**k)[y] == was[y] for k in (dict(city='Pensacola'), dict(venue=hall), dict(venue=hall, city='Pensacola')) for y in ('venue', 'city', 'zip', 'at', 'seq')), 'address: a list that prints only the big city or only the hall changes nothing')
m = one(venue='Frank Brown Park, 16200 Panama City Beach Pkwy'); ok(m['venue'].startswith('Frank') and not m.get('zip') and not m.get('at') and m['seq'] == was['seq'] + 1, 'address: another hall is taken, the old ZIP code and pin go, and calendars get the new place')
one(more=[dict(source='smoothcomp', id='smoothcomp-26221', org='Brevard BJJ', title='Brevard BJJ Fall Open', start='2027-11-06', city='Palm Bay', state='FL', url='https://smoothcomp.com/en/event/26221', confirmed=True)]); ok(not any(x['id'] == 'smoothcomp-26221' for x in data()['events']), 'address: a postponed event does not come back with the list')
# any distance, a state or the whole country (owner, January 1, 2027: "setting it static at 30 miles is silly")
pg = {p: open(os.path.join(L.ROOT, p + '.html'), encoding='utf-8').read() for p in (L.CAL, 'pt/' + L.CAL, 'jiu-jitsu-tournaments-near-me')}
ok('name="d" type="text" inputmode="numeric"' in pg[L.CAL] and 'value="%d"' % L.MILES in pg[L.CAL] and 'value="50"' in pg['pt/' + L.CAL], 'search: both calendars have a box for the distance, 30 miles and 50 km to start with')
ok(all('within 30 miles' not in s and 'até 48 km' not in s and 'mi<=30' not in s and '__STATES__' not in s for s in pg.values()), 'search: no page has a fixed distance any more')
ok('name="d" type="text" inputmode="numeric"' in pg['jiu-jitsu-tournaments-near-me'] and all(k in pg['jiu-jitsu-tournaments-near-me'] for k in ('#state=', '#usa', '#near=', '#q=')) and all(k in pg[L.CAL] for k in ('#state=', '#usa', '#near=', '#q=')), 'search: the national page takes any distance, a state or USA, and understands the links of the calendar')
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
# the tabs over the tournament tools (owner, January 1, 2027: "Should their be tabs for "my weight classes" and "rules for me"")
row = {p: re.findall(r'<nav class="tl" id="tools"[^>]*>(.*?)</nav>', s) for p, s in full.items()}; at = {os.path.relpath(p, L.ROOT)[:-5]: r[0] for p, r in row.items() if r}
ok(set(at) == {L.CAL, 'pt/' + L.CAL, L.NEAR, L.WEIGHT, L.HUB} | set(RU.ORDER) and all(len(r) < 2 for r in row.values()), 'tabs: on both calendars, the national list, the weight classes, the rules and all eight organizers, once each, and nowhere else')
ok(all(r.count('<a ') == 3 and '/%s#tools' % L.WEIGHT in r and '/%s#tools' % L.HUB in r for r in at.values()) and [re.search(r'aria-current="page"[^>]*data-id="(\w+)"', at[k])[1] for k in (L.CAL, 'pt/' + L.CAL, L.NEAR, L.WEIGHT, L.HUB)] == ['tournaments', 'tournaments', 'tournaments', 'weight', 'rules'], 'tabs: three tabs, and the page a visitor is on is the one that is marked')
# the weight class search, the gi size charts and the national tournament search (owner, January 1, 2027)
import library_weights as LW, library_sizes as LS, library_us as US
ok(not LW.problems(every), 'weights: every organizer gives every person a list of classes or a sentence')
W = LW.data(every); mine = lambda o, g, s, a, lb: next(c[0] for c in W['c'][W['w'][[x[0] for x in W['o']].index(o)][g][s][FI.AGES.index(a)]] if c[1] is None or lb <= c[1])
ok([mine('ibjjf-rules', 0, 0, 'A', 170), mine('ibjjf-rules', 1, 0, 'A', 162.7), mine('naga-rules', 1, 0, 'A', 140), mine('agf-rules', 0, 1, 'A', 181)] == ['Middle', 'Middle', 'Featherweight', 'Heavy'], 'weights: four people land in the class their organizer prints')
ok(not LS.problems(), 'sizes: every chart can be read and no text of ours has a hyphen')
S = {b['i']: b['c'] for b in LS.data()}; fit = lambda v, lo, hi: (lo is None or v >= lo) and (hi is None or v <= hi)
size = lambda b, cut, inch, lb: [r[0] for r in S[b][cut]['r'] if fit(inch, r[1], r[2]) and (S[b][cut]['nw'] or fit(lb, r[3], r[4]))]
ok([size('fuji', 'men', 69, 175), size('kingz', 'men', 69, 175), size('gold-bjj', 'women', 64, 130), size('gold-bjj', 'kids', 50, 55), size('venum', 'men', 77, 300)] == [['A2H', 'A3'], ['A1L', 'A2'], ['F1'], ['K2'], ['A5']], 'sizes: five people get the sizes the charts print')
b = copy.deepcopy(LS.load()); b['brands'][0]['charts'][0]['rows'][0][1] = '5\'13"'
try: LS.data(b); stopped = False
except FI.Bad: stopped = True
ok(stopped, 'sizes: a height that cannot be read stops the page')
ok(not US.problems(), 'national: every event has its dates, a state, an organizer address we know and a place on the map')
ev = US.events(); ok(len({x['id'] for x in ev}) == len(ev) and all(US.where(x) for x in ev) and {x['id'] for x in L.upcoming() if x['state'] == 'FL'} <= {x['id'] for x in ev}, 'national: no event twice, every one has a place, every Florida event of the calendar is there')
ok(US.where(dict(city='Winter Springs', state='FL')) and US.where(dict(city='St. Charles', state='MO')) == US.where(dict(city='Saint Charles', state='MO')) and US.where(dict(city='?', state='TX', zip='75201')), 'national: a town is found by its plain name, and by its ZIP code')
u0 = US.load(); naga = [x for x in u0['events'] if x['source'] == 'naga']; hp = os.path.join(tmp, 'u.json')
def urun(h): json.dump(h, open(hp, 'w')); return US.refresh(hp, DAY)
urun(dict(sources=dict(naga=dict(ok=False, note='outage')), events=[])); ok(US.load()['events'] == u0['events'], 'national refresh: a list that did not load changes nothing')
urun(dict(sources=dict(naga=dict(ok=True)), events=[dict(source='naga', id=x['id'], start='2027-05-08' if x is naga[0] else x['start'], end='2027-05-08' if x is naga[0] else x['end']) for x in naga[:-1]]))
u1 = {x['id']: x for x in US.load()['events']}
ok(u1[naga[0]['id']]['start'] == '2027-05-08' and len(u1) == len(u0['events']) and u1[naga[-1]['id']]['missed'] == 1 and u1[naga[1]['id']]['missed'] == 0, 'national refresh: a new date is taken, and an event that is gone from the list stays and is counted')
ok(US.load()['checked'] == u0['checked'], 'national refresh: the date on the page moves only when every list was read')
try: urun(dict(sources=dict(naga=dict(ok=True)), events=[dict(source='naga', id='naga-nowhere', org='NAGA', title='NAGA Nowhere', start='2027-06-01', city='Nowhere Town', state='TX', url='https://www.nagafighter.com/event/nowhere/')])); refused = False
except SystemExit: refused = True
ok(refused and len(US.load()['events']) == len(u0['events']), 'national refresh: an event the search cannot place is refused, and nothing is written')
# Smoothcomp, JJWL and the same event on two lists (owner, January 1, 2027: "Why doesn't the national search include JJWL and everything else on Smoothcomp?")
import library_smoothcomp as SC
n0 = US.load()['events'][0:0] + [x for x in US.load()['events'] if x['source'] == 'naga' and not x.get('also')] or [x for x in US.load()['events'] if x['source'] == 'naga']; a = n0[0]; at = US.where(a); size0 = len(US.load()['events'])
far = dict(source='smoothcomp', id='smoothcomp-1', org='NAGA', title='NAGA Somewhere', start=a['start'], end=a['end'], city='Houston' if a['state'] != 'TX' else 'Seattle', state='TX' if a['state'] != 'TX' else 'WA', url='https://naga.smoothcomp.com/en/event/1')
urun(dict(sources=dict(smoothcomp=dict(ok=True)), events=[dict(far, id='smoothcomp-2', city=a['city'], state=a['state'], at=list(at)), far])); d = {x['id']: x for x in US.load()['events']}
ok('smoothcomp-2' not in d and 'smoothcomp-2' in d[a['id']]['also'] and 'smoothcomp-1' in d, 'national refresh: an event that is on two lists stays one entry, another event of the same organizer on that day is added')
before = json.dumps(US.load()['events'], sort_keys=True); urun(dict(sources=dict(smoothcomp=dict(ok=True)), events=[dict(far, id='smoothcomp-2', city=a['city'], state=a['state'], at=list(at)), far])); ok(len(US.load()['events']) == len(d), 'national refresh: the same Smoothcomp list again adds nothing')
ok([SC.clean(t, o) for t, o in (('NEWBREED CLEVELAND NEW YEAR CHAMPIONSHIP 2027', 'NEWBREED'), ('Grappling X 1/24/2027 Central Valley Jiu Jitsu Championships, Clovis, CA', 'Grappling X'), ('United Grappling Fresno - CA - January 9', 'United Grappling'), ('SuperHero Kids - Oklahoma City - January 30', 'United Grappling'), ('ENCOUNTER COMBAT RALEIGH JiuJitsu - May 15, 2027', ''), ('Maine Kids NoGi Tournament', ''))] ==
   ['NEWBREED Cleveland New Year Championship', 'Grappling X Central Valley Jiu Jitsu Championships', 'United Grappling Fresno', 'SuperHero Kids Oklahoma City', 'Encounter Combat Raleigh Jiu-Jitsu', 'Maine Kids No Gi Tournament'], 'smoothcomp: six titles come out clean')
ok([SC.town(t) for t in ('Syracuse, New York', 'Ontario, CA', 'Midvale, UT 84047', 'Greensboro', 'Oak Lawn, IL, USA')] == [('Syracuse', 'NY'), ('Ontario', 'CA'), ('Midvale', 'UT'), ('Greensboro', ''), ('Oak Lawn', 'IL')], 'smoothcomp: town and state are read from five ways to write them')
h, _ = SC.harvest([[1, '-', 'Spring In-House Tournament', '2027-05-01', '', 'Austin, TX', '30.2', '-97.7', '17'], [2, '-', 'BJJ Season Pass', '2027-01-01', '2027-12-31', 'Austin, TX', '30.2', '-97.7', '1'], [3, 'fujibjj', 'FUJI BJJ Austin Open', '2027-05-01', '', 'Austin, TX', '0.0', '0.0', '17']])
ok([x['id'] for x in h['events']] == ['smoothcomp-3'] and 'at' not in h['events'][0] and US.where(h['events'][0]), 'smoothcomp: private events and passes stay out, and a point in the sea is not used')
u = {x['id']: x for x in json.load(open(os.path.join(HERE, 'library', 'events_us.json')))['events'] if x['end'] >= DAY}; own = US.decided(); near = [x for x in u.values() if x.get('at')]
ok(all([x['city'], x['state']] == own['towns'][i.removeprefix('smoothcomp-')] for i, x in u.items() if i.removeprefix('smoothcomp-') in own['towns']), 'national: every town that was looked up is on the page')
ok(len([x for x in u.values() if US.maplink(x, own)]) > .9 * len(u) and not any(US.maplink(dict(x, venue=''), own) for x in near if US.rough(x, own)), 'national: nine of ten open the venue on a map, and a pin in the middle of a town does not')
ok(US.settle(dict(id='smoothcomp-35297', city='Atlanta', state='GA'), own['towns'])['city'] == 'Marietta', 'national: a town that was looked up stays, whatever the list prints')
ok({x['org'] for x in US.events()} >= {'JJWL', 'FUJI BJJ', 'Grappling Industries', 'NEWBREED', 'NAGA', 'AGF', 'IBJJF', 'Tap Cancer Out'}, 'national: the large organizers are all there')
shutil.rmtree(tmp); print(n, 'checks passed')
