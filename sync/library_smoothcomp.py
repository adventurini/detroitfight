"""Turns Smoothcomp's public list of coming events in the United States into a harvest for the national tournament search (owner, January 1, 2027: "Why doesn't the national search include JJWL and everything else on Smoothcomp?").

    python3 sync/library_smoothcomp.py ROWS.json OUT.json

ROWS.json is what a browser reads from one page, https://smoothcomp.com/en/events/upcoming?countries=US, in its variable `events`. One row per event:
    [id, subdomain or "-", title, start, end or "", town as printed, latitude, longitude, category codes as one string]
    JSON.stringify(window.events.filter(e=>(e.categoryGroups||[]).some(k=>['1','7','3','4'].includes(k))).map(e=>[e.id,new URL(e.url).hostname.replace('.smoothcomp.com','').replace('smoothcomp.com','-'),e.title.trim(),e.startdate,e.enddate===e.startdate?'':e.enddate,(e.location_city||'').trim(),e.location_lat,e.location_long,e.categoryGroups.join('.')]))
Codes: 1 is Jiu-Jitsu, 7 is No Gi, 3 and 4 are grappling. Everything else (judo, karate, Muay Thai) stays out.

One page load is all that is needed. Smoothcomp asks scripts that open single event pages to prove they are a browser: do not do that, and never get around it.
OUT.json has the source "smoothcomp". library_us.refresh() leaves Florida to the Florida calendar and does not list an event twice that NAGA or AGF already gave us.

smoothcomp_us.json keeps what a person decided: "skip" (id: why it is not on the list), "titles" and "towns" (id: a better text), "rough" (id: its pin is only the middle of the town, so it gets no map link), "orgs" (subdomain: name) and "names" (start of a title: name).
An event of an organizer without a name goes under "Local organizers".
"""
import json, os, re, sys
import library as L
import library_us as US

LOCAL = 'Local organizers'
PAGE = 'https://smoothcomp.com/en/events/upcoming?countries=US'
CAPS = set('NAGA AGF FUJI BJJ NEWBREED UFC ADCC AVA WVGO PBG IGC GWU NJBJJF IBJJF PBJJF AZBJJL ABJJC SJJIF NABJJF RGV AKA OJJ AMP II III IV V XX XXXII XXXIII KY TN NJ GA NC IE USA'.split())
SMALL = set('of the and a an in on at for'.split())
MONTH = r'(?:jan|feb|mar|apr|may|june?|july?|julho|aug|sep|sept|oct|nov|dec)[a-z]*'
NOT = re.compile(r'(?i)season pass|clinic|seminar|in.?house|volunteer|referee|coach(?:es)? registration|superfight|training camp|scrimmage')       # never an open tournament


def load(): return L.load('smoothcomp_us.json')


def words(s):
    """Capitals only where a name has them: NEWBREED CLEVELAND NEW YEAR CHAMPIONSHIP becomes NEWBREED Cleveland New Year Championship."""
    shout = sum(w.isupper() and len(w) > 3 and w not in CAPS for w in re.findall(r"[A-Za-z']+", s)); out = []
    for i, w in enumerate(s.split(' ')):
        core = re.sub(r"[^A-Za-z']", '', w)
        if core.upper() in CAPS and (core.isupper() or core.upper() in ('BJJ', 'FUJI', 'NAGA')): w = w.replace(core, core.upper())
        elif core.isupper() and len(core) > 1 and (shout or len(core) > 3): w = w.replace(core, core.lower() if i and core.lower() in SMALL else core[0] + core[1:].lower())
        elif core and i == 0 and core.islower(): w = w[0].upper() + w[1:]
        out.append(w)
    return ' '.join(out)


def clean(t, org=''):
    t = t.replace('\u2019', "'").replace('\u2018', "'").replace('\u201c', '"').replace('\u201d', '"').replace('\u00a0', ' ')
    t = re.sub(r'(?i)\s*\(?presented by [^)]*\)?|\s*[-|]?\s*powered by .*$', '', t)
    if org == 'Grappling X':
        m = re.match(r'(?i)grappling x [\d/]+ (.*?(?:championships|games))', t); t = 'Grappling X ' + m[1] if m else t
    t = re.sub(r'(?i)[\s,|-]*\b' + MONTH + r'\.? +\d{1,2}(?:st|nd|rd|th)?\b(?: ?[,-]? ?20\d\d)?', ' ', t); t = re.sub(r'\b\d\d-\d\d-\d\d\b', '', t)
    t = re.sub(r'(?i)\bno-gi\b|\bnogi\b', 'No Gi', t); t = re.sub(r'(?i)\bjiu-jitsu\b|\bjiujitsu\b', 'Jiu@Jitsu', t)
    t = re.sub(r'\s+[-\u2013\u2014|]+\s+|\s*[|\u2013\u2014]\s*', ', ', t).replace('-', ' ').replace('@', '-')
    t = re.sub(r'(?<![\d/])\b2027\b', '', t)
    if org in ('United Grappling', 'Submission Challenge'): t = re.sub(r',\s*[A-Z]{2}\b|\s*,\s*(?:%s)(?=\s*$|\s*,)' % '|'.join(US.STATES.values()), '', t).replace(',', ' ')
    t = re.sub(r'\s+', ' ', t); t = re.sub(r'\s+([,.:)])', r'\1', t); t = re.sub(r'(?:, ?)+,', ',', t); t = re.sub(r'\( *\)', '', t)
    return words(re.sub(r'\s+', ' ', t).strip(' ,-.:'))


