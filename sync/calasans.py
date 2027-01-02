#!/usr/bin/env python3
"""Second stage of the build. sync.py copies detroitfight.com; this stage turns the copy into the website of
Calasans Brazilian Jiu Jitsu. sync.py calls build() by itself, so one command still builds everything.

Owner, December 30, 2026: winterspringsjiujitsu.com is the website of Calasans Brazilian Jiu Jitsu, the
Jiu-Jitsu academy at 1425 Tuskawilla Rd #199. No Detroit Fight Company logo, no boxing or Muay Thai page,
six coaches (Sean, Paulo, Xavier, John Venturini, Hana, Luis) and a page about Claudio Calasans.

What this stage does:
  * The name. Detroit Fight Company becomes Calasans Brazilian Jiu Jitsu, sentence by sentence. A sentence
    keeps the old name when it is only true of Detroit Fight Company: the boxing, Muay Thai, kickboxing and
    MMA classes, the building, the Step Up For Students listing, the legal entity, the text message consent
    lines (the sender registered with the phone carriers) and the gym's social accounts. See KEEP. Most of
    those sentences are then reworded or removed by the last stage. Reviews stay word for word.
  * Sentences that need their own wording are in sync/calasans.json, per page: the sentence stage one
    produces and the sentence used here. A pair that no longer matches is printed, never skipped silently.
  * The logo becomes the Calasans Brazilian Jiu Jitsu crest (LOGO), the one on the front door and the team rash
    guards. The files in sync/assets (the crest, the share image and icons made from it, three photos without
    the wall logo) are copied over the site. sync/tools/crest.py says where the artwork comes from.
  * Address #199 and map links by coordinates. Nothing points at the old Google listing or at detroitfight.com,
    and every page names this site as the original, whatever flag stage one was given.
  * The pages in REMOVED go: links to them lose the link, and their addresses are sent to a page that stays.
  * The menu holds eleven links as before: No Gi takes the place of Muay Thai and Calasans is new.
  * Then sync/jiujitsu.py makes every page Jiu-Jitsu only (see that file and sync/jiujitsu.json), sync/words.py gives it
    its own wording, and sync/finish.py does the markup, files and settings that search engines read.
Privacy and terms keep their text, because the contract is with Detroit Fight LLC.
"""
import datetime, json, os, re, shutil, sys
sys.path.insert(0, os.path.dirname(os.path.abspath(__file__)))
sys.dont_write_bytecode = True                     # no __pycache__ folder next to the build files
import finish, jiujitsu, words

BRAND = 'Calasans Brazilian Jiu Jitsu'
OLD = 'Detroit Fight Company'
SITE = 'winterspringsjiujitsu.com'
SUITE_OLD, SUITE_NEW = '209', '199'
LAT, LNG = '28.6453588', '-81.2648724'           # the storefront, the same point as the business data
# Calls. The gym's number becomes the academy's own number, (689) 232-4004, bought in the gym's HighLevel account on
# December 30, 2026. It rings the same staff and is answered as Calasans Brazilian Jiu Jitsu. Keep it off
# detroitfight.com and the gym's Google listing. Texts are not touched here: stage one already points every text
# link at the shared texting line, and the two coaches' own numbers on the private lessons page stay as they are.
PHONE_FROM = {'tel': '3213862182', 'e164': '+13213862182', 'show': '321-386-2182', 'paren': '(321) 386-2182'}
PHONE_TO = {'tel': '6892324004', 'e164': '+16892324004', 'show': '689-232-4004', 'paren': '(689) 232-4004'}
# Pages this site does not have, and where an old link to each one lands. Boxing is already left out by sync.py.
# The academy teaches Jiu-Jitsu only, so the Muay Thai, MMA and martial arts pages go, and so do two of the gym's
# advertising pages (owner, December 30, 2026).
REMOVED = {'muay-thai': '', 'muay-thai-oviedo': 'jiu-jitsu-oviedo', 'martial-arts': 'jiu-jitsu', 'mma': 'no-gi-jiu-jitsu',
           'mma-oviedo': 'jiu-jitsu-oviedo', 'black-friday': 'free-trial', 'go/ucf': 'jiu-jitsu-near-ucf',
           'guides/florida-pep-scholarship': 'homeschool',     # the gym's page: parents look up the gym's name in EMA
           'personal-training': 'private-lessons'}            # conditioning and boxing with John "Apollo" Andrews: the gym's only
COACH_ORDER = ['sean-goolsby', 'paulo-games', 'xavier-torres', 'john-venturini', 'hana-radi', 'luis']
PEOPLE_OUT = {'Karl', 'John "Apollo" Andrews', 'Meleah'}
LEGAL = {'privacy-policy.html', 'terms.html', 'pt/privacy-policy.html', 'pt/terms.html'}
GYM_PAGES = set()                                  # no page keeps the gym's own text any more: see sync/jiujitsu.json
BOXING_PHOTOS = ('boxing-ring-01', 'cage-wall-boxing-01', 'boxing-coach-student-01')
OLD_PLACE, OLD_CID = 'ChIJ-QiCsMdu54gRm_zyZoDN1Pg', '17930181967835495579'
TODAY = datetime.date.today().isoformat()
HERE = os.path.dirname(os.path.abspath(__file__))

GMAPS_DIR = 'https://www.google.com/maps/dir/?api=1&destination=%s,%s' % (LAT, LNG)
GMAPS_VIEW = 'https://www.google.com/maps/search/?api=1&query=%s,%s' % (LAT, LNG)
AMAPS = 'https://maps.apple.com/?daddr=%s,%s&dirflg=d' % (LAT, LNG)
EMBED = 'https://maps.google.com/maps?q=%s,%s&z=16&output=embed' % (LAT, LNG)

