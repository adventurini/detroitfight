#!/usr/bin/env python3
"""The design of winterspringsjiujitsu.com: light gray page, white tiles, one semibold typeface, round buttons, our green.

Owner, January 1, 2027, 12:54 PM: "Can you copy the Apple aesthetic even more than it already is. Use the Apple fonts even. Just
where Apple uses blue, use our green." Ten minutes before, Sean through the owner: "Can you make the website like a gray tint
maybe? Light gray back ground. It just seems a little cluttered overall maybe". And the owner: "get rid of all the bullet points".
That replaced the magazine of the same morning (white page, black rules, very large narrow headings, square corners).

Green #7D9B76 from the brand standards fills buttons, with dark words on it. Green words use the darker #4E6B47: the brand green is
too faint for reading. Photos are black and white (owner, January 1, 2027, 10:47 AM). The README has the rest.

What this stage does, after the type (look.py) and the photos (pictures.py):
  colors   every color of the gym's style sheets becomes one of this site's, in the style blocks and in the tags
  parts    the long menu gets a "More" list on wide screens, a photo under a heading moves into the heading, a section of
           text gets its heading on the left and its words on the right, the links at the bottom of the page become rows
  sizes    a page heading gets a class for its length, so a short one fills the page and a long one still fits
  home     the home page is set by cover.py
  plain    lines that describe the page and the dots between words go (plain.py)
  sheet    modern.css goes at the end of the head of every page, and wins over what came before it
Words, links and page data stay as they are. The only new word is "More" ("Mais"), and a few on the home page (cover.py).
A second run changes nothing. To change the design, edit modern.css and run the build. CHECK: MODERN names a page that kept
a color of the gym's site.
"""
import datetime, os, re, shutil
import cover, pictures, plain
HERE = os.path.dirname(os.path.abspath(__file__)); LOGO = 'calasans-brazilian-jiu-jitsu-logo'
NAMES = {'--white': '--ink', '--light-grey': '--muted', '--grey': '--text', '--deep-black': '--paper', '--black': '--panel', '--green-dark': '--accent-deep', '--green': '--accent'}
HEX = {'#0a0a0a': 'var(--paper)', '#111': 'var(--panel)', '#141414': 'var(--panel)', '#1a1a1a': 'var(--panel)', '#fff': 'var(--ink)', '#ffffff': 'var(--ink)', '#d8d8d8': 'var(--text)',
       '#b5b5b5': 'var(--text)', '#b8b8b8': 'var(--text)', '#c4c4c4': 'var(--text)', '#999': 'var(--muted)', '#a3a3a3': 'var(--muted)', '#666': 'var(--muted)', '#555': 'var(--muted)', '#6b7a67': 'var(--line-strong)',
       '#2a2a2a': 'var(--field)', '#333': 'var(--line-strong)', '#222': 'var(--line)', '#7d9b76': 'var(--accent)', '#5a7a52': 'var(--accent-deep)', '#a3c49a': 'var(--accent-deep)', '#8faf88': 'var(--accent-deep)',
       '#24432b': 'var(--yes)', '#3a1f1f': 'var(--no)', '#4d3f17': 'var(--maybe)', '#f0c86e': 'var(--maybe-ink)', '#ffd9d4': 'var(--no-ink)', '#d98b7a': 'var(--no-ink)'}
DARK = re.compile(r'var\(--(?:white|black|deep-black|grey|light-grey|green|green-dark)\)')
GRAY = '#F5F5F7'      # the light gray of the page, the same as --paper in modern.css
NOTES = []


try:
    from zoneinfo import ZoneInfo; YEAR = str(datetime.datetime.now(ZoneInfo('America/New_York')).year)
except Exception: YEAR = str(datetime.datetime.now().year)


def light(css):
    """One style sheet or one style attribute, in the colors of this site. Every result differs from every source, so it can run twice."""
    css = re.sub(r'(?<![\w-])(%s)(?![\w-])' % '|'.join(NAMES), lambda m: NAMES[m[1]], css)
    css = re.sub(r'(--(?:ink|muted|text|paper|panel|accent-deep|accent))\s*:\s*#[0-9a-fA-F]{3,6}\s*;?', '', css)      # their values are in modern.css
    css = re.sub(r'rgba\(\s*255,\s*255,\s*255,', 'rgba(13,15,12,', css)
    css = re.sub(r'rgba\(\s*10,\s*10,\s*10,', 'rgba(254,254,254,', css)
    css = re.sub(r'#[0-9a-fA-F]{3,6}\b', lambda m: HEX.get(m[0].lower(), m[0]), css)
    css = re.sub(r'(border-(?:top|bottom|left|right)\s*:\s*)[12]px solid black', r'\1var(--rule)', css)      # the search tools name their colors in words: thin gray lines, like the rest
    css = re.sub(r'(border-(?:top|bottom|left|right)\s*:\s*[12]px solid )white', r'\1var(--paper)', css); css = re.sub(r'(\bborder\s*:\s*)2px solid black', r'\g<1>1px solid var(--line-strong)', css)
    css = re.sub(r'(\.lf-t thead th\{[^}]*?background:)white', r'\1var(--paper)', css)
    return re.sub(r'((?:background|border|outline|box-shadow)[\w-]*\s*:[^;{}"]*?)var\(--accent(?:-deep)?\)', r'\1var(--tatami)', css)      # text in the accent color is black, surfaces are green


