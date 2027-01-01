"""Takes a harvest of organizer pages into sync/library/events.json. See sync/library/README.md for the file format.

What it promises:
  * a source that failed, or that gave nothing, changes nothing: no date, no cancellation, no new "checked" day
  * an event is known by its id, so a new date is an update and never a second entry
  * a find that is not certain goes to review.json and not on the site
  * every change is written in CHANGELOG.md, the version before it stays in events.last-good.json
  * bad data stops the update before anything is written, and the files are swapped in one step
"""
import copy, datetime, json, os, re, sys
import library as L

FIELDS = ('title', 'city', 'state', 'country', 'venue', 'zip', 'at', 'format', 'who', 'note', 'deadline', 'url', 'evidence', 'status', 'registration')
NEED = ('id', 'org', 'title', 'start', 'city', 'url')


def path(f): return os.path.join(L.LIB, f)
def save(f, x): L.put(path(f), json.dumps(x, indent=1, ensure_ascii=False) + '\n')


def refresh(harvest_file, today=None):
    h = json.load(open(harvest_file, encoding='utf-8')); today = today or L.TODAY
    doc = L.load('events.json'); before = copy.deepcopy(doc); review = L.load('review.json'); sources = L.load('sources.json'); log = []
    by = {x['id']: x for x in doc['events']}; seen, per = set(), {}
    for x in h.get('events', []): per[x.get('source')] = per.get(x.get('source'), 0) + 1
    good = set(); off = L.held()
    for name, s in h.get('sources', {}).items():
        cur = sources.setdefault(name, {'last_ok': None}); n = per.get(name, 0); expect = [x for x in doc['events'] if owner(x) == name and x['end'] >= today]
        if s.get('ok') and (n or not expect or s.get('nothing_listed')):
            good.add(name); cur.update(ok=True, last_ok=today, note=s.get('note', ''))
        else:
            why = s.get('note') or ('the page gave no events, %d were expected' % len(expect) if s.get('ok') else 'not readable')
            cur.update(ok=False, note=why); log.append('SOURCE FAILED: %s, %s. Its events keep the day they were last checked.' % (name, why))
    for name in sources:
        if name not in h.get('sources', {}) and not sources[name].get('optional'): sources[name]['ok'] = False; sources[name]['note'] = 'not read in the run of ' + today; log.append('SOURCE NOT READ: ' + name)
    for x in h.get('events', []):
        i = x.get('id')
        if x.get('source') not in good: continue
        if i in seen: log.append('Duplicate in the harvest left out: %s' % i); continue
        seen.add(i); cur = by.get(i)
        if cur is None and i in off: log.append('POSTPONED, left out: %s. The watchlist has it. When its organizer gives a new day, take it off the watchlist first' % (x.get('title') or i)); continue
        if cur is None:                                    # the same event under another organizer's address
            twin = [y for y in doc['events'] if x.get('org') != 'IBJJF' and y['start'] == x.get('start') and y['city'].lower() == (x.get('city') or '').lower() and org(y['org']) == org(x.get('org'))]
            if twin: cur = twin[0]; log.append('%s is %s, already listed' % (i, cur['id'])); seen.add(cur['id'])
        if cur is not None:
            a, b = x.get('start') or cur['start'], x.get('end') or x.get('start') or cur['end']
            if (a, b) != (cur['start'], cur['end']):
                log.append('NEW DATE: %s, %s to %s (was %s to %s)' % (cur['title'], a, b, cur['start'], cur['end'])); cur['start'], cur['end'] = a, b; cur['seq'] = cur.get('seq', 0) + 1
            x = where(x, cur, log)
            for k in FIELDS:
                if x.get(k) not in (None, '') and x[k] != cur.get(k):
                    if k in ('city', 'venue', 'status', 'deadline', 'url'): log.append('%s: %s is now %s' % (cur['title'], k, x[k]))
                    cur[k] = x[k]
            cur['verified'] = today; cur['missed'] = 0; continue
        new = dict(id=i, org=x.get('org'), title=x.get('title'), start=x.get('start'), end=x.get('end') or x.get('start'), original_start=x.get('start'), original_end=x.get('end') or x.get('start'), city=x.get('city'), state=x.get('state', ''),
                   country=x.get('country', 'US'), venue=x.get('venue', ''), format=x.get('format', []), who=x.get('who', ''), note=x.get('note', ''), deadline=x.get('deadline'), status=x.get('status', 'confirmed'), major=bool(x.get('major')), url=x.get('url'),
                   evidence=x.get('evidence') or x.get('url'), verified=today, seq=0, missed=0)
        for k in ('zip', 'at'):
            if x.get(k): new[k] = x[k]
        trouble = [k for k in NEED if not x.get(k)] + L.problems({'events': [new]})
        if x.get('confirmed') and not trouble: doc['events'].append(new); by[i] = new; log.append('ADDED: %s, %s, %s' % (new['title'], new['start'], new['city'])); review = [r for r in review if r['id'] != i]
        elif i and not any(r['id'] == i for r in review):
            review.append(dict(id=i, title=x.get('title'), reason='; '.join(map(str, trouble)) or x.get('why') or 'not confirmed on the organizer page', url=x.get('url'), found=today)); log.append('TO REVIEW: %s' % x.get('title'))
    for x in doc['events']:
        if x['end'] >= today and owner(x) in good and x['id'] not in seen:
            x['missed'] = x.get('missed', 0) + 1; log.append('NOT ON THE ORGANIZER LIST (%d in a row): %s. It stays on the site, open its page.' % (x['missed'], x['title']))
    for x in doc['events']:
        if x['end'] >= today and x['state'] == 'FL' and not L.street(x): log.append('NO STREET ADDRESS: %s, %s, %s, %s' % (x['id'], x['title'], x['start'], x['venue'] or x['city']))
    past = [x for x in doc['events'] if x['end'] < today]
    if past:
        arch = L.load('archive.json') if os.path.exists(path('archive.json')) else []
        have = {x['id'] for x in arch}; arch += [x for x in past if x['id'] not in have]; doc['events'] = [x for x in doc['events'] if x['end'] >= today]; log.append('%d past events moved to the archive' % len(past))
    if h.get('sources') and all(n in good for n, c in sources.items() if not c.get('optional')): doc['checked'] = today     # only a run that read everything moves the date at the top
    doc['events'].sort(key=lambda x: (x['start'], x['title']))
    bad = L.problems(doc, L.load('watchlist.json'))
    lost = len(before['events']) - len(past) - len(doc['events'])
    if lost > 0: bad.append('%d events would disappear' % lost)
    if bad: print('REFUSED, nothing was changed:\n' + '\n'.join(bad)); raise SystemExit(2)
    changed = json.dumps(before, sort_keys=True) != json.dumps(doc, sort_keys=True)
    if changed: save('events.last-good.json', before)
    if past: save('archive.json', arch)
    save('events.json', doc); save('review.json', review); save('sources.json', sources)
    head = '## ' + today; p = path('CHANGELOG.md'); old = open(p, encoding='utf-8').read(); lines = [l for l in log if '* ' + l not in old.split(head, 1)[-1].split('\n## ', 1)[0] or head not in old]
    if lines:
        body = '\n'.join('* ' + l for l in lines)
        old = old.replace(head + '\n', head + '\n' + body + '\n', 1) if head in old else old.replace('\n\n', '\n\n' + head + '\n' + body + '\n\n', 1); L.put(p, old)
    print('\n'.join(log) or 'no change'); print('sources read: %d of %d' % (len(good), len(sources)))
    return log