# The crest is one cached file, white on a clear background. Its width and height give the browser the shape before
# the file arrives, so the menu does not move. The menu bar is 70 px high on every screen.
LOGO_FILE = '/images/calasans-brazilian-jiu-jitsu-logo.svg'
LOGO = '<img src="%s" alt="%s" width="254" height="141">' % (LOGO_FILE, BRAND)
LOGO_CSS = ('<style>.nav-logo img{height:56px;width:auto;display:block}@media (max-width:1279px){.nav-logo img{height:52px}}'
            '@media (max-width:920px) and (min-width:769px){.nav-logo img{height:46px}}@media (max-width:359px){.nav-logo img{height:46px}}</style>\n')

# A sentence that matches keeps the name Detroit Fight Company.
KEEP = re.compile(
    r'(?i)\bbox(?:ing|e|ers?|eador\w*)\b|muay|kickbox|\bMMA\b|mixed martial|artes marciais mistas|striking|trocação'
    r'|combat sports|esportes de combate|square feet|m²|Step Up|\bEMA\b|\bLLC\b|doing business|operando como'
    r'|named for|is named|leva o nome|not related|sem relação|Detroit Fight Club'
    r'|consent|text messages|contacted by|mensagens|concordo|entrar em contato|Follow |Siga '
    r'|gi, brown belt|kimono da Detroit|Jacareí|as Detroit Fight Company|como (?:a )?Detroit Fight Company'
    r'|inside Detroit Fight Company|dentro da Detroit Fight Company|Calasans Brazilian Jiu|video|vídeo')

DESC = {
 'en': BRAND + ' is a Brazilian Jiu-Jitsu academy in Winter Springs, Florida, teaching Gi and No Gi Jiu-Jitsu for adults and Kids Jiu-Jitsu for ages 5 and up. Head Coach and owner Sean Goolsby is an IBJJF Black Belt under Claudio Calasans.',
 'pt': 'A ' + BRAND + ' é uma academia de Jiu-Jitsu Brasileiro em Winter Springs, Flórida, com aulas de Jiu-Jitsu com e sem kimono para adultos e Jiu-Jitsu Infantil a partir dos 5 anos. O professor principal e proprietário Sean Goolsby é faixa preta IBJJF de Claudio Calasans.',
}
DISAMB = {
 'en': BRAND + ' is a Brazilian Jiu-Jitsu academy in Winter Springs, Florida, in the Orlando area. It is an official affiliate of Esporte Dez / Instituto Calasans Camargo, led by Sean Goolsby. It is operated by Detroit Fight LLC.',
 'pt': 'A ' + BRAND + ' é uma academia de Jiu-Jitsu Brasileiro em Winter Springs, Flórida, na região de Orlando. É afiliada oficial da Esporte Dez / Instituto Calasans Camargo, comandada por Sean Goolsby. É operada pela Detroit Fight LLC.',
}

