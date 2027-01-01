#!/usr/bin/env python3
"""The look of winterspringsjiujitsu.com: its own typeface and the top of the home page.

Owner, December 31, 2026: "C it is". C was the third of four font sets he was shown: Archivo for everything, headings
in normal letters and not in capitals. Until then this site wore the type of detroitfight.com (Bebas Neue and Barlow
Condensed). In the same change the photo at the top of the home page became bright, with the headline beside or under
it, so Sean's face shows.

How it works. The pages arrive with the gym's style sheets. This stage reads every <style> block once, changes what
concerns type, and marks the block with data-look, so a second run leaves it alone. It runs twice in a build: in
sync/finish.py for the copied pages and at the end of sync/library.py for the resource pages. A new page needs nothing
special: write its CSS with var(--font-heading) and var(--font-body) in the gym's sizes, and it is converted here.

  Archivo        text, buttons and small labels       fonts/archivo-text.woff2     weights 400 to 700
  Archivo Head   headings                             fonts/archivo-head.woff2     a little wider, bold
  Archivo Thin   big tables only (rules, results)     fonts/archivo-narrow.woff2   loads only on pages that have one
The three files were cut from Archivo (SIL Open Font License) by sync/tools/fonts.py.
CHECK: LOOK means a page still names one of the old fonts.
"""
import os, re

ARIAL = "src: local('Arial'), local('Liberation Sans'), local('Arimo'), local('Roboto'), local('Helvetica')"
ARIALB = "src: local('Arial Bold'), local('Liberation Sans Bold'), local('Arimo Bold'), local('Roboto Bold'), local('Helvetica Bold')"
face = lambda n, f, w: "@font-face { font-family: '%s'; font-style: normal; font-weight: %s; font-display: swap; src: url('/fonts/%s.woff2') format('woff2'); }" % (n, w, f)
spare = lambda n, src, adj: "@font-face { font-family: '%s'; font-weight: 400 900; %s; size-adjust: %.1f%%; ascent-override: %.1f%%; descent-override: %.1f%%; line-gap-override: 0%%; }" % (n, src, adj, 87.8 / adj * 100, 21.0 / adj * 100)
# The spare faces have the widths and the line heights of Archivo, so nothing jumps when the font arrives.
FACES = '\n'.join([face('Archivo', 'archivo-text', '400 700'), face('Archivo Head', 'archivo-head', '400 900'), face('Archivo Thin', 'archivo-narrow', '400 700'),
                   spare('Archivo Spare', ARIAL, 102.3), spare('Archivo Head Spare', ARIALB, 107.3)])
HEAD, BODY = "'Archivo Head', 'Archivo Head Spare', sans-serif", "'Archivo', 'Archivo Spare', sans-serif"
TABLE = "'Archivo Thin', 'Arial Narrow', 'Archivo Spare', sans-serif"
OLD = re.compile(r"Bebas|Barlow")

# what a selector is for. The first match wins; anything else is reading text
LABEL = re.compile(r'section-tag|hero-eyebrow|card-tag|discipline-tag|pl-coach-role|card-ribbon|featured::before|dfc-sub|dfc-label|pl-chips|hours-item (?:h[34]|\.as-h)')
BUTTON = re.compile(r'\.btn|dfc-btn|nav-call|nav-text|sticky-book|home-video-btn|camp-box button|cta-btn|coach-bio summary|nav-links|nav-cta|nav-contact')
NUMBER = re.compile(r'plan-price|price-amount|rate-price|steps li::before')
TITLE = re.compile(r'(?:^|[\s>+~,])h[1-4]\b|\.as-h[34]|card-title|price-title|credential-title|coach-name|form-heading|facts strong|caption|page-title|section-title|gym-name|header-logo|location-bar \.name')
ASK = re.compile(r'faq-question(?!::after)')
COLUMN = re.compile(r'(?:results|week)-table th|class-times span')
DENSE = re.compile(r'^\.(?:results-table|week-table|rl-c,\.rl-k,\.rl-2|dg|lib-t)$')
FIELD = re.compile(r'input|select|textarea')
TEXT = {22: 18, 21: 18, 20: 17.5, 19: 17, 18: 16.5, 17: 16, 16: 15.5}      # Archivo is wider and taller than Barlow Condensed at the same size
num = lambda x: ('%.2f' % x).rstrip('0').rstrip('.')


