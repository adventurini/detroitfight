#!/usr/bin/env python3
"""The photos of winterspringsjiujitsu.com that detroitfight.com does not have.

Owner, December 31, 2026: "The photos you chose on the wintersprings site do look terrible, and there aren't enough."
Until then the site only had the few photos copied from detroitfight.com that showed no boxing and no gym logo. These
come from the July 2026 shoot, the training video of the same day and the 2026 competition photos (sync/tools/pics.py
says which, and how they were cropped). Kids in photos are fine (owner, December 20, 2026). No gym logo in any of them.

  home     the photo at the top, a photo on each of the four program cards, and the photo wall under "Your Training Room"
  bands    one wide photo under the heading of the pages in BANDS
  walls    the photo walls in WALLS: competition team and academy

It runs in sync/finish.py and again at the end of sync/library.py. A second run changes nothing. To swap a photo, change
its name here. A changed photo needs a new file name, because browsers keep pictures for a year.
CHECK: PICTURES names a page where a photo lost its place.
"""
import html, json, os, re, shutil
from functools import lru_cache
HERE = os.path.dirname(os.path.abspath(__file__)); SRC = os.path.join(HERE, 'assets')
C = 'Calasans Brazilian Jiu Jitsu'
# name: (folder, English text for a reader who cannot see it, the same in Portuguese, the part to keep when cropped)
PHOTOS = {
    'roll-01': ('pics', 'Head Coach and owner Sean Goolsby controlling the back of a training partner at ' + C, 'O professor e proprietário Sean Goolsby nas costas de um parceiro de treino na ' + C, '50% 42%'),
    'gi-choke-01': ('pics', 'Sean Goolsby attacking from the top in a Gi match at an IBJJF tournament', 'Sean Goolsby atacando por cima em uma luta de kimono em um campeonato da IBJJF', '55% 45%'),
    'gi-hand-01': ('pics', 'Sean Goolsby and his opponent shake hands after an IBJJF match', 'Sean Goolsby e o adversário se cumprimentam depois de uma luta da IBJJF', '55% 40%'),
    'class-watch-01': ('pics', 'Sean Goolsby showing a position while students watch from the wall', 'Sean Goolsby mostrando uma posição enquanto os alunos assistem', '50% 40%'),
    'no-gi-01': ('pics', 'Sean Goolsby passing the guard in No Gi training', 'Sean Goolsby passando a guarda no treino sem kimono', '50% 50%'),
    'kids-class-01': ('pics', 'Kids Jiu-Jitsu class with their coaches on the mat', 'Turma de Jiu-Jitsu infantil com os professores no tatame', '50% 60%'),
    'claudio-calasans-01': ('gym', 'Claudio Calasans with Sean Goolsby, who holds a champion belt', 'Claudio Calasans com Sean Goolsby, que segura um cinturão de campeão', '50% 22%'),
    'class-listening-01': ('pics', 'Sean Goolsby and students listening during a Jiu-Jitsu class', 'Sean Goolsby e alunos prestando atenção durante a aula de Jiu-Jitsu', '50% 12%'),
    'sean-portrait-01': ('pics', 'Head Coach and owner Sean Goolsby after training', 'O professor e proprietário Sean Goolsby depois do treino', '50% 35%'),
    'beginners-drill-01': ('pics', 'Two adult students practicing a grip together', 'Dois alunos adultos praticando uma pegada', '40% 35%'),
    'sean-goolsby-kids-01': ('gym', 'Sean Goolsby and a laughing student in a white gi', 'Sean Goolsby e uma aluna de kimono branco dando risada', '50% 40%'),
    'control-01': ('pics', 'Sean Goolsby on top of a training partner during sparring', 'Sean Goolsby por cima de um parceiro durante o sparring', '55% 30%'),
    'standing-01': ('pics', 'Sean Goolsby controlling the arm of a partner from standing', 'Sean Goolsby controlando o braço de um parceiro em pé', '50% 30%'),
    'black-belt-certificates-01': ('gym', 'IBJJF and CBJJ black belt certificates of Sean Goolsby', 'Certificados de faixa preta da IBJJF e da CBJJ de Sean Goolsby', '50% 60%'),
    'team-medals-01': ('pics', 'Sean Goolsby with four students and their medals at the Jiu Jitsu World League Finals', 'Sean Goolsby com quatro alunos e suas medalhas na final da Jiu Jitsu World League', '50% 30%'),
    'champion-belt-01': ('pics', 'Sean Goolsby with the BJJ Stars Confere champion belt', 'Sean Goolsby com o cinturão de campeão do BJJ Stars Confere', '60% 30%'),
    'pan-podium-01': ('pics', 'Sean Goolsby with the silver medal on the podium of the 2026 Pan American No Gi', 'Sean Goolsby com a medalha de prata no pódio do Pan-Americano Sem Kimono de 2026', '40% 60%'),
    'orlando-gold-01': ('pics', 'Sean Goolsby first on the podium of the 2026 Orlando Spring International Open', 'Sean Goolsby em primeiro no pódio do Orlando Spring International Open de 2026', '55% 60%'),
    'hand-raised-01': ('pics', 'A student in a white gi has his hand raised after a win', 'Aluno de kimono branco com o braço erguido depois da vitória', '45% 60%'),
    'coach-medal-01': ('pics', 'Sean Goolsby with a student and his medal', 'Sean Goolsby com um aluno e sua medalha', '50% 25%'),
    'youth-match-01': ('pics', 'Two young competitors in a Gi match at the Jiu Jitsu World League Finals', 'Dois jovens competidores em uma luta de kimono na final da Jiu Jitsu World League', '55% 50%')}