T = {  # wording per language for the parts that are rebuilt, not reworded
 'en': dict(pre='', nav='Calasans', nav_nogi='No Gi', nav_gym='Academy', share_alt=BRAND + ' in Winter Springs, FL',
   home_title=BRAND + ' | BJJ, Winter Springs &amp; Oviedo',
   home_desc='Brazilian Jiu-Jitsu in Winter Springs, FL with Sean Goolsby, IBJJF black belt under Claudio Calasans. Gi, No Gi and kids classes. First class free.',
   eyebrow=BRAND, h1='Brazilian Jiu-Jitsu in Winter&nbsp;Springs &amp;&nbsp;Oviedo',
   hero='A Brazilian Jiu-Jitsu academy led by IBJJF black belt Sean Goolsby, a black belt under World Champion and ADCC Absolute Champion Claudio Calasans. Gi, No Gi and kids classes.',
   nogi=('No Gi Jiu-Jitsu', 'No Gi<br>Jiu-Jitsu', 'Jiu-Jitsu without the kimono, on the same mats with the same black belt coaches. Faster grips and more scrambles, every week.', 'All Levels Welcome'),
   kids=('Kids Jiu-Jitsu', 'Kids<br>Jiu-Jitsu', 'Kids Jiu-Jitsu for ages 5 and up. Every student spars, and promotions are earned by performance, never by attendance.', 'Ages 5 and Up'),
   line=('Claudio Calasans', 'The Calasans<br>Lineage', 'World Champion, ADCC Absolute Champion and the head of our team. Meet the man whose name is on our door.', 'IBJJF · ADCC · Judo'),
   start='Never trained before? Here is <a href="/beginners-jiu-jitsu">how your first Jiu-Jitsu class works</a>.',
   story_tag='Our Lineage', story_h='The Calasans<br>Lineage.',
   story_p=BRAND + ' is the Winter Springs academy of the Calasans team, an official affiliate of Esporte Dez / Instituto Calasans Camargo. Head Coach and owner Sean Goolsby spent nearly seven years training under <a href="/claudio-calasans">Claudio Calasans</a> in São Paulo, where he earned his brown and black belts.',
   alt_mat='The Jiu-Jitsu mat room at ' + BRAND, alt_sean='Head Coach and owner Sean Goolsby at ' + BRAND,
   alt_cert='IBJJF and CBJJ black belt certificates of Head Coach and owner Sean Goolsby',
   legal_note=BRAND + ' is the Jiu-Jitsu academy of Detroit Fight LLC, the company named on this page. The academy is at 1425 Tuskawilla Rd #199, Winter Springs, FL 32708.'),
 'pt': dict(pre='/pt', nav='Calasans', nav_nogi='Sem Kimono', nav_gym='A Academia', share_alt=BRAND + ' em Winter Springs, FL',
   home_title=BRAND + ' | Jiu-Jitsu em Winter Springs',
   home_desc='Jiu-Jitsu Brasileiro em Winter Springs, FL com Sean Goolsby, faixa preta IBJJF de Claudio Calasans. Com kimono, sem kimono e infantil. Aula grátis.',
   eyebrow=BRAND, h1='Jiu-Jitsu Brasileiro em Winter&nbsp;Springs e&nbsp;Oviedo,&nbsp;FL',
   hero='Academia de Jiu-Jitsu Brasileiro comandada pelo faixa preta IBJJF Sean Goolsby, faixa preta de Claudio Calasans, campeão mundial e campeão absoluto do ADCC. Aulas com kimono, sem kimono e infantil. Também atendemos e damos aula em português.',
   nogi=('Jiu-Jitsu sem Kimono', 'Jiu-Jitsu<br>sem Kimono', 'Jiu-Jitsu sem kimono, no mesmo tatame e com os mesmos professores faixa preta. Pegadas mais rápidas e mais movimentação, toda semana.', 'Todos os Níveis'),
   kids=('Jiu-Jitsu Infantil', 'Jiu-Jitsu<br>Infantil', 'Jiu-Jitsu Infantil a partir dos 5 anos. Todo aluno faz sparring, e a graduação vem pelo desempenho, nunca pela presença.', 'A partir dos 5 anos'),
   line=('Claudio Calasans', 'A Linhagem<br>Calasans', 'Campeão mundial, campeão absoluto do ADCC e líder da nossa equipe. Conheça o homem cujo nome está na nossa porta.', 'IBJJF · ADCC · Judô'),
   start='Nunca treinou? Veja <a href="/pt/beginners-jiu-jitsu">como funciona a sua primeira aula de Jiu-Jitsu</a>.',
   story_tag='Nossa Linhagem', story_h='A Linhagem<br>Calasans.',
   story_p='A ' + BRAND + ' é a academia da equipe Calasans em Winter Springs, afiliada oficial da Esporte Dez / Instituto Calasans Camargo. O professor principal e proprietário Sean Goolsby treinou quase sete anos com <a href="/pt/claudio-calasans">Claudio Calasans</a> em São Paulo, onde recebeu as faixas marrom e preta.',
   alt_mat='O tatame de Jiu-Jitsu da ' + BRAND, alt_sean='O professor principal e proprietário Sean Goolsby na ' + BRAND,
   alt_cert='Certificados de faixa preta IBJJF e CBJJ do professor principal e proprietário Sean Goolsby',
   legal_note='A ' + BRAND + ' é a academia de Jiu-Jitsu da Detroit Fight LLC, a empresa citada nesta página. A academia fica na 1425 Tuskawilla Rd #199, Winter Springs, FL 32708.'),
}
NOTES = []
REWORD = json.load(open(os.path.join(HERE, 'calasans.json'), encoding='utf-8'))
INLINE = re.compile(r'</?(?:a|strong|em|b|i|span|br|sup|sub|small|abbr|mark|u|wbr|cite|q|time)\b[^>]*>')
ATTR = re.compile(r'(\b(?:alt|aria-label|content|title|placeholder|data-[\w-]+)=")([^"]*)(")')
TOKEN = re.compile(r'(?s)<blockquote\b.*?</blockquote>|<script\b[^>]*>.*?</script>|<style\b[^>]*>.*?</style>|<!--.*?-->|<[^>]+>')
LD = re.compile(r'(?s)^(<script[^>]*>)(.*)(</script>)$')
MARK = re.compile('\x02(\\d+)\x03')


def swap_text(t):
    """Plain text: renames the business in every sentence that KEEP does not hold back."""
    if OLD not in t: return t
    parts = re.split(r'((?<=[.!?;])\s+)', t)
    return ''.join(p if (OLD not in p or KEEP.search(p)) else p.replace(OLD, BRAND) for p in parts)


def swap_run(run):
    """Text with its links and bold tags still in it, so a sentence is judged whole."""
    if OLD not in run: return run
    tags = []
    def park(m): tags.append(m[0]); return '\x02%d\x03' % (len(tags) - 1)
    out = []
    for p in re.split('((?<=[.!?;])(?:\x02\\d+\x03)*\\s+)', INLINE.sub(park, run)):
        if OLD in p:
            seen = MARK.sub(' ', p) + ' ' + ' '.join(tags[int(i)] for i in MARK.findall(p))
            if not KEEP.search(seen): p = p.replace(OLD, BRAND)
        out.append(p)
    return MARK.sub(lambda m: ATTR.sub(lambda k: k[1] + swap_text(k[2]) + k[3], tags[int(m[1])]), ''.join(out))


def fix_business(x, lang):
    x['name'] = BRAND; had_logo = 'logo' in x
    for k in ('alternateName', 'logo', 'sameAs'): x.pop(k, None)
    if had_logo: x['logo'] = 'https://%s/images/calasans-brazilian-jiu-jitsu-logo.png' % SITE
    x['hasMap'] = GMAPS_VIEW
    if 'description' in x: x['description'] = DESC[lang]
    if 'disambiguatingDescription' in x: x['disambiguatingDescription'] = DISAMB[lang]
    if 'knowsAbout' in x: x['knowsAbout'] = ['Brazilian Jiu-Jitsu', 'No Gi Jiu-Jitsu', 'Kids Jiu-Jitsu', 'Submission grappling']
    if isinstance(x.get('address'), dict): x['address']['streetAddress'] = '1425 Tuskawilla Rd #' + SUITE_NEW
    if 'image' in x:
        x['image'] = ['https://%s/images/gym/%s' % (SITE, f) for f in ('jiu-jitsu-coach-01.jpg', 'zebra-mat-area-01.jpg', 'sean-goolsby-01.jpg')] + ['https://%s/images/og-image.jpg' % SITE]


