"""The tournament rules pages (owner, December 31, 2026): one page per organizer, and one page that compares them.

The data is in sync/library/rules/<address>.json, one file per page. library.py calls pages() and writes what comes back.
A cell of a submission chart is one letter: Y legal, N illegal, S legal with a limit (the row then needs a note), G only in No Gi, g needs a gi.
"""
import json, os, re
import library as L
import library_finder as FI

HUB = L.HUB
ORDER = ['ibjjf-rules', 'adcc-rules', 'ufc-bjj-rules', 'naga-rules', 'jjwl-rules', 'fuji-bjj-rules', 'grappling-industries-rules', 'agf-rules']
SOURCES = L.HOSTS + ('ufc.com', 'smpfiles.blob.core.windows.net', 'drive.google.com')
OLD = 45      # days until a CHECK line says that the rules were not read again
CELL = {'Y': ('y', 'Yes'), 'N': ('n', 'No'), 'S': ('s', 'Limits'), 'G': ('s', 'No Gi only'), 'g': ('o', 'Gi only')}
GROUPS = ('adults', 'masters', 'kids'); HEAD = {'adults': 'Adults', 'masters': 'Masters', 'kids': 'Kids and Teens'}
e = L.esc
CSS = '''<style>
.rl-w{max-width:1000px;padding-top:64px;padding-bottom:64px}
.rl-j{display:flex;flex-wrap:wrap;gap:8px;justify-content:center;margin:26px 0 0}.rl-j a{display:inline-flex;align-items:center;min-height:44px;padding:0 16px;border:1px solid #6b7a67;color:#fff;font-size:17px}
.rl-j a:focus-visible,.rl-w a:focus-visible,.rl-w summary:focus-visible{outline:3px solid #fff;outline-offset:2px}
.rl-w .results-table-wrap{margin:10px 0 22px;max-width:none}
.rl-w h4{margin:18px 0 0;font-size:24px}
.rl-c,.rl-k,.rl-2{width:100%;border-collapse:collapse;font-size:17px}
.rl-c th,.rl-c td,.rl-k th,.rl-k td,.rl-2 th,.rl-2 td{padding:10px 8px;border-top:1px solid rgba(255,255,255,.14);text-align:center;vertical-align:middle;color:var(--grey)}
.rl-c th:first-child,.rl-k th:first-child{position:sticky;left:0;z-index:1;text-align:left;min-width:132px;max-width:330px;background:var(--black)}
.rl-c tbody th[scope=row],.rl-k th[scope=row],.rl-2 th{color:#fff;font-weight:600;line-height:1.2}.rl-2 th,.rl-2 td{text-align:left;padding:10px 14px}.rl-2 th{width:55%}.rl-2.q th{width:30%}
.rl-c small{display:block;margin-top:2px;font-size:14px;font-weight:400;color:#b5b5b5}.rl-c small.w{color:#F0C86E}
.rl-c thead{position:absolute;width:1px;height:1px;overflow:hidden;clip:rect(0,0,0,0)}
.rl-g th{color:var(--green)!important;font-size:19px;font-weight:700;border-top:2px solid var(--green)!important}.rl-g td{font-size:14px!important;line-height:1.15;color:#fff!important;font-weight:600;border-top:2px solid var(--green)!important;min-width:58px}
.rl-c td.y{background:#24432B;color:#fff;font-weight:700}.rl-c td.n{background:#3A1F1F;color:#FFD9D4}.rl-c td.s{background:#4D3F17;color:#fff;font-weight:700;line-height:1.1}.rl-c td.o{color:#b5b5b5;font-size:14px;line-height:1.1}
.rl-k thead th{color:#fff;font-weight:600;font-size:15px;line-height:1.15;border-top:0}.rl-k td{min-width:64px;font-variant-numeric:tabular-nums}.rl-k.t td{text-align:left;line-height:1.5}.rl-k.t thead th{text-align:left}
.rl-key{display:flex;flex-wrap:wrap;gap:6px 18px;margin:0 0 6px;font-size:16px;color:var(--grey)}.rl-key b{display:inline-block;min-width:38px;margin-right:6px;padding:0 7px;text-align:center;color:#fff}.rl-key .y{background:#24432B}.rl-key .n{background:#3A1F1F}.rl-key .s{background:#4D3F17}
.rl-w details{margin:0 0 22px;border:1px solid rgba(125,155,118,.35)}.rl-w summary{min-height:48px;padding:12px 16px;font-size:18px;font-weight:600;color:#fff;cursor:pointer}.rl-w details>div{padding:0 12px 4px}
.rl-new{border-left:4px solid var(--green);padding-left:20px}.rl-hint{display:none;font-size:15px;color:#b5b5b5;margin:0}
.rl-o{display:grid;grid-template-columns:repeat(auto-fit,minmax(210px,1fr));gap:12px;margin-top:20px}.rl-o a{display:block;padding:16px 18px;background:var(--black);border:1px solid rgba(125,155,118,.25);color:var(--grey);font-size:16px}.rl-o strong{display:block;color:#fff;font-size:20px}
.rl-22{display:grid;grid-template-columns:1fr 1fr;gap:0 40px;align-items:start}
@media(max-width:820px){.rl-w{padding-left:16px;padding-right:16px}.rl-22{grid-template-columns:1fr}.rl-hint{display:block}.rl-j{justify-content:flex-start}.rl-c th,.rl-c td,.rl-k th,.rl-k td{padding:9px 5px;font-size:16px}.rl-c th:first-child,.rl-k th:first-child{min-width:118px;max-width:150px}.rl-g td{font-size:13px!important}.rl-c small{font-size:13px}.rl-c.f td,.rl-c.f .rl-g td{min-width:0;padding:9px 2px}.rl-c.f .rl-g td{font-size:12px!important}.rl-c.f th:first-child{min-width:96px;max-width:118px}.rl-k.f td,.rl-k.f thead th{min-width:0;padding:9px 3px}.rl-k.f th:first-child{min-width:88px}}
</style>'''