CARDS = ('gi-choke-01', 'no-gi-01', 'sean-goolsby-kids-01', 'claudio-calasans-01')      # in the order of the four cards
HOME_WALL = ('roll-01', 'class-listening-01', 'beginners-drill-01', 'kids-class-01', 'control-01', 'team-medals-01', 'class-watch-01')
WALLS = {'competition-team': ('team-medals-01', 'champion-belt-01', 'hand-raised-01', 'pan-podium-01', 'orlando-gold-01', 'coach-medal-01'),
         'the-gym': ('class-listening-01', 'beginners-drill-01', 'kids-class-01', 'class-watch-01', 'no-gi-01', 'black-belt-certificates-01')}
BANDS = {'jiu-jitsu': 'class-watch-01', 'no-gi-jiu-jitsu': 'no-gi-01', 'beginners-jiu-jitsu': 'class-listening-01', 'kids': 'kids-class-01', 'homeschool': 'kids-class-01', 'self-defense': 'standing-01',
         'our-story': 'champion-belt-01', 'schedule': 'roll-01', 'pricing': 'team-medals-01', 'visit': 'class-watch-01', 'florida-youth-jiu-jitsu-tournaments': 'youth-match-01', 'sean-goolsby-jiu-jitsu': 'sean-portrait-01'}
# the town pages that showed the empty room or the retouched coaching photo: (old photo, new photo)
SWAPS = {'jiu-jitsu-casselberry': ('zebra-mat-area-01', 'class-listening-01'), 'jiu-jitsu-near-ucf': ('zebra-mat-area-01', 'team-medals-01'),
         'jiu-jitsu-oviedo': ('jiu-jitsu-coach-02', 'class-watch-01'), 'jiu-jitsu-winter-park': ('jiu-jitsu-coach-02', 'roll-01')}