def ld_block(m, lang, swap):
    try: d = json.loads(m[2])
    except ValueError:
        NOTES.append('a structured data block did not parse and was left as it was'); return m[0]
    gone = lambda y: isinstance(y, dict) and (y.get('@type') == 'VideoObject' or (y.get('@type') == 'Person' and y.get('name') in PEOPLE_OUT))
    def walk(x):
        if isinstance(x, list): return [walk(y) for y in x if not gone(y)]
        if isinstance(x, dict):
            if x.get('@type') == 'SportsActivityLocation' and 'address' in x: fix_business(x, lang)
            for k in list(x):
                v = x[k]
                if isinstance(v, dict) and str(v.get('@id', '')).endswith('#gym-video'): del x[k]
                elif isinstance(v, str) and v.startswith('https://detroitfight.com'): del x[k]      # nothing points at the gym's site
                elif isinstance(v, str) and k in ('url', 'item', '@id', 'contentUrl', 'thumbnailUrl', 'hasMap', 'sameAs'): pass
                else: x[k] = walk(v)
            return x
        if isinstance(x, str): return swap_text(x) if swap else x
        return x
    if gone(d): return ''
    return m[1] + json.dumps(walk(d), ensure_ascii=False, separators=(',', ':')) + m[3]


def rename(s, lang, swap=True):
    """The sentence rule over a whole page: text, the attributes people and crawlers read, and the data blocks.
    With swap False only the data blocks are tidied (business name and address, people and video that left)."""
    out, run, pos = [], [], 0
    def flush():
        if run:
            t = ''.join(run); out.append(swap_run(t) if swap else t); run.clear()
    for m in TOKEN.finditer(s):
        run.append(s[pos:m.start()]); tag = m[0]; pos = m.end()
        if INLINE.fullmatch(tag):
            run.append(tag); continue
        flush()
        if tag.startswith('<script'):
            if 'application/ld+json' in tag[:60]: tag = LD.sub(lambda k: ld_block(k, lang, swap), tag)
        elif tag.startswith(('<blockquote', '<style', '<!--')): pass        # reviews stay word for word
        elif swap: tag = ATTR.sub(lambda k: k[1] + swap_text(k[2]) + k[3], tag)
        out.append(tag)
    run.append(s[pos:]); flush()
    return ''.join(out)


def maps(s):
    amp = lambda m, url: url.replace('&', '&amp;') if '&amp;' in m[0] else url
    s = re.sub(r'https://www\.google\.com/maps/dir/\?api=1&(?:amp;)?destination=Detroit\+Fight\+Company&(?:amp;)?destination_place_id=' + OLD_PLACE, lambda m: amp(m, GMAPS_DIR), s)
    s = re.sub(r'https://www\.google\.com/maps/search/\?api=1&(?:amp;)?query=Detroit\+Fight\+Company&(?:amp;)?query_place_id=' + OLD_PLACE, lambda m: amp(m, GMAPS_VIEW), s)
    s = re.sub(r'https://maps\.apple\.com/\?daddr=1425\+Tuskawilla\+Rd\+%23209,\+Winter\+Springs,\+FL\+32708&(?:amp;)?dirflg=d', lambda m: amp(m, AMAPS), s)
    s = re.sub(r'https://(?:maps|www)\.google\.com/maps\?cid=' + OLD_CID + r'&(?:amp;)?output=embed', lambda m: amp(m, EMBED), s)
    # links to the old listing's reviews go, with the separator in front of them
    sep = r'(?:\s*(?:&nbsp;)?(?:·|&middot;|\|)(?:&nbsp;)?\s*)?'
    return re.sub(r'(?s)' + sep + r'\s*<a\b[^>]*href="(?:[^"]*(?:local/(?:write)?reviews?\?placeid=|g\.page/r/)[^"]*|(?:https://' + re.escape(SITE) + r')?/review)"[^>]*>.*?</a>', '', s)


def unlink(s):
    gone = r'(?:https://detroitfight\.com)?/(?:pt/)?(?:boxing|' + '|'.join(sorted(REMOVED, key=len, reverse=True)) + r')(?:[#?][^"]*)?'
    s = re.sub(r'(?s)<a\b[^>]*href="' + gone + r'"[^>]*>(.*?)</a>', r'\1', s)
    return re.sub(r'(?s)<a\b[^>]*href="https://detroitfight\.com[^"]*"[^>]*>(.*?)</a>', r'\1', s)   # nothing links to the gym's site


def schedule_rows(s):
    """Class tables: the boxing and Muay Thai rows go, and each day keeps its name on its first row."""
    out_cls = re.compile(r'(?:Youth |Kids )?(?:Boxing|Muay Thai(?: Fit)?)|Boxe(?: Infantil)?|Muay Thai Infantil')
    row = re.compile(r'(?s)([ \t]*<tr(?: class="[^"]*")?><th scope="row">)(?:<span class="sr-only">)?([^<]+?)(?:</span>)?(</th>.*?<td class="cls">)(.*?)(</td></tr>\n?)')
    def body(m):
        rows = list(row.finditer(m[0]))
        if not rows: return m[0]
        seen, res = set(), []
        for r in rows:
            if out_cls.fullmatch(re.sub(r'<[^>]+>', '', r[4]).strip()): continue
            day = r[2]; res.append(r[1] + (day if day not in seen else '<span class="sr-only">' + day + '</span>') + r[3] + r[4] + r[5]); seen.add(day)
        return m[0][:rows[0].start()] + ''.join(res) + m[0][rows[-1].end():]
    return re.sub(r'(?s)<tbody>.*?</tbody>', body, s)