def data():
    out = []
    for s in ORDER:
        p = os.path.join(L.LIB, 'rules', s + '.json')
        if os.path.exists(p): out.append(json.load(open(p, encoding='utf-8')))
    return out


def tech(): return json.load(open(os.path.join(L.LIB, 'rules', 'techniques.json'), encoding='utf-8'))


def lists(r, g):
    c = r['charts'][g]
    if not c.get('same'): return c['lists']
    return [dict(x, title=x['title'].replace(HEAD[c['same']], HEAD[g]).split(', 18')[0]) for x in r['charts'][c['same']]['lists']]


def problems(r, T):
    """Everything that is wrong with one rules file. While a file has a problem no rules page is written again, the ones that are there stay."""
    out = []; s = r.get('slug', '?'); add = lambda m: out.append('%s: %s' % (s, m)); ordered = [k for _, ks in T['groups'] for k in ks]
    for k in ('slug', 'org', 'name', 'full', 'title', 'desc', 'h1', 'lead', 'version', 'checked', 'sources', 'short', 'facts', 'charts', 'weights', 'points', 'scoring', 'times', 'ages', 'wear', 'faq'):
        if not r.get(k): add('no ' + k)
    if out: return out
    try:
        if L.iso(r['checked']).isoformat() > L.TODAY: add('checked in the future')
    except Exception: add('checked is not a date')
    for x in r['sources']:
        m = re.match(r'https://([a-z0-9.-]+)/', x['url'] + '/')
        if not m or not any(m[1] == h or m[1].endswith('.' + h) for h in SOURCES): add('the source is not a page of the organizer: ' + x['url'])
        if not x.get('mark'): add('a source without a mark: ' + x['label'])
    for g in GROUPS:
        c = r['charts'].get(g)
        if not c or not c.get('intro') or not (c.get('lists') or c.get('same') in GROUPS): add('no chart for ' + g); continue
        for l in c.get('lists', []):
            seen = set()
            for row in l['rows']:
                k, v = row[0], row[1]
                if k not in T['names'] or k not in ordered: add('%s: unknown technique %s' % (l['title'], k))
                if k in seen: add('%s: %s is there twice' % (l['title'], k))
                seen.add(k)
                if len(v) != len(l['cols']) or set(v) - set(CELL): add('%s: %s has the cells %s for %d columns' % (l['title'], k, v, len(l['cols'])))
                if 'S' in v and len(row) < 3: add('%s: %s has a limit and no note' % (l['title'], k))
            if len(l.get('from', [])) != len(l['cols']): add('%s: "from" needs one entry for each column' % l['title'])
            if not {'armbar', 'heelhook', 'slam'} <= seen: add('%s: armbar, heel hook or slam is missing' % l['title'])
    for w in r['weights']:
        for row in w['rows']:
            if len(row) != len(w['cols']) + 1: add('%s: %s has %d cells for %d columns' % (w['title'], row[0], len(row) - 1, len(w['cols'])))
            elif w.get('wide') and [float(x) for x in row[1:]] != sorted(float(x) for x in row[1:]): add('%s: %s does not go up' % (w['title'], row[0]))
        for i in range(1, len(w['cols']) + 1):
            if w.get('text') or w.get('wide') is None and any(len(row) <= i for row in w['rows']): continue
            col = [float(m[1]) for m in (re.match(r'(?:Over )?(\d+(?:\.\d+)?)', row[i]) for row in w['rows'] if not row[0].startswith('Challenger')) if m]
            if col != sorted(col): add('%s: column %s does not go up' % (w['title'], w['cols'][i - 1]))
    return out