def where(x, cur, log):
    """Organizers often print less than we know: the big city instead of the town, or the hall without its street. That never replaces an address. A different hall does, and then the old street, ZIP code and pin go."""
    x = dict(x); hall = x.get('venue') or ''; have = cur.get('venue') or ''; flat = lambda s: re.sub(r'[^a-z0-9]', '', s.lower())
    if not hall:
        if L.street(cur) and x.get('city') and x['city'] != cur['city']: log.append('%s: the list says %s, our venue is in %s. Left as it is, open its page' % (cur['title'], x['city'], cur['city'])); x.pop('city')
    elif have and not L.street(x) and flat(have.split(', ')[0]).startswith(flat(hall)): x.pop('venue'); x.pop('city', None)
    elif flat(hall) != flat(have):
        for k in ('zip', 'at'):
            if not x.get(k): cur.pop(k, None)
    moved = tuple(x.get(k) or cur.get(k) for k in ('venue', 'city', 'zip')) != tuple(cur.get(k) for k in ('venue', 'city', 'zip'))
    if moved: cur['seq'] = cur.get('seq', 0) + 1            # calendars that have the event take the new place
    return x


def org(s): return re.sub(r'[^a-z]', '', (s or '').lower()).replace('bjj', '')
def owner(x):
    """Which source of the harvest is in charge of an event."""
    i = x['id']
    return x.get('source_name') or ('smoothcomp' if i.startswith('smoothcomp-') else i.split('-')[0])
