#!/usr/bin/env python3
"""Builds winterspringsjiujitsu.com: stage one copies detroitfight.com, stage two (sync/calasans.py) turns the copy
into the Calasans Brazilian Jiu Jitsu site, and stage three (sync/jiujitsu.py, called by stage two) makes it Jiu-Jitsu
only. Stages two and three run by themselves at the end; --copy-only stops before them.

Run from the root of the winter-springs-site branch:
    git fetch origin && python3 sync/sync.py            copy the live site (origin/main)
    python3 sync/sync.py origin/jan-4-class-times       copy another branch
    python3 sync/sync.py --launch                       same, and stop forwarding the address to detroitfight.com
    python3 sync/sync.py --launch --hidden              live, but every page tells search engines not to list it

Owner, December 30, 2026: the copy mark of December 29 is off. This is the site of Calasans Brazilian Jiu Jitsu and
every page names itself as the original (canonical and language links). Do not point them back to detroitfight.com.
--original is still accepted and no longer changes anything, because stage two writes these links.

Every file at the root is written by this script. Change detroitfight.com first, then run it again.
What differs from detroitfight.com: the address, no boxing page (its links go to detroitfight.com/boxing),
leads say which site they came from, the trial forms send nothing on a preview address, and the wording
in sync/rewrites.json. That file lists, per page, the sentence on detroitfight.com and the sentence used here.
If a sentence changes on detroitfight.com its rewrite stops matching: the page then shows the new
detroitfight.com sentence and the script prints it, so a changed fact is never hidden by old wording.
"""
import io, json, os, re, shutil, subprocess, sys, tarfile
OLD, NEW = 'detroitfight.com', 'winterspringsjiujitsu.com'
LAUNCH_DATE = '2026-12-25'
REWORDED_DATE = '2026-12-26'  # last change to sync/rewrites.json, shown in the sitemap for the pages it covers
ROOT = os.path.dirname(os.path.dirname(os.path.abspath(__file__)))
KEEP = {'.git', '.github', 'sync', 'README.md', '.vercelignore'}
SKIP = ('.github/', 'CLAUDE.md', '.dev-server.ps1', '.gitignore', '.vercelignore', 'boxing.html', 'pt/boxing.html')
PROTECT = '--original' not in sys.argv
GUARD = ("<script>\n// On a preview address the forms send nothing.\n"
  "if(!/(^|\\.)winterspringsjiujitsu\\.com$/.test(location.hostname))document.addEventListener('submit',function(e){"
  "e.preventDefault();e.stopImmediatePropagation();alert('Preview only. Nothing was sent.');},true);\n</script>\n")

REWRITES = json.load(open(os.path.join(ROOT, 'sync', 'rewrites.json'), encoding='utf-8'))
# detroitfight.com says its Jiu-Jitsu is available through a partnership with this academy (December 31, 2026). Those
# passages go back to the older wording before anything else runs: see sync/tools/partner.py.
_p = os.path.join(ROOT, 'sync', 'partner.json'); PARTNER = json.load(open(_p, encoding='utf-8')) if os.path.exists(_p) else {}

# detroitfight.com leads with boxing and Muay Thai since January 1, 2027 (owner). Its home and kids pages go back to the
# Jiu-Jitsu first order and wording this site is built from. Runs before PARTNER; same file format, same tool.
_l = os.path.join(ROOT, 'sync', 'lead.json'); LEAD = json.load(open(_l, encoding='utf-8')) if os.path.exists(_l) else {}

def unpartner(name, s):
    for new, old in LEAD.get(name, []): s = s.replace(new, old, 1)
    # links that detroitfight.com sends here (tournament calendar, Enkashi, visitors) sit between these marks
    s = re.sub(r'(?s)[ \t]*<!--partner-->.*?<!--/partner-->\n?', '', s)
    for new, old in PARTNER.get(name, []): s = s.replace(new, old, 1)
    return s

MISSED = []

def reword(name, s):
    # longest first, and each result is parked so no rewrite can touch another one's output
    done = []
    for old, new, *note in sorted(REWRITES.get(name, []), key=lambda r: -len(r[0])):
        if old not in s:
            if not note: MISSED.append((name, old))  # a note marks text that only exists before or after January 2
            continue
        s = s.replace(old, '\x00%d\x00' % len(done)); done.append(new)
    return re.sub('\x00(\\d+)\x00', lambda m: done[int(m[1])], s)