def chart(r, l, T):
    rows = {x[0]: x for x in l['rows']}; body = ''; t = l['title']; n = len(l['cols'])
    for name, ks in T['groups']:
        ks = [k for k in ks if k in rows]
        if not ks: continue
        body += '<tbody><tr class="rl-g"><th scope="rowgroup">%s</th>%s</tr>' % (e(name), ''.join('<td aria-hidden="true">%s</td>' % e(c) for c in l['cols']))
        for k in ks:
            x = rows[k]; a, b = T['names'][k]; note = x[2] if len(x) > 2 else ''
            body += '<tr><th scope="row">%s%s%s</th>%s</tr>' % (e(a), '<small>%s</small>' % e(b) if b else '', '<small class="w">%s</small>' % e(note) if note else '', ''.join('<td class="%s">%s</td>' % CELL[c] for c in x[1]))
        body += '</tbody>'
    return '<h4>%s</h4><div class="results-table-wrap" tabindex="0" role="region" aria-label="%s"><table class="rl-c%s"><caption class="sr-only">%s: %s. Yes means legal.</caption><thead><tr><th scope="col">Submission</th>%s</tr></thead>%s</table></div>' % (
        e(t), e(r['name'] + ' legal submissions, ' + t), ' f' if n > 4 else '', e(r['name'] + ' legal submissions'), e(t), ''.join('<th scope="col">%s</th>' % e(c) for c in l['cols']), body)


def two(rows, a, b, cap, cls=''): return '<div class="results-table-wrap"><table class="rl-2%s"><caption class="sr-only">%s</caption><thead class="sr-only"><tr><th scope="col">%s</th><th scope="col">%s</th></tr></thead><tbody>%s</tbody></table></div>' % (cls, e(cap), e(a), e(b), ''.join('<tr><th scope="row">%s</th><td>%s</td></tr>' % (e(x), e(y)) for x, y in rows))
def ul(items): return '<ul class="lib-l">%s</ul>' % ''.join('<li>%s</li>' % x for x in items)
def para(s): return '<p class="body-text">%s</p>' % s


def events(r):
    """The Florida dates of this organizer, from the calendar. No event date is written on a rules page by hand."""
    ev = [x for x in L.upcoming() if x['state'] == 'FL' and (x['org'] == r['org'] or x['org'].startswith(r['org'] + ' '))]
    return ev, [z for z in L.load('watchlist.json') if z['florida'] and z['title'].startswith(r['org']) and z['status'] != 'postponed']


def sec(i, h, inner): return '<section class="section lib rl-w" aria-labelledby="%s">\n  <h2 id="%s">%s</h2>\n  %s\n</section>\n<div class="page-divider"></div>\n' % (i, i, e(h), inner)