def coach_cards(s):
    starts = [m.start() for m in re.finditer(r'(?m)^[ \t]*(?:<!--[^>]*-->\s*\n[ \t]*)?<div class="coach-card" id="', s)]
    if not starts: return s
    end = s.index('</section>', starts[-1]); by = {}
    for a, b in zip(starts, starts[1:] + [end]): by[re.search(r'id="([^"]+)"', s[a:b])[1]] = s[a:b].rstrip()
    miss = [k for k in COACH_ORDER if k not in by]
    if miss: NOTES.append('coaches page: no card for ' + ', '.join(miss))
    return s[:starts[0]] + ''.join(by[k] + '\n\n' for k in COACH_ORDER if k in by) + s[end:]


def home(s, t):
    pre = t['pre']
    s = re.sub(r'(?s)<title>.*?</title>', '<title>' + t['home_title'] + '</title>', s, count=1)
    s = re.sub(r'(<meta (?:property="og:title"|name="twitter:title") content=")[^"]*"', lambda m: m[1] + t['home_title'] + '"', s)
    s = re.sub(r'(<meta (?:name="description"|property="og:description"|name="twitter:description") content=")[^"]*"', lambda m: m[1] + t['home_desc'] + '"', s)
    s, n0 = re.subn(r'(?s)(<p class="hero-eyebrow">).*?(</p>\s*<h1>).*?(</h1>\s*<p class="body-text">).*?(</p>)', lambda m: m[1] + t['eyebrow'] + m[2] + t['h1'] + m[3] + t['hero'] + m[4], s, count=1)
    card = lambda href, c: ('<div class="program-card">\n<a href="%s" class="card-link" aria-label="%s"></a>\n<h2 class="card-title">%s</h2>\n<p class="body-text">%s</p>\n<span class="card-tag">%s</span>\n</div>\n' % ((pre + href,) + c))
    one = r'(?s)<div class="program-card">\s*<a href="%s"(?:(?!<div class="program-card">).)*?</div>\n'
    s, n1 = re.subn(one % r'https://detroitfight\.com/(?:pt/)?boxing', lambda m: card('/no-gi-jiu-jitsu', t['nogi']), s, count=1)
    s, n2 = re.subn(one % r'/(?:pt/)?muay-thai', lambda m: card('/kids', t['kids']), s, count=1)
    s, n3 = re.subn(one % r'/(?:pt/)?mma', lambda m: card('/claudio-calasans', t['line']), s, count=1)
    s, n4 = re.subn(r'(?s)(<p class="body-text"[^>]*>)(?:(?!</p>).)*?<a href="/(?:pt/)?martial-arts">.*?</p>', lambda m: m[1] + t['start'] + '</p>', s, count=1)
    s, n5 = re.subn(r'(?s)(<p class="section-tag">)[^<]*(</p>\s*<h2 style="margin-bottom: 28px;">).*?(</h2>\s*<p class="body-text" style="margin-bottom: 20px;">).*?(</p>)', lambda m: m[1] + t['story_tag'] + m[2] + t['story_h'] + m[3] + t['story_p'] + m[4], s, count=1)
    # the photo strip: the mat room, the head coach and his certificates in place of the ring and the bags
    for old, new, w, h, alt, pos in (('boxing-ring-01', 'zebra-mat-area-01', '1440', '960', t['alt_mat'], ''),
                                     ('boxing-coach-student-01', 'sean-goolsby-01', '1600', '2134', t['alt_sean'], ' style="object-position: 50% 18%"'),
                                     ('cage-wall-boxing-01', 'black-belt-certificates-01', '1600', '1067', t['alt_cert'], '')):
        s = re.sub(r'(?s)(<source[^>]*srcset=")/images/gym/' + old + r'-480\.webp 480w, /images/gym/' + old + r'-960\.webp 960w(">\s*<img src="/images/gym/)' + old + r'\.jpg" width="\d+" height="\d+"([^>]*?)\s*alt="[^"]*"',
                   lambda m: m[1] + '/images/gym/' + new + '-480.webp 480w, /images/gym/' + new + '-960.webp 960w' + m[2] + new + '.jpg" width="' + w + '" height="' + h + '"' + m[3] + pos + ' alt="' + alt + '"', s)
    if not all((n0, n1, n2, n3, n4, n5)): NOTES.append('home page%s: a block was not found (hero %d, cards %d %d %d, start line %d, story %d)' % (pre, n0, n1, n2, n3, n4, n5))
    return s


