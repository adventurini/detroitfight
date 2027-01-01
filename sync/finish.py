#!/usr/bin/env python3
"""Fifth and last stage of the build: what search engines read besides the wording.

Owner, December 31, 2026: "evaluate Calasans for SEO and don't stop until it has a near perfect setup". The wording
stays in sync/words. This file only touches markup, files and server settings, so it can be read top to bottom:

  brand      The name is Calasans Brazilian Jiu Jitsu, without a hyphen. detroitfight.com writes its program name with
             one, and ten pages carried that spelling.
  head       Every page that may be listed lets Google show a large picture. The four legal pages get the share tags,
             the page data and a full description, like every other page.
  home       The home page tells Google the name of the site (WebSite data), and the business data names the free class
             and the IBJJF.
  headings   A page never jumps from its title (h1) to an h3.
  photos     Phones get a 720 size (sync/tools/photos.py makes it), and the photo at the top of a page loads at once.
  access     Text and buttons on two pages were too faint to pass the contrast rule, and the booking bar has a name.
  dates      A guide shows the day its wording last changed (GUIDES_DATE). sitemap.xml gives a page a new date only when
             the page changed, so the date means something.
  files      A picture that no page uses is not on the site.
  settings   vercel.json: pictures stay in the browser for a year (a changed photo needs a new file name), and the
             pages that are gone for good forward for good.
CHECK lines come out with the ones of the other stages.
"""
import json, os, re, subprocess

SITE = 'https://winterspringsjiujitsu.com'
BRAND = 'Calasans Brazilian Jiu Jitsu'
GUIDES_DATE = '2026-12-30'                         # the day the guides last got new wording. Change it when they do.
CACHE = 'public, max-age=31536000'                 # no "immutable", so a reload still asks for a newer file
NEW_WIDTH = 720
FIRST_PHOTO = ('coaches', 'private-lessons', 'claudio-calasans')    # pages that open with a photo of a person
KEEP_FILES = {'/images/og-image.jpg', '/images/calasans-brazilian-jiu-jitsu-logo.png', '/images/calasans-brazilian-jiu-jitsu-logo.svg'}
LEGAL = {
    'privacy-policy': {'en': 'Privacy Policy of Calasans Brazilian Jiu Jitsu, Winter Springs, FL: what information we collect, how we use and share it, text messages and your choices.',
                       'pt': 'Política de Privacidade da Calasans Brazilian Jiu Jitsu em Winter Springs, FL: que dados coletamos, como usamos e compartilhamos, SMS e suas escolhas.'},
    'terms': {'en': 'Terms and Conditions of Calasans Brazilian Jiu Jitsu, Winter Springs, FL: membership, billing, how to cancel, assumption of risk, conduct and minors.',
              'pt': 'Termos e Condições da Calasans Brazilian Jiu Jitsu em Winter Springs, FL: planos, cobrança, cancelamento, riscos do treino, conduta e menores de idade.'}}
FREE = {'en': ('Free trial class', 'One free Jiu-Jitsu class, Gi, No Gi or kids.'), 'pt': ('Aula experimental gratuita', 'Uma aula grátis de Jiu-Jitsu, com kimono, sem kimono ou infantil.')}
NOTES = []


def dump(x): return json.dumps(x, ensure_ascii=False, separators=(',', ':'))


def brand(s):
    s = s.replace('Calasans Brazilian <span style="white-space: nowrap;">Jiu-Jitsu</span>', 'Calasans Brazilian <span style="white-space: nowrap;">Jiu Jitsu</span>')
    return s.replace('Calasans Brazilian Jiu-Jitsu', BRAND)