def page(r, T, every):
    n = e(r['name']); d = L.day(r['checked'], 'en'); ev, watch = events(r)
    nxt = '%s, %s' % (L.span(ev[0], 'en'), ev[0]['city']) if ev else 'No date announced yet'
    jump = [('new', 'What is new' if r.get('new') else ''), ('adults', 'Adults'), ('masters', 'Masters'), ('kids', 'Kids'), ('weights', 'Weight classes'), ('points', 'Points'), ('florida', 'Florida dates'), ('/%s#finder' % HUB, 'My age and belt at all %s' % FI.number(every))]
    out = L.LIBCSS + CSS + '''<section class="sub-hero">
  <p class="hero-eyebrow">Checked %s</p>
  <h1>%s</h1>
  <p class="body-text">%s</p>
  <p class="body-text" style="font-size:17px;margin-bottom:0;">This is our summary in plain words, not the official rule book, and the organizer does not run or approve this page. The referee at the event has the last word. Read the <a href="%s" target="_blank" rel="noopener">official rules</a> before you compete.</p>
  <nav class="rl-j" aria-label="On this page">%s</nav>
</section>
''' % (e(d), e(r['h1']), e(r['lead']), e(r['sources'][0]['url']), ''.join('<a href="%s">%s</a>' % (a if a[0] == '/' else '#' + a, e(b)) for a, b in jump if b))
    out += sec('short', r['name'] + ' at a Glance', two(r['short'] + [['Next in Florida', nxt]], 'Question', 'Answer', r['name'] + ' at a glance', ' q') + para('Rules version: %s.' % e(r['version'])))
    if r.get('new'): out += sec('new', r['new']['title'], '<div class="rl-new">%s</div>' % ul(r['new']['items']))
    key = '<p class="rl-key"><span><b class="y">Yes</b>legal</span> <span><b class="n">No</b>illegal</span> <span><b class="s">Limits</b>legal with the limit named in the row</span></p>'
    for g in GROUPS:
        c = r['charts'][g]; t = ''.join(chart(r, l, T) for l in lists(r, g)); inner = para(e(c['intro']))
        inner += '<details><summary>Show the %s chart</summary><div>%s%s</div></details>' % (HEAD[g], key, t) if c.get('same') else key + t
        if c.get('notes'): inner += ul(c['notes'])
        if g == 'adults' and r.get('chart_note'): inner += para(e(r['chart_note']))
        out += sec(g, 'Legal Submissions for ' + HEAD[g], inner)
    w = ''
    for x in r['weights']:
        cap = e(r['name'] + ' weight classes, ' + x['title'])
        w += '<h3>%s</h3>%s%s<div class="results-table-wrap" tabindex="0" role="region" aria-label="%s"><table class="rl-k%s"><caption class="sr-only">%s</caption><thead><tr><th scope="col">%s</th>%s</tr></thead><tbody>%s</tbody></table></div>' % (
            e(x['title']), para(e(x['note'])), '<p class="rl-hint">Swipe the table sideways to see every class.</p>' if x.get('wide') or len(x['cols']) > 4 else '', cap, ' t' if x.get('text') else ' f' if len(x['cols']) < 5 else '', cap,
            'Age' if x.get('wide') else 'Group' if x.get('text') else 'Class', ''.join('<th scope="col">%s</th>' % e(c) for c in x['cols']), ''.join('<tr><th scope="row">%s</th>%s</tr>' % (e(row[0]), ''.join('<td>%s</td>' % e(c) for c in row[1:])) for row in x['rows']))
    out += sec('weights', r['name'] + ' Weight Classes', w)
    out += sec('points', 'Points, Ties and Penalties', '<div class="rl-22"><div>%s</div><div>%s</div></div>' % (two(r['points'], 'Position', 'Points', r['name'] + ' points'), ul(r['scoring'])))
    a = '<div class="rl-22"><div><h3>Match Times</h3>%s</div><div><h3>Age Divisions</h3>%s%s</div></div>' % (two(r['times'], 'Division', 'Time', r['name'] + ' match times'), two(r['ages'], 'Division', 'Age', r['name'] + ' age divisions'), para(e(r['ages_note'])) if r.get('ages_note') else '')
    if r.get('levels'): a += '<h3>Skill Levels</h3>' + two(r['levels'], 'Level', 'Who', r['name'] + ' skill levels')
    out += sec('divisions', 'Match Times and Divisions', a) + sec('wear', 'What to Wear and Weigh In', ul(r['wear']))
    out += sec('faq', 'Questions People Ask', ''.join('<h3>%s</h3>%s' % (e(q), para(e(x))) for q, x in r['faq']))
    fl = '<ul class="lib-ev">%s</ul>' % ''.join('<li><strong>%s</strong> <a href="/%s#%s">%s</a>, %s</li>' % (e(L.span(x, 'en')), L.CAL, x['id'], e(x['title']), e(L.place(x))) for x in ev) if ev else para('We have not found a Florida date that %s has announced. It goes on the calendar on the day it does.' % n)
    when = lambda z: '%s %s' % (L.M['en'][int(z['when'][5:7]) - 1], z['when'][:4]) if z.get('when') else 'Date to come'
    if watch: fl += '<ul class="lib-ev">%s</ul>' % ''.join('<li><strong>%s</strong> %s</li>' % (e(when(z)), e(z['title'])) for z in watch)
    out += sec('florida', r['name'] + ' in Florida', fl + para('See every organizer on the <a href="/%s">Florida Jiu-Jitsu tournament calendar</a>.' % L.CAL))
    out += sec('train', 'Get Ready With Us', para('We teach Gi and No Gi Jiu-Jitsu in Winter Springs, near Orlando, and our students compete. Bring the rule set of your event to class and ask the coach what it means for your game.') + '<p class="hero-buttons" style="margin:20px 0;"><a class="btn btn-primary" href="/free-trial">Try a free class</a> <a class="btn btn-secondary" href="/schedule">Class schedule</a></p>' + para('More: <a href="/competition-team">our competition results</a>, <a href="/florida-youth-jiu-jitsu-tournaments">a parent guide to a first tournament</a>.'))
    out += sec('others', 'Rules of Other Organizers', others(every, r['slug'])) + sources(r['sources'], d)
    url = L.SITE + '/' + r['slug']
    ld = [{'@context': 'https://schema.org', '@type': 'WebPage', 'url': url, 'name': r['title'], 'description': r['desc'], 'inLanguage': 'en', 'dateModified': r['checked'], 'isPartOf': {'@id': L.SITE + '/#website'}, 'publisher': {'@id': L.SITE + '/#business'}, 'citation': [x['url'] for x in r['sources']]},
          {'@context': 'https://schema.org', '@type': 'FAQPage', 'mainEntity': [{'@type': 'Question', 'name': q, 'acceptedAnswer': {'@type': 'Answer', 'text': x}} for q, x in r['faq']]}]
    return dict(title=r['title'], desc=r['desc'], crumb=r['name'] + ' Rules', ld=ld, llms='%s rules: legal submissions by belt and age, weight classes, points. Checked %s' % (r['name'], r['checked'])), out