MORE = ('/homeschool', '/claudio-calasans', '/private-lessons', '/the-gym')


def menu(s):
    """Seven links and the button on a wide screen. The other four sit under More, and on a phone they are in the list as before."""
    s = re.sub(r'(<a [^>]*class="nav-logo"[^>]*>\s*<img src="/images/%s)\.svg"' % LOGO, r'\1-black.svg"', s)
    if 'class="nav-free"' not in s and 'id="sticky-book"' not in s:      # the free class button stays in sight when the long menu is folded (the pages with the form do not need it)
        cta = re.search(r'<a href="([^"]+)" class="nav-cta">([^<]+)</a>', s)
        if cta: s = s.replace('<a href="tel:', '<a href="%s" class="nav-free">%s</a>\n<a href="tel:' % (cta[1], cta[2]), 1) if s.find('class="nav-contact"') < 0 else re.sub(r'(<a href="tel:[^"]*" class="nav-call")', lambda m: '<a href="%s" class="nav-free">%s</a>\n%s' % (cta[1], cta[2], m[1]), s, count=1)
    if 'class="nav-more"' in s: return s
    m = re.search(r'(?s)<ul class="nav-links" id="navLinks">.*?</ul>', s)
    if not m: return s
    ul, picked = m[0], []
    for h in MORE:
        li = re.search(r'<li>\s*<a href="(?:/pt)?%s"[^>]*>[^<]*</a>\s*</li>\n?' % re.escape(h), ul)
        if li: picked.append(li[0].strip()); ul = ul.replace(li[0], '', 1)
    if not picked: NOTES.append('MODERN: no links for the More list'); return s
    word = 'Mais' if 'lang="pt' in s[:400] else 'More'
    box = '<li class="nav-more"><button type="button" aria-expanded="false" aria-controls="navMore">%s</button><ul id="navMore">%s</ul></li>\n' % (word, ''.join(picked))
    at = ul.find('<!--library-->'); at = at if at > 0 else ul.rfind('<li>')
    s = s.replace(m[0], ul[:at] + box + ul[at:], 1)
    js = ("<script data-modern>(function(){var l=document.querySelector('.nav-more'),b=l&&l.querySelector('button');if(!b)return;"
          "function set(o){l.classList.toggle('open',o);b.setAttribute('aria-expanded',o)}"
          "b.addEventListener('click',function(e){e.stopPropagation();set(!l.classList.contains('open'))});"
          "document.addEventListener('click',function(e){if(!l.contains(e.target))set(false)});"
          "document.addEventListener('keydown',function(e){if(e.key==='Escape'&&l.classList.contains('open')){set(false);b.focus()}})})();</script>\n")
    return s.replace('</body>', js + '</body>', 1)


def heading(s):
    """The photo under a page heading moves into the heading, so a wide screen can show them side by side."""
    return re.sub(r'(?s)<section class="sub-hero([^"]*)"([^>]*)>(.*?)</section>\s*(<!--pic--><picture class="pic pic-band">.*?</picture><!--/pic-->)',
                  lambda m: '<section class="sub-hero%s has-pic"%s>\n<div class="sub-hero-words">%s</div>\n%s\n</section>' % (m[1], m[2], m[3], m[4]), s)


def beside(s):
    """A section that is only a label, a heading and words: heading on the left, words on the right."""
    def one(m):
        inner = m[2]
        if re.search(r'<(?:div|table|form|img|picture|iframe|details|section|figure|svg)\b', inner) or 'text-align: center' in m[1] or 'sec-head' in inner: return m[0]
        h = re.match(r'(?s)(\s*(?:<p class="section-tag"[^>]*>.*?</p>\s*)?<h2\b[^>]*>.*?</h2>)(.*)$', inner)
        if not h or len(re.findall(r'<h2\b', inner)) != 1 or not h[2].strip(): return m[0]
        return '%s<div class="sec-head">%s\n</div>\n<div class="sec-body">%s</div>\n</section>' % (re.sub(r'class="section\b', 'class="section two', m[1], count=1), h[1], h[2])
    return re.sub(r'(?s)(<section class="section(?: fade-in| stack)*"[^>]*>)(.*?)</section>', one, s)


def bottom(s):
    """The links at the foot of the page, in rows with air between them and no dots."""
    def rows(m):
        f = re.sub(r'\s*&nbsp;(?:·|&middot;)&nbsp;\s*', '\n', m[0])
        if 'foot-crest' not in f: f = f.replace('<div class="footer-inner">', '<div class="footer-inner">\n<img class="foot-crest" src="/images/%s-black.svg" alt="" width="254" height="141" loading="lazy">' % LOGO, 1)
        return f
    return re.sub(r'(?s)<footer class="footer">.*?</footer>', rows, s)