def text(name, s):
    # the address, never the email domain
    s = re.sub(r'(?<![@\w])((?:www\.)?)' + re.escape(OLD), lambda m: m[1] + NEW, s)
    s = s.replace('(^|\\.)detroitfight\\.com$', '(^|\\.)winterspringsjiujitsu\\.com$')
    if not name.endswith('.html'): return s
    # the boxing page stays on detroitfight.com
    s = re.sub(r'[ \t]*<li><a href="/(?:pt/)?boxing">(?:Boxing|Boxe)</a></li>\n', '', s)
    s = re.sub(r'href="(?:https://' + re.escape(NEW) + r')?(/(?:pt/)?boxing)"', r'href="https://' + OLD + r'\1"', s)
    s = re.sub(r'"https://' + re.escape(NEW) + r'(/(?:pt/)?boxing)"', r'"https://' + OLD + r'\1"', s)
    # leads show which site they came from
    s = s.replace('landing_page:location.pathname', "landing_page:'" + NEW + "'+location.pathname")
    s = s.replace('landing_page: window.location.pathname', "landing_page: '" + NEW + "' + window.location.pathname")
    # tie both addresses to one business
    def ld(m):
        d = json.loads(m[2]); hit = []
        def walk(x):
            if isinstance(x, list): [walk(y) for y in x]
            elif isinstance(x, dict):
                if x.get('@type') == 'SportsActivityLocation' and isinstance(x.get('sameAs'), list):
                    x['sameAs'].insert(0, 'https://' + OLD + '/'); hit.append(1)
                [walk(y) for y in x.values()]
        walk(d)
        return m[1] + json.dumps(d, ensure_ascii=False, separators=(',', ':')) + m[3] if hit else m[0]
    s = re.sub(r'(?s)(<script type="application/ld\+json">)(.*?)(</script>)', ld, s)
    if PROTECT:
        s = re.sub(r'(<link rel="(?:canonical|alternate)"[^>]*href="https://)' + re.escape(NEW), lambda m: m[1] + OLD, s)
    if re.search(r'<form[^>]*id="dfc-booking-form"', s): s = s.replace('</head>', GUARD + '</head>', 1)
    return s

def main():
    args = [a for a in sys.argv[1:] if not a.startswith('--')]; launch = '--launch' in sys.argv
    ref = args[0] if args else 'origin/main'
    tar = tarfile.open(fileobj=io.BytesIO(subprocess.check_output(['git', 'archive', ref], cwd=ROOT)))
    for e in os.listdir(ROOT):
        if e not in KEEP:
            p = os.path.join(ROOT, e); shutil.rmtree(p) if os.path.isdir(p) else os.remove(p)
    n = 0
    for m in tar.getmembers():
        if not m.isfile() or m.name.startswith(SKIP): continue
        b = tar.extractfile(m).read(); p = os.path.join(ROOT, m.name); os.makedirs(os.path.dirname(p), exist_ok=True)
        if m.name.endswith(('.html', '.js', '.txt', '.xml', '.webmanifest')): b = reword(m.name, text(m.name, unpartner(m.name, b.decode('utf-8')))).encode('utf-8')
        open(p, 'wb').write(b); n += m.name.endswith('.html')
    # sitemap: no boxing entries, launch date on every page
    p = os.path.join(ROOT, 'sitemap.xml'); s = open(p).read()
    s = re.sub(r'(?s)\s*<url>(?:(?!</url>).)*?<loc>[^<]*/boxing</loc>.*?</url>', '', s)
    s = re.sub(r'<lastmod>[^<]*</lastmod>', lambda k: '<lastmod>' + max(LAUNCH_DATE, k[0][9:19]) + '</lastmod>', s)
    for page in REWRITES:
        u = 'https://' + NEW + '/' + re.sub(r'(^index)?\.html$', '', page)
        s = re.sub('(<loc>' + re.escape(u) + r'</loc>(?:(?!</url>).)*?<lastmod>)([\d-]{10})', lambda k: k[1] + max(REWORDED_DATE, k[2]), s, flags=re.S)
    open(p, 'w').write(s)
    # llms.txt: the boxing page address
    p = os.path.join(ROOT, 'llms.txt'); s = open(p).read()
    s = re.sub(re.escape(NEW) + r'(/(?:pt/)?boxing)\b', OLD + r'\1', s); open(p, 'w').write(s)
    # redirects
    v = json.loads(tar.extractfile('vercel.json').read())
    red = v['redirects']; assert red[0]['has'][0]['value'] == 'www.' + OLD
    red[0]['has'][0]['value'] = 'www.' + NEW; red[0]['destination'] = 'https://' + NEW + '/:path*'
    extra = [{'source': '/boxing', 'destination': f'https://{OLD}/boxing', 'permanent': False},
             {'source': '/pt/boxing', 'destination': f'https://{OLD}/pt/boxing', 'permanent': False}]
    if '--hidden' in sys.argv:
        v['headers'].insert(0, {'source': '/(.*)', 'has': [{'type': 'host', 'value': NEW}], 'headers': [{'key': 'X-Robots-Tag', 'value': 'noindex'}]})
    hold = [] if launch else [{'source': '/((?!site\\.webmanifest$).*)', 'has': [{'type': 'host', 'value': NEW}],
                               'destination': f'https://{OLD}/jiu-jitsu', 'permanent': False}]
    v['redirects'] = red[:1] + hold + extra + red[1:]
    json.dump(v, open(os.path.join(ROOT, 'vercel.json'), 'w'), indent=2, ensure_ascii=False)
    for page, old in MISSED: print('NO MATCH in', page + ':', old[:150])
    print(n, 'pages copied from', ref, '| address', 'LIVE' if launch else 'still forwards to ' + OLD + '/jiu-jitsu')
    # stage two: the copy becomes the Calasans Brazilian Jiu Jitsu site (sync/calasans.py). --copy-only stops before it.
    if '--copy-only' not in sys.argv:
        sys.dont_write_bytecode = True; sys.path.insert(0, os.path.join(ROOT, 'sync')); import calasans; calasans.build(ROOT)
        # stage six: the tournament calendar, the Enkashi guide and the other resource pages (sync/library.py)
        import library; library.build()
main()