def others(every, me=None):
    a = '' if me is None else '<a href="/%s#finder"><strong>What is legal for you</strong>Your age and belt at every tournament, in one chart</a>' % HUB
    return '<div class="rl-o">%s%s</div>' % (a, ''.join('<a href="/%s"><strong>%s</strong>Legal moves and weight classes</a>' % (x['slug'], e(x['name'])) for x in every if x['slug'] != me))


def sources(src, d):
    return '<section class="section lib rl-w" aria-labelledby="src">\n  <h2 id="src">Where This Comes From</h2>\n  <p class="body-text">We read the organizers themselves, not other blogs. Read on %s.</p>%s<p class="body-text">Found a mistake or a newer version? Text us at <a href="sms:+14077804136">407-780-4136</a>.</p>\n</section>' % (
        e(d), ul('<a href="%s" target="_blank" rel="noopener">%s</a>' % (e(x['url']), e(x['label'])) for x in src))


def who(r, g, keys):
    """Who may use a submission, in words, read from the charts. The list says what "legal from this column on" means: "from", and "fromG" for No Gi only."""
    parts = []
    for l in lists(r, g):
        row = next((x for k in keys for x in l['rows'] if x[0] == k), None)
        if not row: parts.append((l, 'Not listed')); continue
        v = row[1]; yes = [c in 'YG' for c in v]; i = yes.index(True) if True in yes else -1
        if i < 0: t = 'Everyone, with limits' if set(v) == {'S'} else 'Limits, see the page' if 'S' in v else 'Nobody'
        elif not all(yes[i:]): t = '; '.join(c for c, y in zip(l['cols'], yes) if y)
        else: t = (l.get('fromG') if v[i] == 'G' else l['from'][i]) or 'Everyone'
        if i >= 0 and 'S' in v: t += ', others with limits'
        parts.append((l, t))
    if len({t for _, t in parts}) == 1: return parts[0][1]
    return '. '.join('%s: %s' % (l['title'].split(', ')[-1], t[0].lower() + t[1:] if re.match('Everyone|Nobody|Blue|Brown|Purple|White', t) else t) for l, t in parts)