def head(name, s, lang):
    s = s.replace('<meta name="robots" content="index, follow">', '<meta name="robots" content="index, follow, max-image-preview:large">')
    page = name[3:-5] if lang == 'pt' else name[:-5]
    if page not in LEGAL: return s
    url = SITE + ('/pt/' if lang == 'pt' else '/') + page; desc = LEGAL[page][lang]
    title = re.search(r'<title>(.*?)</title>', s)[1]
    if len(desc) > 155: NOTES.append('FINISH %s: the description is %d characters' % (name, len(desc)))
    s, n = re.subn(r'(<meta name="description" content=")[^"]*"', lambda m: m[1] + desc + '"', s, count=1)
    tags = [('property', 'og:type', 'website'), ('property', 'og:url', url), ('property', 'og:title', title), ('property', 'og:description', desc),
            ('property', 'og:image', SITE + '/images/og-image.jpg'), ('property', 'og:image:width', '1200'), ('property', 'og:image:height', '630'),
            ('property', 'og:image:alt', BRAND + (' em Winter Springs, FL' if lang == 'pt' else ' in Winter Springs, FL')), ('property', 'og:site_name', BRAND),
            ('property', 'og:locale', 'pt_BR' if lang == 'pt' else 'en_US'), ('name', 'twitter:card', 'summary_large_image'),
            ('name', 'twitter:title', title), ('name', 'twitter:description', desc), ('name', 'twitter:image', SITE + '/images/og-image.jpg')]
    label = title.split(' | ')[0].replace('&amp;', '&')
    data = [{'@context': 'https://schema.org', '@type': 'WebPage', 'url': url, 'name': title.replace('&amp;', '&'), 'description': desc,
             'inLanguage': 'pt-BR' if lang == 'pt' else 'en', 'isPartOf': {'@id': SITE + '/#website'}, 'about': {'@id': SITE + '/#business'}},
            {'@context': 'https://schema.org', '@type': 'BreadcrumbList', 'itemListElement': [
                {'@type': 'ListItem', 'position': 1, 'name': 'Início' if lang == 'pt' else 'Home', 'item': SITE + ('/pt' if lang == 'pt' else '/')},
                {'@type': 'ListItem', 'position': 2, 'name': label, 'item': url}]}]
    if 'og:title' in s: NOTES.append('FINISH %s has share tags of its own now: drop them here or there' % name); return s
    block = ''.join('<meta %s="%s" content="%s">\n' % t for t in tags) + ''.join('<script type="application/ld+json">%s</script>\n' % dump(x) for x in data)
    at = re.search(r'<link rel="alternate" hreflang="x-default"[^>]*>\n', s)
    if not n or not at: NOTES.append('FINISH %s: no place for the share tags' % name); return s
    return s[:at.end()] + block + s[at.end():]


def home(name, s, lang):
    if name not in ('index.html', 'pt/index.html'): return s
    done = []
    def one(m):
        d = json.loads(m[2])
        if d.get('@type') != 'SportsActivityLocation': return m[0]
        offer = d.get('makesOffer') or []; offer = offer if isinstance(offer, list) else [offer]
        free = {'@type': 'Offer', 'name': FREE[lang][0], 'description': FREE[lang][1], 'price': '0', 'priceCurrency': 'USD', 'url': SITE + ('/pt/free-trial' if lang == 'pt' else '/free-trial')}
        d['makesOffer'] = [free] + offer
        d['memberOf'] = {'@type': 'SportsOrganization', 'name': 'International Brazilian Jiu-Jitsu Federation', 'alternateName': 'IBJJF', 'url': 'https://ibjjf.com/'}
        done.append(1)
        out = m[1] + dump(d) + m[3]
        if lang == 'en':
            out += '\n<script type="application/ld+json">' + dump({'@context': 'https://schema.org', '@type': 'WebSite', '@id': SITE + '/#website', 'url': SITE + '/', 'name': BRAND,
                    'alternateName': ['Calasans BJJ', 'Calasans Jiu Jitsu'], 'inLanguage': ['en', 'pt-BR'], 'publisher': {'@id': SITE + '/#business'}}) + '</script>'
        return out
    s = re.sub(r'(?s)(<script type="application/ld\+json">)(.*?)(</script>)', one, s)
    if len(done) != 1: NOTES.append('FINISH %s: the business data was found %d times' % (name, len(done)))
    return s