SMALL = '''
@media (max-width: 480px) { main .results-table th, main .results-table td, main .week-table th, main .week-table td { font-size: 14px; padding-left: 5px; padding-right: 5px; } main .results-table th, main .week-table th { font-size: 13px; } }
@media (max-width: 374px) { main a[href^="sms:"], main a[href^="tel:"] { white-space: normal !important; } main .results-table td, main .week-table td { font-size: 13px; } }
'''      # on a phone every class of the schedule stays on one line, and the longest links fit the smallest screens


def scaled(value, k): return re.sub(r'(\d*\.?\d+)(px|vw|rem)', lambda m: num(float(m[1]) * k) + m[2], value)


def text_size(v, sel):
    m = re.fullmatch(r'(\d+)px(\s*!important)?', v)
    if not m: return v
    n = TEXT.get(int(m[1]), int(m[1])); n = max(n, 16) if FIELD.search(sel) else n      # an iPhone zooms in on a field under 16
    return num(n) + 'px' + (m[2] or '')


def rule(sel, body):
    """One CSS rule in the gym's type becomes one in Archivo."""
    flat = ' '.join(re.sub(r'(?s)/\*.*?\*/', '', sel).split())
    heading = 'var(--font-heading)' in body or 'Bebas' in body
    kind = ('label' if LABEL.search(flat) else 'button' if BUTTON.search(flat) else 'number' if NUMBER.search(flat) else 'ask' if ASK.search(flat)
            else 'column' if COLUMN.search(flat) else 'title' if TITLE.search(flat) else 'text')
    if kind == 'text' and heading: kind = 'title'
    out = []
    for d in body.split(';'):
        m = re.match(r'(\s*)([\w-]+)(\s*:\s*)(.*?)(\s*)$', d, re.S)
        if not m: out.append(d); continue
        gap, p, colon, v, end = m.groups()
        if p == 'font-family':
            if kind in ('label', 'button', 'column', 'ask') and heading: v = 'var(--font-body)'
            elif 'Bebas' in v: v = HEAD
            elif 'Barlow' in v: v = BODY
        elif p == 'text-transform' and v == 'uppercase' and kind != 'label': v = 'none'
        elif p == 'letter-spacing':
            v = {'label': '1.4px', 'title': '-.3px', 'number': '-.5px'}.get(kind, '0') + (' !important' if 'important' in v else '')
        elif p == 'font-weight':
            if kind in ('title', 'number'): v = '750'
            elif kind in ('label', 'button', 'ask', 'column'): v = '600' + (' !important' if 'important' in v else '')
            elif v in ('300', '500'): v = '400' if v == '300' else '500'
        elif p == 'line-height' and kind == 'title' and re.fullmatch(r'1(\.05)?', v): v = '1.12'
        elif p == 'font-size':
            if kind in ('title', 'number'): v = scaled(v, .8)
            elif kind == 'label': v = '12px' if re.fullmatch(r'1[1-4]px', v) else 'clamp(12.5px, 1.3vw, 15px)' if 'clamp' in v else scaled(v, .82)
            elif kind == 'button': v = {'22px': '17px', '20px': '17px', '18px': '17px', '15px': '14.5px'}.get(v, v)
            elif kind == 'ask': v = '17px'
            else: v = text_size(v, flat)
        out.append(gap + p + colon + v + end)
    body = ';'.join(out)
    if heading and 'font-weight' not in body and kind != 'text':
        body = body.rstrip().rstrip(';') + '; font-weight: %s' % ('750' if kind in ('title', 'number') else '600')
    if DENSE.match(flat) and 'border-collapse' in body: body = body.rstrip().rstrip(';') + '; font-family: ' + TABLE
    return sel + '{' + body + '}'