def hub(every, T):
    def table(cap, cols, rows): return '<div class="results-table-wrap"><table class="lib-t"><caption class="sr-only">%s</caption><thead><tr><th scope="col">Organizer</th>%s</tr></thead><tbody>%s</tbody></table></div>' % (
        e(cap), ''.join('<th scope="col">%s</th>' % e(c) for c in cols), ''.join('<tr><th scope="row"><a href="/%s">%s</a></th>%s</tr>' % (r['slug'], e(r['name']), ''.join('<td data-l="%s">%s</td>' % (e(c), e(v)) for c, v in zip(cols, vs))) for r, vs in rows))
    d = min(r['checked'] for r in every); n = {8: 'eight', 7: 'seven', 9: 'nine'}.get(len(every), str(len(every)))
    A = [('Heel hook', ['heelhook']), ('Knee bar', ['kneebar']), ('Straight foot lock', ['footlock']), ('Wrist lock', ['wrist']), ('Jumping guard', ['jumpguard', 'jumps'])]
    K = [('Guillotine', ['guillotine', 'guillotinearm']), ('Arm triangle', ['armtri']), ('Ezekiel', ['ezekiel']), ('Straight foot lock', ['footlock']), ('Knee bar', ['kneebar'])]
    out = L.LIBCSS + CSS + '''<section class="sub-hero">
  <p class="hero-eyebrow">Checked %s</p>
  <h1>Jiu-Jitsu Tournament Rules Compared</h1>
  <p class="body-text">The same submission can win your match at one tournament and get you disqualified at the next. Pick your age and belt to see what is legal for you at all %s, or open one organizer for its full chart.</p>
  <p class="body-text" style="font-size:17px;margin-bottom:0;">This is our summary in plain words, not the official rule books. Each page links to the real one.</p>
</section>
''' % (e(L.day(d, 'en')), n)
    out += FI.section(every, T) + sec('pick', 'Pick Your Tournament', others(every))
    out += sec('adults', 'Who May Use It: Adults', para('Age 18 and up. Some organizers give Masters a shorter list, so check the page of your event.') + table('Who may use five submissions, adults', [c for c, _ in A], [(r, [who(r, 'adults', k) for _, k in A]) for r in every]))
    out += sec('kids', 'Who May Use It: Kids and Teens', para('The list changes more for children than for anyone else.') + table('Who may use five submissions, kids and teens', [c for c, _ in K], [(r, [who(r, 'kids', k) for _, k in K]) for r in every]))
    out += sec('day', 'Brackets, Weigh Ins and Match Times', table('Brackets, weigh ins and match times', ['Brackets', 'On the scale', 'Weight allowance', 'Adult match'], [(r, r['facts']) for r in every]))
    out += sec('next', 'Find Your Next Event', para('See every date on the <a href="/%s">Florida Jiu-Jitsu tournament calendar</a>. First time with a child? Read the <a href="/florida-youth-jiu-jitsu-tournaments">guide for parents</a>. Want to prepare with us? Look at the <a href="/schedule">class schedule</a>.' % L.CAL))
    out += sources([x for r in every for x in r['sources'][:1]], L.day(d, 'en'))
    t, desc = 'Jiu-Jitsu Tournament Rules Compared by Belt and Age', 'Pick your age, belt and Gi or No Gi. See which submissions are legal at IBJJF, ADCC, UFC BJJ, NAGA, JJWL, FUJI BJJ, Grappling Industries and AGF.'
    url = L.SITE + '/' + HUB
    ld = [{'@context': 'https://schema.org', '@type': 'CollectionPage', 'url': url, 'name': t, 'description': desc, 'inLanguage': 'en', 'dateModified': max(r['checked'] for r in every), 'isPartOf': {'@id': L.SITE + '/#website'}, 'publisher': {'@id': L.SITE + '/#business'},
           'mainEntity': {'@type': 'ItemList', 'numberOfItems': len(every), 'itemListElement': [{'@type': 'ListItem', 'position': i + 1, 'name': r['title'], 'url': L.SITE + '/' + r['slug']} for i, r in enumerate(every)]}}]
    return dict(title=t, desc=desc, crumb='Tournament Rules', ld=ld, llms='Jiu-Jitsu tournament rules of %s organizers compared by belt and age, with a chart of every legal move for one age, belt and style' % n), out


def pages():
    """(address, meta, body) for every rules page. If any file has a problem: CHECK lines and body None, so the pages that are there stay."""
    every = data()
    if not every: return []
    T = tech(); bad = [b for r in every for b in problems(r, T)]; bad = bad or FI.problems(every, T)
    for b in bad: print('CHECK: RULES ' + b)
    if bad: return [(s, dict(), None) for s in [HUB] + [r['slug'] for r in every]]
    for r in every:
        if (L.NOW.date() - L.iso(r['checked'])).days > OLD: print('CHECK: RULES %s: last read on %s, read the official rules again' % (r['slug'], r['checked']))
    return [(HUB,) + hub(every, T)] + [(r['slug'],) + page(r, T, every) for r in every]


def link(org):
    """The rules page of an event's organizer, or None."""
    return next((r['slug'] for r in data() if org == r['org'] or org.startswith(r['org'] + ' ')), None)


def row():
    """(address, name) of every rules page that can be opened."""
    return [(r['slug'], r['name'].removesuffix(' Rules')) for r in data()]