def headings(name, s):
    """An h3 that comes before the first h2 becomes an h2. It keeps its class, so it looks the same."""
    first = s.find('<h2'); first = len(s) if first < 0 else first; start = s.find('<h1')
    if start < 0: return s
    top = s[start:first]
    if '<h3' not in top: return s
    top = re.sub(r'<h3((?:\s[^>]*)?)>', lambda m: '<h2%s>' % m[1], top).replace('</h3>', '</h2>')
    return s[:start] + top + s[first:]


def photos(name, s, root, lang):
    def srcset(m):
        items = [x.strip().split() for x in m[2].split(',')]; have = {int(w[:-1]): p for p, w in items}
        stem = re.sub(r'-\d+\.webp$', '', items[0][0]); extra = '%s-%d.webp' % (stem, NEW_WIDTH)
        if NEW_WIDTH not in have and max(have) > NEW_WIDTH and os.path.exists(root + extra): have[NEW_WIDTH] = extra
        return m[1] + ', '.join('%s %dw' % (have[w], w) for w in sorted(have)) + m[3]
    s = re.sub(r'(srcset=")([^"]+\.webp \d+w[^"]*)(")', srcset, s)
    page = name[3:-5] if lang == 'pt' else name[:-5]
    if page in FIRST_PHOTO:
        at = s.find('<main'); m = re.compile(r'<img\b[^>]*>').search(s, at)
        if not m: NOTES.append('FINISH %s: no photo at the top' % name); return s
        tag = re.sub(r'\s(?:loading|decoding|fetchpriority)="[^"]*"', '', m[0])
        s = s[:m.start()] + tag.replace('<img', '<img fetchpriority="high"', 1) + s[m.end():]
    return s


def data(name, s, lang):
    """Small repairs in the page data: the guides' date, a place of birth that is a place, no field a type does not have."""
    def one(m):
        d = json.loads(m[2]); hit = []
        def walk(x):
            if isinstance(x, list): [walk(y) for y in x]
            elif isinstance(x, dict):
                if x.get('@type') == 'Article' and x.get('dateModified', '') < GUIDES_DATE: x['dateModified'] = GUIDES_DATE; hit.append(1)
                if x.get('@type') == 'Article' and 'inLanguage' not in x: x['inLanguage'] = 'pt-BR' if lang == 'pt' else 'en'; hit.append(1)
                if x.get('@type') == 'Service' and 'inLanguage' in x: del x['inLanguage']; hit.append(1)      # a service has no such field
                if isinstance(x.get('birthPlace'), str): x['birthPlace'] = {'@type': 'Place', 'name': x['birthPlace']}; hit.append(1)
                [walk(y) for y in x.values()]
        walk(d)
        return m[1] + dump(d) + m[3] if hit else m[0]
    return re.sub(r'(?s)(<script type="application/ld\+json">)(.*?)(</script>)', one, s)


def access(name, s, lang):
    s = re.sub(r'(<div class="sticky-book")(?! role)', lambda m: m[1] + ' role="region" aria-label="%s"' % ('Aula grátis' if lang == 'pt' else 'Book a free class'), s)
    if name == 'go/jiu-jitsu.html':
        s, n = re.subn(r'(\.dfc-notice\s*\{[^}]*?color:\s*)#555(?:555)?\b', r'\1#B8B8B8', s)
        if not n: NOTES.append('FINISH %s: the faint note text is not there any more' % name)
    if name == 'thank-you.html':
        s, n = re.subn(r'(\.cta-btn\{[^}]*?;color:)#fff\b', r'\1#0A0A0A', s)
        s = s.replace('.cta-btn:hover{background:#5a7a52', '.cta-btn:hover{background:#a3c49a', 1).replace('<div class="location-bar">', '<div class="location-bar" role="region" aria-label="Address">', 1)
        if not n: NOTES.append('FINISH %s: the button color is not there any more' % name)
    return s


def git(root, *a):
    r = subprocess.run(['git', *a], cwd=root, capture_output=True); return r.stdout if r.returncode == 0 else None