def page(name, s):
    lang = 'pt' if name.startswith('pt/') else 'en'; t = T[lang]
    # 0. sentences with their own wording (sync/calasans.json), on the text exactly as stage one wrote it.
    #    {gym} in the new sentence stands for Detroit Fight Company and is filled in at the very end.
    for old, new in REWORD.get('*' + lang, []):
        s = s.replace(old, new)
    for old, new in REWORD.get(name, []):
        if old in s: s = s.replace(old, new)
        else: NOTES.append('NO MATCH in %s: %s' % (name, old[:130]))
    s = jiujitsu.pre(name, s, lang)
    # 1. this site is its own original, whatever flag stage one was given
    s = re.sub(r'(<link rel="(?:canonical|alternate)"[^>]*href="https://)detroitfight\.com', lambda m: m[1] + SITE, s)
    # 2. chrome
    s = re.sub(r'<img\b[^>]*DFC_Logo[^>]*>', LOGO, s)
    if LOGO_FILE in s: s = s.replace('</head>', LOGO_CSS + '</head>', 1)
    # the menu: No Gi takes the place of Muay Thai, Calasans sits in front of the coaches, eleven links as before
    s = re.sub(r'([ \t]*)<li><a href="/(pt/)?muay-thai">Muay Thai</a></li>\n', lambda m: '%s<li><a href="/%sno-gi-jiu-jitsu">%s</a></li>\n' % (m[1], m[2] or '', t['nav_nogi']), s)
    s = re.sub(r'([ \t]*)(<li><a href="/(pt/)?coaches">)', lambda m: '%s<li><a href="/%sclaudio-calasans">%s</a></li>\n%s%s' % (m[1], m[3] or '', t['nav'], m[1], m[2]), s, count=1)
    s = re.sub(r'(<li><a href="/(?:pt/)?the-gym">)[^<]*(</a></li>)', lambda m: m[1] + t['nav_gym'] + m[2], s)
    s = re.sub(r'(&copy; \d{4} )' + OLD + r'\.', r'\1Detroit Fight LLC.', s)
    s = s.replace('| ' + OLD, '| ' + BRAND)
    s = re.sub(r'(<meta property="og:site_name" content=")' + OLD + '"', lambda m: m[1] + BRAND + '"', s)
    s = re.sub(r'(<meta (?:property="og:image:alt"|name="twitter:image:alt") content=")[^"]*"', lambda m: m[1] + t['share_alt'] + '"', s)
    # 3. what is not on this site: the video (it opens on the wall logo), boxing photos, classes and coaches
    s = re.sub(r'(?s)(?:<!-- Video -->\s*)?<section class="section (?:home-video|gym-video)".*?</section>\s*', '', s)
    s = re.sub(r'\s*<a href="/(?:pt/)?the-gym#gym-video">[^<]*</a>', '', s)
    s = re.sub(r'(?s)[ \t]*<figure\b(?:(?!</figure>).)*?(?:' + '|'.join(BOXING_PHOTOS) + r')(?:(?!</figure>).)*?</figure>\n?', '', s)
    s = re.sub(r'[ \t]*<option value="(?:boxing|muay_thai|youth_boxing)"[^>]*>[^<]*</option>\n?', '', s)
    s = re.sub(r'(?s)[ \t]*<div class="sub-program-card">\s*<p class="section-tag">(?:Youth Boxing|Youth Muay Thai|Boxe Infantil|Muay Thai Infantil)</p>.*?</div>\n', '', s)
    if name in ('index.html', 'pt/index.html'): s = home(s, t)
    s = schedule_rows(unlink(maps(s)))
    if name in ('coaches.html', 'pt/coaches.html'): s = coach_cards(s)
    # 5. the name and the address
    if name in LEGAL:
        s = re.sub(r'(?s)^.*?</nav>', lambda m: rename(m[0], lang), s, count=1)
        s = re.sub(r'(?s)<footer class="footer">.*$', lambda m: suite(rename(m[0], lang)), s, count=1)
        s = re.sub(r'(<main class="legal-prose">\s*<p>.*?</p>)', lambda m: m[1] + '\n  <p>' + t['legal_note'] + '</p>', s, count=1, flags=re.S)
    elif name in GYM_PAGES:
        h = s.index('</head>'); a = s.index('</nav>') + 6; b = s.index('<footer class="footer">')
        s = suite(rename(s[:h], lang, swap=False) + rename(s[h:a], lang) + rename(s[a:b], lang, swap=False) + rename(s[b:], lang))
    else:
        s = suite(rename(s, lang))
    s = s.replace('Calasans Brazilian Jiu-Jitsu', BRAND)        # one spelling, the one on the door
    s = phone(s).replace('{gym}', OLD)
    if os.environ.get('JJ_DUMP'):                                  # a copy of the page before the last stage, to write rules against
        d = os.path.join(os.environ['JJ_DUMP'], name); os.makedirs(os.path.dirname(d), exist_ok=True); open(d, 'w', encoding='utf-8').write(s)
    return s if name in LEGAL else jiujitsu.clean(name, s, lang)   # the legal pages keep their text


def phone(s):
    for k in PHONE_FROM:
        if PHONE_FROM[k] != PHONE_TO[k]: s = s.replace(PHONE_FROM[k], PHONE_TO[k])
    return s


def suite(s):
    s = re.sub(r'(Tuskawilla (?:Rd|Road),? (?:#|Suite |Ste |Sala ))' + SUITE_OLD + r'\b', lambda m: m[1] + SUITE_NEW, s)
    return s.replace('Tuskawilla+Rd+%23' + SUITE_OLD, 'Tuskawilla+Rd+%23' + SUITE_NEW)