CSS = '''<style data-look="pictures">
.pic { display: block; margin: 0; overflow: hidden; background: var(--mat); }
.pic img { display: block; width: 100%; height: 100%; object-fit: cover; }
.pic-band { max-width: 1100px; margin: 0 auto 8px; aspect-ratio: 16 / 8; }
.program-card .pic { margin: -48px -32px 28px; aspect-ratio: 4 / 3; }
.pic-wall { display: grid; grid-template-columns: repeat(4, 1fr); grid-auto-rows: clamp(130px, 16vw, 205px); grid-auto-flow: dense; gap: 10px; margin: 28px 0 24px; }
.pic-wall .pic:first-child { grid-column: span 3; grid-row: span 2; }
.pic-wall .pic-tall { grid-row: span 2; }
.pic-wall .pic-wide { grid-column: span 2; grid-row: span 2; }
.pic-six { grid-template-columns: repeat(3, 1fr); grid-auto-rows: clamp(150px, 22vw, 290px); max-width: 1140px; margin: 8px auto 24px; padding: 0 20px; }
.pic-six .pic:first-child { grid-column: span 2; }
.section .pic-six { margin-top: 28px; padding: 0; }
@media (max-width: 1199px) and (min-width: 769px) { .program-card .pic { aspect-ratio: 16 / 10; } }
@media (max-width: 768px) {
.pic-band { aspect-ratio: 4 / 3; margin-bottom: 0; }
.pic-wall { grid-template-columns: repeat(2, 1fr); grid-auto-rows: auto; gap: 8px; }
.pic-wall .pic { height: 43vw; }
.pic-wall .pic-tall { height: calc(86vw + 8px); }
.pic-wall .pic:first-child, .pic-wall .pic-wide, .pic-six .pic:last-child { grid-column: 1 / -1; grid-row: auto; height: 58vw; }
}
</style>
'''
NOTES = []


def jpeg(path):
    """Width and height from the header of a JPEG, so the build needs nothing but Python."""
    b = open(path, 'rb').read(); i = 2
    while i < len(b):
        kind, size = b[i + 1], int.from_bytes(b[i + 2:i + 4], 'big')
        if 0xC0 <= kind <= 0xCF and kind not in (0xC4, 0xC8, 0xCC): return int.from_bytes(b[i + 7:i + 9], 'big'), int.from_bytes(b[i + 5:i + 7], 'big')
        i += 2 + size
    raise ValueError('not a JPEG: ' + path)


@lru_cache(None)
def sizes(name):
    """Width and height of the photo and the WebP widths there are. Read from the files, so nothing is typed twice."""
    d = os.path.join(SRC, 'images', PHOTOS[name][0]); f = os.path.join(d, name + '.jpg')
    w, h = jpeg(f)
    return w, h, sorted(int(m[1]) for m in (re.fullmatch(re.escape(name) + r'-(\d+)\.webp', x) for x in os.listdir(d)) if m)


def srcset(name): return ', '.join('/images/%s/%s-%d.webp %dw' % (PHOTOS[name][0], name, w, w) for w in sizes(name)[2])


def pic(name, lang, cls, size, first=False):
    folder, en, pt, keep = PHOTOS[name]; w, h, _ = sizes(name)
    load = 'fetchpriority="high" decoding="async"' if first else 'loading="lazy" decoding="async"'
    return ('<picture class="pic%s"><source type="image/webp" sizes="%s" srcset="%s"><img src="/images/%s/%s.jpg" width="%d" height="%d" %s style="object-position: %s" alt="%s"></picture>'
            % (cls and ' ' + cls, size, srcset(name), folder, name, w, h, load, keep, html.escape(pt if lang == 'pt' else en, quote=True)))


def wall(names, lang, six=False):
    shape = {} if six else {3: 'pic-tall', 4: 'pic-wide'}
    return '<!--pic--><div class="pic-wall%s">\n%s\n</div><!--/pic-->' % (' pic-six' if six else '', '\n'.join(pic(n, lang, shape.get(i, ''), '(max-width: 768px) %s, %s' % (('100vw', '860px') if i == 0 else ('50vw', '600px' if shape.get(i) == 'pic-wide' else '380px'))) for i, n in enumerate(names)))