def home(s):
    s = re.sub(r'(?s)(<h2(?: class="card-title"| style="[^"]*")>)([^<]*)<br>([^<]*</h2>)', r'\1\2 \3', s)      # the line breaks were made for narrow black cards
    for find, name in (('class="programs-grid', 'home-programs'), ('class="about-grid', 'home-story'), ('id="proof-heading', 'home-room'), ('class="coach-teaser-grid', 'home-coaches'), ('class="hours-grid', 'home-hours'), ('class="price-card', 'home-price'), ('class="faq-section', 'home-faq')):
        at = s.find(find, s.find('<main'))
        if at < 0: NOTES.append('MODERN home: no %s' % name); continue
        i = s.rfind('<section ', 0, at); j = s.find('>', i); tag = s[i:j]
        if name in tag: continue
        tag2 = tag.replace('class="', 'class="%s ' % name, 1) if 'class="' in tag else tag + ' class="%s"' % name
        s = s[:i] + tag2 + s[j:]
    return s


def sizes(s):
    """The class of a page heading says how long it is: t1 short, t2 a line or two, t3 a sentence."""
    def one(m):
        if re.search(r'class="[^"]*\bt[123]\b', m[1]): return m[0]
        words = ' '.join(re.sub(r'<[^>]+>', '', m[2]).split()); n, long = len(words), max(map(len, re.split(r'[ ]', words)))
        k = 't1' if n <= 20 and long <= 11 else 't2' if n <= 44 and long <= 13 else 't3'
        return ('<h1 class="%s %s"%s>' % (re.search(r'class="([^"]*)"', m[1])[1], k, re.sub(r'\s*class="[^"]*"', '', m[1])) if 'class="' in m[1] else '<h1 class="%s"%s>' % (k, m[1])) + m[2] + '</h1>'
    at = s.find('<main')
    return s if at < 0 else s[:at] + re.sub(r'(?s)<h1((?:\s[^>]*)?)>(.*?)</h1>', one, s[at:])


def unbroken(s):
    """Jiu-Jitsu never breaks at its hyphen in a big heading."""
    def one(m):
        if 'nowrap' in m[2] or 'class="nb"' in m[2]: return m[0]
        return m[1] + ''.join(t if t.startswith('<') else re.sub(r'Jiu-Jitsu', '<span class="nb">Jiu-Jitsu</span>', t) for t in re.split(r'(<[^>]+>)', m[2])) + m[3]
    at = s.find('<main')
    return s if at < 0 else s[:at] + re.sub(r'(?s)(<h[12]\b[^>]*>)(.*?)(</h[12]>)', one, s[at:])


def page(name, s, sheet):
    s = re.sub(r'(?s)(<style(?![^>]*data-modern)[^>]*>)(.*?)(</style>)', lambda m: m[1] + light(m[2]) + m[3], s)
    s = re.sub(r'\bstyle="([^"]*)"', lambda m: 'style="%s"' % light(m[1]), s)
    s = re.sub(r'<meta name="theme-color" content="#[0-9A-Fa-f]{6}">', '<meta name="theme-color" content="%s">' % GRAY, s)
    s = unbroken(bottom(beside(heading(menu(s)))))
    if name in ('index.html', 'pt/index.html'): s = cover.home(home(s), 'pt' if name.startswith('pt') else 'en', pictures.pic)
    else:
        s = sizes(s)
        if 'class="face"' not in s: s = cover.back(s, cover.T['pt' if name.startswith('pt/') else 'en'], need=False)
    s = plain.page(name, s)
    s = re.sub(r'(&copy; )20\d\d(?= Detroit Fight LLC)', lambda m: m[1] + YEAR, s)          # the year in the footer moves by itself with the first build of a year
    s = re.sub(r'(?s)<style data-modern>.*?</style>\n?', '', s)
    if DARK.search(s): NOTES.append('MODERN %s: kept a dark color' % name)
    return s.replace('</head>', '<style data-modern>\n' + sheet + '</style>\n</head>', 1)


def site(root):
    NOTES.clear(); cover.NOTES.clear(); plain.NOTES.clear(); sheet = re.sub(r'(?s)/\*.*?\*/\s*', '', open(os.path.join(HERE, 'modern.css'), encoding='utf-8').read())
    for d, dirs, fs in os.walk(root):
        dirs[:] = [x for x in dirs if x not in ('.git', '.github', 'sync', 'images', 'fonts', 'favicon', 'api', 'calendar')]
        for f in fs:
            if not f.endswith('.html') or f.startswith('google'): continue
            p = os.path.join(d, f); name = os.path.relpath(p, root).replace(os.sep, '/'); s = open(p, encoding='utf-8').read(); new = page(name, s, sheet)
            if new != s: open(p, 'w', encoding='utf-8', newline='').write(new)
    logo = os.path.join(root, 'images', LOGO)
    if os.path.exists(logo + '.svg'): open(logo + '-black.svg', 'w', encoding='utf-8').write(open(logo + '.svg', encoding='utf-8').read().replace('"#fff"', '"#000"'))
    table = os.path.join(root, 'competition-team.html')
    if os.path.exists(table): cover.check(open(table, encoding='utf-8').read())
    return NOTES + cover.NOTES + plain.NOTES