def make_page(root, shell, out, lang, meta, main_html):
    """A new page on the chrome of an existing one (already through page())."""
    s = open(os.path.join(root, shell), encoding='utf-8').read()
    url = 'https://%s/%s' % (SITE, re.sub(r'\.html$', '', out)); en, pt = 'https://%s/claudio-calasans' % SITE, 'https://%s/pt/claudio-calasans' % SITE
    s = re.sub(r'(?s)<title>.*?</title>', '<title>' + meta['title'] + '</title>', s, count=1)
    s = re.sub(r'(<meta name="description" content=")[^"]*"', lambda m: m[1] + meta['desc'] + '"', s, count=1)
    s = re.sub(r'<link rel="canonical"[^>]*>', '<link rel="canonical" href="%s">' % url, s, count=1)
    for code, href in (('en', en), ('pt-BR', pt), ('x-default', en)):
        s = re.sub(r'<link rel="alternate" hreflang="%s"[^>]*>' % code, '<link rel="alternate" hreflang="%s" href="%s">' % (code, href), s)
    s = re.sub(r'(<meta property="og:url" content=")[^"]*"', lambda m: m[1] + url + '"', s)
    s = re.sub(r'(<meta (?:property="og:title"|name="twitter:title") content=")[^"]*"', lambda m: m[1] + meta['title'] + '"', s)
    s = re.sub(r'(<meta (?:property="og:description"|name="twitter:description") content=")[^"]*"', lambda m: m[1] + meta['desc'] + '"', s)
    ld = {'@context': 'https://schema.org', '@type': 'ProfilePage', 'url': url, 'name': meta['title'], 'inLanguage': 'pt-BR' if lang == 'pt' else 'en',
          'isPartOf': {'@type': 'WebSite', 'url': 'https://%s/' % SITE, 'name': BRAND},
          'mainEntity': {'@type': 'Person', 'name': 'Claudio Calasans', 'alternateName': ['Cláudio Calasans Camargo Junior', 'Juninho'],
                         'birthPlace': 'São José dos Campos, São Paulo, Brazil', 'knowsAbout': ['Brazilian Jiu-Jitsu', 'Judo', 'Submission grappling'],
                         'award': meta['awards'], 'sameAs': ['https://en.wikipedia.org/wiki/Claudio_Calasans', 'https://bjjheroes.com/?p=410']}}
    crumbs = {'@context': 'https://schema.org', '@type': 'BreadcrumbList', 'itemListElement': [
        {'@type': 'ListItem', 'position': 1, 'name': 'Home' if lang == 'en' else 'Início', 'item': 'https://%s/%s' % (SITE, '' if lang == 'en' else 'pt')},
        {'@type': 'ListItem', 'position': 2, 'name': 'Claudio Calasans', 'item': url}]}
    s = re.sub(r'(?s)<script type="application/ld\+json">(.*?)</script>\s*', lambda m: m[0] if '"@type":"SportsActivityLocation","@id"' in m[1][:120] else '', s)
    s = s.replace('</head>', ''.join('<script type="application/ld+json">' + json.dumps(x, ensure_ascii=False, separators=(',', ':')) + '</script>\n' for x in (ld, crumbs))
                  + '<style>.results-table{min-width:0}.results-table th,.results-table td{white-space:normal}.results-table td.event{min-width:0}</style>\n</head>', 1)   # four columns fit a phone without swiping
    s, n = re.subn(r'(?s)(<main\b[^>]*>).*?(</main>)', lambda m: m[1] + '\n\n' + main_html.strip() + '\n\n' + m[2], s, count=1)
    if not n: NOTES.append(out + ': no <main> in the page it is built on')
    s = re.sub(r'(<a href=")[^"]*("[^>]*data-lang-switch)', lambda m: m[1] + ('/claudio-calasans' if lang == 'pt' else '/pt/claudio-calasans') + m[2], s)
    os.makedirs(os.path.dirname(os.path.join(root, out)) or root, exist_ok=True)
    open(os.path.join(root, out), 'w', encoding='utf-8').write(s)


LLMS = [(r'photos and a 30 second video', 'photos'),
        (r'unlimited classes in Gi and No Gi Jiu-Jitsu, Boxing, Muay Thai, MMA and instructor led sparring\.',
         'unlimited Jiu-Jitsu classes in the Gi and No Gi, with instructor led sparring. It also covers the boxing, Muay Thai and MMA classes at Detroit Fight Company, in the same building.'),
        (r'The gym does not publish', 'The academy does not publish'),
        (r'(?:Head Muay Thai )?(Coach Paulo Games) \(Muay Thai, Jiu-Jitsu or MMA\)', r'\1 (Jiu-Jitsu)'),
        (r'Jiu-Jitsu, boxing, Muay Thai and MMA for', 'Jiu-Jitsu for'),
        (r'Jiu-Jitsu, Muay Thai (?:and|e) MMA (for|para|perto)', r'Jiu-Jitsu \1'),
        (r'^- The gym, photos:', '- The academy, photos:'), (r'Our story \([^)]*\)', 'Our story')]
LLMS_KEEP = ('- All Access Membership:', '- Coach Paulo Games', 'Detroit Fight Company is an approved Step Up', '> ' + BRAND)


def class_times(root):
    """The Jiu-Jitsu class times, read from the schedule page this build has just written, one line a day."""
    s = open(os.path.join(root, 'schedule.html'), encoding='utf-8').read(); days = {}
    for m in re.finditer(r'<tr[^>]*><th scope="row">(?:<span class="sr-only">)?([^<]+?)(?:</span>)?</th><td>([^<]+)</td><td class="cls">([^<]+)</td></tr>', s):
        days.setdefault(m[1], []).append('%s %s' % (m[3], m[2]))
    if not days: NOTES.append('llms.txt: no class rows were found on the schedule page')
    return ['- %s: %s' % (d, '; '.join(v)) for d, v in days.items()]