def convert(css):
    faces = '@font-face' in css and OLD.search(css)
    css = re.sub(r"(?s)(?:/\*[^*]*\*/\s*)?@font-face\s*\{[^}]*\}\s*", lambda m: '' if OLD.search(m[0]) else m[0], css)
    css = re.sub(r"--font-heading:\s*[^;}]*", '--font-heading: ' + HEAD, css); css = re.sub(r"--font-body:\s*[^;}]*", '--font-body: ' + BODY, css)
    css = re.sub(r'([^{}]+)\{([^{}]*)\}', lambda m: m[0] if '@font-face' in m[1] or ':root' in m[1] else rule(m[1], m[2]), css)
    return ('\n' + FACES + SMALL if faces else '') + css


TOP = '''<style data-look="top">
/* The top of the home page: the photo stays bright. On a phone it sits above the words, on a wide screen beside them. */
.hero::before { background: none; }
.hero .hero-media::after { content: ""; position: absolute; inset: 0; pointer-events: none; }
.hero h1 { text-wrap: balance; }
@media (max-width: 999px) {
.hero { display: block; min-height: 0; padding: 70px 0 64px; }
.hero .hero-media { position: relative; display: block; inset: auto; height: clamp(250px, 38vh, 460px); }
.hero .hero-media img { object-position: 46% 30%; }
.hero .hero-media::after { background: linear-gradient(to bottom, rgba(10,10,10,.28) 0, rgba(10,10,10,0) 26%, rgba(10,10,10,0) 58%, #0A0A0A 100%); }
.hero .hero-content { padding: 8px 30px 0; }
.hero .hero-eyebrow::before { margin-bottom: 12px; }
.hero .hero-eyebrow { margin-bottom: 12px; }
.hero h1 { margin-bottom: 18px; }
.hero .body-text { margin-bottom: 30px; }
}
@media (max-width: 480px) { .hero .hero-content { padding: 8px 24px 0; } .hero h1 { font-size: 35px; } }
@media (max-width: 374px) { .hero h1 { font-size: 30px; } }
@media (min-width: 1000px) {
.hero { min-height: min(100vh, 900px); padding: 170px 30px 110px; }
.hero .hero-media { left: 41%; }
.hero .hero-media img { object-position: 44% 40%; }
.hero .hero-media::after { background: linear-gradient(to right, #0A0A0A 0, rgba(10,10,10,.55) 18%, rgba(10,10,10,0) 42%), linear-gradient(to bottom, rgba(10,10,10,.45) 0, rgba(10,10,10,0) 22%); }
.hero .hero-content { max-width: 1280px; width: 100%; }
.hero .hero-content > * { max-width: 530px; }
.hero h1 { font-size: clamp(40px, 3.9vw, 54px); }
}
</style>
'''


def page(s):
    s = re.sub(r'(?s)<style(?![^>]*data-(?:look|modern))([^>]*)>(.*?)</style>', lambda m: '<style data-look%s>%s</style>' % (m[1], convert(m[2])), s)
    s = s.replace('/fonts/bebas-neue-400.woff2" as="font"', '/fonts/archivo-head.woff2" as="font"').replace('/fonts/barlow-condensed-400.woff2" as="font"', '/fonts/archivo-text.woff2" as="font"')
    s = re.sub(r'(style="[^"]*font-size:\s*)(1[78])px', lambda m: m[1] + num(TEXT[int(m[2])]) + 'px', s)
    s = s.replace('jiu-jitsu-coach-01', 'jiu-jitsu-coach-02')      # the same photo without the white specks of the old wall logo (sync/tools/rim.py)
    if 'class="hero-media"' in s and 'data-look="top"' not in s: s = s.replace('</head>', TOP + '</head>', 1)
    return s


def site(root):
    notes = []
    for d, dirs, fs in os.walk(root):
        dirs[:] = [x for x in dirs if x not in ('.git', '.github', 'sync', 'images', 'fonts', 'favicon', 'api', 'calendar')]
        for f in fs:
            if not f.endswith('.html') or f.startswith('google'): continue
            p = os.path.join(d, f); s = open(p, encoding='utf-8').read(); new = page(s)
            if OLD.search(new): notes.append('LOOK %s: still names an old font' % os.path.relpath(p, root))
            if new != s: open(p, 'w', encoding='utf-8', newline='').write(new)
    for f in os.listdir(os.path.join(root, 'fonts')):
        if OLD.search(f.title()): os.remove(os.path.join(root, 'fonts', f))
    return notes