NAMES = {US.plain(v): k for k, v in US.STATES.items()}; TOWNS = []


def state_at(la, lo):
    """The state and the distance in miles of the nearest town we know."""
    if not TOWNS:
        for c in 'abcdefghijklmnopqrstuvwxyz':
            for n, v in US.part('c-' + c).items(): TOWNS.extend((a, b, s) for s, a, b in v)
    p = min(TOWNS, key=lambda q: (q[0] - la) ** 2 + ((q[1] - lo) * .78) ** 2); return p[2], L.miles((la, lo), p[:2])


def town(text):
    """"Syracuse, New York", "Ontario, CA" or "Midvale, UT 84047" as town and state. The state is empty when it is not there."""
    t = re.sub(r'(?i)(?:,?\s*\b(united states|usa|\d{5}))+$', '', text.strip(' ,')).strip(' ,')
    m = re.match(r'^(.*?)[,\s]+([A-Za-z]{2})\.?$', t)
    if m and m[2].upper() in US.STATES: return m[1].strip(' ,'), m[2].upper()
    w = t.replace(',', ' ').split()
    for k in (3, 2, 1):
        if len(w) > k and US.plain(' '.join(w[-k:])) in NAMES: return ' '.join(w[:-k]), NAMES[US.plain(' '.join(w[-k:]))]
    return t, ''


def harvest(rows):
    own = load(); out = []; log = []
    for i, host, title, start, end, place, la, lo, codes in rows:
        i = str(i); codes = set(codes.split('.') if '.' in codes else list(codes))
        if i in own['skip']: continue
        if NOT.search(title): log.append('LEFT OUT by its name: %s, %s' % (i, title)); continue
        if end and (L.iso(end) - L.iso(start)).days > 4: log.append('LEFT OUT, %s to %s is not one event: %s, %s' % (start, end, i, title)); continue
        org = own['orgs'].get(host) or next((v for k, v in own['names'].items() if title.lower().startswith(k)), LOCAL)
        c, s = own['towns'].get(i) or town(place); at = None
        if la and lo:
            near, far = state_at(float(la), float(lo))
            if far < 25: at = [round(float(la), 5), round(float(lo), 5)]; s = s or near
        if not s: log.append('NO STATE: %s, %s, %s. Add it to "towns"' % (i, title, place)); continue
        x = dict(source='smoothcomp', id='smoothcomp-' + i, org=org, title=own['titles'].get(i) or clean(title, org), start=start, end=end or start, city=' '.join(w if re.search('[a-z]', w) and w[0].isupper() else w.capitalize() for w in c.replace('-', ' ').split()), state=s,
                 format=(['gi'] if '1' in codes and codes & set('734') else []) + (['nogi'] if codes & set('734') else []), url='https://%ssmoothcomp.com/en/event/%s' % ('' if host == '-' else host + '.', i), evidence=PAGE)
        if at: x['at'] = at
        mid = US.middle(x)
        if at and i not in own['towns'] and mid and L.miles(at, mid) > 4: log.append('THE VENUE IS %d MILES FROM %s, %s: %s, %s. The pin is %s,%s. Look up the town it is in and add it to "towns" when it is another one' % (L.miles(at, mid), x['city'], s, i, x['title'], at[0], at[1]))
        out.append(x)
    return {'sources': {'smoothcomp': {'ok': len(out) > 200, 'note': 'Public list of coming events. Grappling Industries, FUJI BJJ, NEWBREED and about 70 more organizers. What another row already has is counted there'}}, 'events': out}, log


if __name__ == '__main__':
    h, log = harvest(json.load(open(sys.argv[1], encoding='utf-8'))); print('\n'.join(log)); print(len(h['events']), 'events')
    json.dump(h, open(sys.argv[2], 'w', encoding='utf-8'), ensure_ascii=False, indent=1)