def build(root):
    NOTES.clear(); pages = 0
    jiujitsu.NOTES.clear(); jiujitsu.USED.clear()
    words.NOTES.clear(); words.USED.clear(); words.PLAIN.clear(); words._cache.clear()
    for sub in REMOVED:
        for f in (sub + '.html', 'pt/' + sub + '.html'):
            if os.path.exists(os.path.join(root, f)): os.remove(os.path.join(root, f))
    for dirpath, dirs, files in os.walk(root):
        dirs[:] = [d for d in dirs if d not in ('.git', 'sync', 'images', 'fonts', 'video', 'favicon', 'api')]
        for f in sorted(files):
            if not f.endswith('.html') or f.startswith('google'): continue
            p = os.path.join(dirpath, f); name = os.path.relpath(p, root).replace(os.sep, '/')
            s = page(name, open(p, encoding='utf-8').read()); open(p, 'w', encoding='utf-8').write(s); pages += 1
    for lang, shell, out in (('en', 'competition-team.html', 'claudio-calasans.html'), ('pt', 'pt/competition-team.html', 'pt/claudio-calasans.html')):
        meta = json.load(open(os.path.join(HERE, 'pages', 'claudio-calasans.%s.json' % lang), encoding='utf-8'))
        make_page(root, shell, out, lang, meta, open(os.path.join(HERE, 'pages', 'claudio-calasans.%s.html' % lang), encoding='utf-8').read())
    # files: no Detroit Fight Company logo, no gym video, and our own share image, icons and photos
    out = re.compile(r'DFC_Logo|Karl_|Meleah_|JohnAndrews_|Pat_|gym-promo-poster|hero-shadow-boxing|' + '|'.join(BOXING_PHOTOS))
    for d in ('images', 'images/gym'):
        for f in os.listdir(os.path.join(root, d)):
            if out.search(f) and os.path.isfile(os.path.join(root, d, f)): os.remove(os.path.join(root, d, f))
    shutil.rmtree(os.path.join(root, 'video'), ignore_errors=True)
    shutil.copytree(os.path.join(HERE, 'assets'), root, dirs_exist_ok=True)
    # sitemap
    p = os.path.join(root, 'sitemap.xml'); s = open(p, encoding='utf-8').read()
    for sub in REMOVED: s = re.sub(r'(?s)\s*<url>(?:(?!</url>).)*?<loc>[^<]*/' + sub + r'</loc>.*?</url>', '', s)
    s = re.sub(r'<lastmod>[^<]*</lastmod>', '<lastmod>' + TODAY + '</lastmod>', s)
    if 'claudio-calasans' not in s:
        s = s.replace('\n</urlset>', ''.join('\n  <url>\n    <loc>https://%s/%sclaudio-calasans</loc>\n    <lastmod>%s</lastmod>\n  </url>' % (SITE, pre, TODAY) for pre in ('', 'pt/')) + '\n</urlset>')
    open(p, 'w', encoding='utf-8').write(s)
    # llms.txt: our own opening, programs and class times; the other sections (hours included) are copied without what is not here
    p = os.path.join(root, 'llms.txt'); sections, cur = [], None
    for line in open(p, encoding='utf-8').read().split('\n'):
        if line.startswith('## '): cur = [line]; sections.append(cur)
        elif cur is not None: cur.append(line)
    out = ['# ' + BRAND, '', '> ' + DESC['en'], '> ' + DISAMB['en'],
           '> Claudio Calasans, the head of the team: https://%s/claudio-calasans' % SITE,
           "> Sean Goolsby's IBJJF results are listed at https://%s/competition-team." % SITE,
           '> The academy is registered with the IBJJF under the name DFC Orlando (https://ibjjf.com/registered-academies).', '']
    gone_url = re.compile(r'/(?:pt/)?(?:boxing|' + '|'.join(sorted(REMOVED, key=len, reverse=True)) + r')(?![\w-])')
    for sec in sections:
        title = sec[0][3:].strip()
        if title == 'Programs':
            sec = ['## Programs', '- Brazilian Jiu-Jitsu for adults in the Gi and No Gi, with instructor led sparring. Early morning, midday and evening classes.',
                   '- Kids Jiu-Jitsu, ages 5 and up. Students 15 and older train in the adult classes.', '']
        elif title == 'Weekly class schedule':
            sec = (['## Class times'] + class_times(root) + [x for x in sec[1:] if x.startswith('- Free class')]
                   + ['- Adult classes include both Gi and No Gi every week. The schedule page: https://%s/schedule' % SITE, ''])
        else:
            sec = [x for x in sec if not gone_url.search(x) and not x.startswith('- ' + OLD + ' on ')]
            if title == 'Key pages': sec.insert(2, '- Claudio Calasans, who he is and what he has won: https://%s/claudio-calasans' % SITE)
        for x in sec:
            x = suite(swap_text(x))
            for a, b in LLMS: x = re.sub(a, b, x)
            out.append(jiujitsu.phrases(x, 'en'))
    open(p, 'w', encoding='utf-8').write(words.plain_file('llms.txt', phone('\n'.join(out))))   # stage four: this site's own wording
    for x in out:
        if jiujitsu.SPORT.search(x) and not x.startswith(LLMS_KEEP): NOTES.append('LEFT in llms.txt: ' + x[:160])
    # manifest
    p = os.path.join(root, 'site.webmanifest')
    if os.path.exists(p):
        d = json.load(open(p, encoding='utf-8')); d.update(name=BRAND, short_name='Calasans BJJ', description='Brazilian Jiu-Jitsu in Winter Springs, FL')
        json.dump(d, open(p, 'w', encoding='utf-8'), indent=2, ensure_ascii=False)
    # redirects: nothing goes to the old listing or to detroitfight.com
    p = os.path.join(root, 'vercel.json'); v = json.load(open(p, encoding='utf-8')); red = []
    for r in v['redirects']:
        if r.get('source') == '/review': continue
        if r.get('source') == '/directions': r['destination'] = GMAPS_DIR
        if r.get('source') in ('/boxing', '/pt/boxing'): r['destination'] = '/pt' if r['source'].startswith('/pt') else '/'
        for sub, to in REMOVED.items():                     # a short link must not land on a page that is gone
            if r.get('destination') in ('/' + sub, '/pt/' + sub): r['destination'] = ('/pt/' if r['destination'].startswith('/pt/') else '/') + to
        red.append(r)
    extra = [{'source': '/%s%s' % (pre, sub), 'destination': ('/%s%s' % (pre, to)).rstrip('/') or '/', 'permanent': False} for sub, to in REMOVED.items() for pre in ('', 'pt/')]
    v['redirects'] = red[:1] + extra + red[1:]
    json.dump(v, open(p, 'w', encoding='utf-8'), indent=2, ensure_ascii=False)
    gone = [x for x in REMOVED if x not in ('black-friday', 'go/ucf')]      # a promotion may come back, a page for another sport does not
    notes = NOTES + jiujitsu.leftovers(root, skip=LEGAL) + words.unused() + finish.site(root, gone, TODAY)
    if os.environ.get('WORDS_QUIET'):              # while the wording is being written: count the open blocks, do not list them
        own = [n for n in notes if n.startswith('NO OWN WORDING')]; notes = [n for n in notes if n not in own]
        print('blocks still in the gym\'s words:', len(own))
    for n in notes: print('CHECK:', n)
    print(pages, 'pages turned into', BRAND, '| 2 new pages | suite #' + SUITE_NEW, '| phone', PHONE_TO['show'])