def home(name, s, lang):
    old = re.search(r'(?s)<picture class="hero-media">.*?</picture>', s)
    if not old: NOTES.append('PICTURES %s: no photo at the top' % name); return s
    top = pic('roll-01', lang, '', '(min-width: 1000px) 59vw, 100vw', True).replace('class="pic"', 'class="hero-media"')
    s = s.replace(old[0], top, 1)
    s, n = re.subn(r'(?s)<link rel="preload" as="image"[^>]*>', '<link rel="preload" as="image" type="image/webp" fetchpriority="high" imagesizes="(min-width: 1000px) 59vw, 100vw"\nhref="/images/pics/roll-01-720.webp"\nimagesrcset="%s">' % srcset('roll-01'), s, count=1)
    if not n: NOTES.append('PICTURES %s: the early load of the top photo is gone' % name)
    i = iter(CARDS)
    s, n = re.subn(r'(<div class="program-card">\n)(<a [^>]*class="card-link"[^>]*></a>\n)?', lambda m: m[1] + (m[2] or '') + '<!--pic-->' + pic(next(i), lang, '', '(max-width: 768px) 100vw, (max-width: 1199px) 50vw, 290px') + '<!--/pic-->', s, count=4)
    if n != 4: NOTES.append('PICTURES %s: %d program cards, 4 expected' % (name, n))
    s, n = re.subn(r'(?s)<div class="proof-strip">.*?</div>', lambda m: wall(HOME_WALL, lang), s, count=1)
    if not n: NOTES.append('PICTURES %s: no place for the photo wall' % name)
    return s


def page(name, s):
    lang = 'pt' if name.startswith('pt/') else 'en'; slug = name[3:-5] if lang == 'pt' else name[:-5]
    if slug in SWAPS:
        old, new = SWAPS[slug]; swap = pic(new, lang, '', '(max-width: 960px) 92vw, 560px').replace('<picture class="pic">', '<picture>')
        at = s.find('<main'); m = re.compile(r'(?s)<picture\b[^>]*>(?:(?!</picture>).)*?/%s\.jpg(?:(?!</picture>).)*?</picture>' % re.escape(old)).search(s, at)
        if m: s = s[:m.start()] + swap + s[m.end():]
        elif '/%s.jpg' % new not in s: NOTES.append('PICTURES %s: %s is not on the page any more' % (name, old))
        return s
    if slug not in BANDS and slug not in WALLS and slug != 'index': return s
    if '<!--pic-->' in s and 'data-look="pictures"' in s: return s
    if slug == 'index': s = home(name, s, lang)
    elif slug == 'the-gym':
        m = re.search(r'(?s)(<section class="section gym-gallery"[^>]*>.*?</h2>)(.*?)(</section>)', s)
        if not m: NOTES.append('PICTURES %s: no photo section' % name); return s
        s = s[:m.end(1)] + '\n' + wall(WALLS[slug], lang, True) + '\n' + s[m.start(3):]
    else:
        at = s.find('</section>', s.find('<section class="sub-hero'))
        if at < 0 or '<section class="sub-hero' not in s: NOTES.append('PICTURES %s: no heading to put a photo under' % name); return s
        at += len('</section>')
        new = wall(WALLS[slug], lang, True) if slug in WALLS else '<!--pic-->' + pic(BANDS[slug], lang, 'pic-band', '(max-width: 768px) 100vw, 1100px', True) + '<!--/pic-->'
        s = s[:at] + '\n' + new + s[at:]
    return s.replace('</head>', CSS + '</head>', 1) if 'data-look="pictures"' not in s else s


def site(root):
    NOTES.clear(); used = set()
    for d, dirs, fs in os.walk(root):
        dirs[:] = [x for x in dirs if x not in ('.git', '.github', 'sync', 'images', 'fonts', 'favicon', 'api', 'calendar')]
        for f in fs:
            if not f.endswith('.html') or f.startswith('google'): continue
            p = os.path.join(d, f); name = os.path.relpath(p, root).replace(os.sep, '/'); s = open(p, encoding='utf-8').read(); new = page(name, s)
            if new != s: open(p, 'w', encoding='utf-8', newline='').write(new)
            used |= {(a, b) for a, b in re.findall(r'/images/(pics|gym)/([\w-]+?\.(?:jpg|webp))', new)}
    for a, b in used:                                        # a photo that only a resource page uses is put back here
        t = os.path.join(root, 'images', a, b); o = os.path.join(SRC, 'images', a, b)
        if not os.path.exists(t) and os.path.exists(o): os.makedirs(os.path.dirname(t), exist_ok=True); shutil.copyfile(o, t)
    return list(NOTES)