def sitemap(root, today):
    """A page keeps the date it had in the last commit unless the page itself changed."""
    p = os.path.join(root, 'sitemap.xml'); s = open(p, encoding='utf-8').read(); old = (git(root, 'show', 'HEAD:sitemap.xml') or b'').decode('utf-8')
    was = dict(re.findall(r'<loc>([^<]+)</loc>\s*<lastmod>([^<]+)</lastmod>', old))
    def one(m):
        path = m[2][len(SITE):].strip('/'); f = {'': 'index.html', 'pt': 'pt/index.html'}.get(path, path + '.html')
        same = git(root, 'show', 'HEAD:' + f) == open(os.path.join(root, f), 'rb').read()
        return m[1] + m[2] + m[3] + (was[m[2]] if same and m[2] in was else today) + m[5]
    s = re.sub(r'(<loc>)([^<]+)(</loc>\s*<lastmod>)([^<]+)(</lastmod>)', one, s); open(p, 'w', encoding='utf-8').write(s)


def files(root):
    """Pictures and stray files that nothing on the site names are taken off it."""
    text = ''; gone = []
    for d, dirs, fs in os.walk(root):
        dirs[:] = [x for x in dirs if x not in ('.git', '.github', 'sync')]
        for f in fs:
            if f.endswith(('.html', '.txt', '.json', '.xml', '.webmanifest', '.js', '.svg')): text += open(os.path.join(d, f), encoding='utf-8', errors='ignore').read()
    for d, _, fs in os.walk(os.path.join(root, 'images'), topdown=False):
        for f in fs:
            p = os.path.join(d, f); u = p[len(root):].replace(os.sep, '/')
            if u not in text and u not in KEEP_FILES: os.remove(p); gone.append(u)
        if not os.listdir(d): os.rmdir(d)
    return gone


def settings(root, removed):
    p = os.path.join(root, 'vercel.json'); v = json.load(open(p, encoding='utf-8'))
    if not any(h['source'] == '/images/(.*)' for h in v['headers']):
        v['headers'].append({'source': '/images/(.*)', 'headers': [{'key': 'Cache-Control', 'value': CACHE}]})
    gone = {'/' + pre + x for x in list(removed) + ['boxing'] for pre in ('', 'pt/')}
    for r in v['redirects']:
        if r['source'] in gone: r['permanent'] = True
    json.dump(v, open(p, 'w', encoding='utf-8'), indent=2, ensure_ascii=False)


def site(root, removed, today):
    """The whole site, after every other stage. `removed` are the pages that are gone for good."""
    NOTES.clear(); root = os.path.abspath(root)
    for d, dirs, fs in os.walk(root):
        dirs[:] = [x for x in dirs if x not in ('.git', '.github', 'sync', 'images', 'fonts', 'favicon', 'api')]
        for f in sorted(fs):
            if not f.endswith('.html') or f.startswith('google'): continue
            p = os.path.join(d, f); name = os.path.relpath(p, root).replace(os.sep, '/'); lang = 'pt' if name.startswith('pt/') else 'en'
            s = access(name, brand(open(p, encoding='utf-8').read()), lang)
            s = data(name, home(name, head(name, headings(name, photos(name, s, root, lang)), lang), lang), lang)
            open(p, 'w', encoding='utf-8').write(s)
    p = os.path.join(root, 'llms.txt'); s = brand(open(p, encoding='utf-8').read()); open(p, 'w', encoding='utf-8').write(s)
    import look, pictures; NOTES.extend(look.site(root))      # the typeface and the top of the home page (sync/look.py)
    NOTES.extend(pictures.site(root))                         # the photos of this site (sync/pictures.py)
    import modern; NOTES.extend(modern.site(root))            # the design: colors, layout, menu (sync/modern.py)
    gone = files(root); settings(root, removed); sitemap(root, today)
    if gone: print(len(gone), 'pictures and files that no page uses were left out')
    return NOTES
