#!/usr/bin/env python3
"""The home page of winterspringsjiujitsu.com, laid out like a magazine.

Owner, January 1, 2027, after he was shown three home pages (film, fight poster, magazine): "I like the video of film, and
the rest of the design of magazine. Can you just pull the red color. Use our three colors with the primary color being
white. Black and white as the main 2 colors. With accents of our green color."

The page arrives with its words from the stages before this one (sync/words, sync/calasans.py) and its photos from
pictures.py. This file takes those words apart and sets them again, so a change of wording never has to be made here:
  cover      the film with the white crest in its corner and the heading, then the bar for the free class. Owner, January 1,
             2027: "The front page should have the Calasans logo over the video somewhere it doesn't interfere with the
             video. Not the word Calasans". The crest was tested against every shot of the film
  lead       the first paragraph, large
  index      the four programs as rows
  lineage    Sean in profile next to the story
  record     his titles on black, with the medal count (competition-team has the table with all 22)
  coaches    Sean and Paulo arrive with their words. Xavier Torres is added here (owner, January 1, 2027: "Xavier should also
             be on this page as a Blackbelt teacher of the gym"). SHEET sets the three of them, on the home pages only
  the rest   photo wall, reviews, hours, membership, questions: the same markup, set by modern.css
  back       the last call, on the green of the mats
The film is 11 seconds of Sean's IBJJF matches without sound (sync/tools/magazine.py). It loads after the page, stands still
for people who ask their phone for less motion or less data, and has a button to stop it.
CHECK: COVER names a part of the home page that could not be found.
"""
import html, re
T = {'en': dict(where='Winter Springs, Florida', stop='Pause', play='Play', film='Sean Goolsby during a Gi match at an IBJJF tournament', profile='Sean Goolsby in profile',
                count='IBJJF medals for Sean Goolsby from 2024 to 2026.', hand='Sean Goolsby and his opponent shake hands after an IBJJF match', sean='Sean Goolsby in a black rash guard after a No Gi match',
                xavier=('Xavier Torres, second degree black belt in Jiu-Jitsu', 'Coach', 'A second degree black belt in <span class="nb">Jiu-Jitsu</span> with 18 years of training and 10 of coaching. He teaches the adult classes.')),
     'pt': dict(where='Winter Springs, Flórida', stop='Pausar', play='Continuar', film='Sean Goolsby em uma luta de kimono em um campeonato da IBJJF', profile='Sean Goolsby de perfil',
                count='medalhas da IBJJF para Sean Goolsby, de 2024 a 2026.', hand='Sean Goolsby e o adversário se cumprimentam depois de uma luta da IBJJF', sean='Sean Goolsby de rash guard preta depois de uma luta sem kimono',
                xavier=('Xavier Torres, faixa preta de segundo grau em Jiu-Jitsu', 'Professor', 'Faixa preta de segundo grau em <span class="nb">Jiu-Jitsu</span>, com 18 anos de treino e 10 como professor. Dá aula para adultos.'))}
MEDALS = '22'      # the rows of Sean in the table of competition-team. check() compares them on every build
# a title of Sean's as it stands in the list, split in two for the table: what it is, and the result in green
SPLIT = {'IBJJF Black Belt': ('IBJJF', 'Black Belt'), 'European No Gi Champion': ('European No Gi', 'Champion'), 'Pan American Champion of 2026': ('2026 Pan American', 'Gold'),
         'Silver medalist of the Pan American No Gi in 2026': ('2026 Pan American, No Gi', 'Silver'), 'Ranked on the AJP Tour': ('AJP Tour', 'Ranked'), 'Team: Esporte Dez / Instituto Calasans Camargo': ('Team', 'Esporte Dez / Instituto Calasans Camargo'),
         'Faixa Preta pela IBJJF': ('IBJJF', 'Faixa Preta'), 'Campeão Europeu No Gi': ('Europeu No Gi', 'Campeão'), 'Campeão Pan Americano de 2026': ('Pan Americano de 2026', 'Ouro'),
         'Medalhista de prata do Pan Americano Sem Kimono de 2026': ('Pan Americano Sem Kimono de 2026', 'Prata'), 'Posição no ranking do AJP Tour': ('AJP Tour', 'No ranking')}
# three coaches: on a phone the third one has a row of his own, photo next to words; on a wide screen they stand side by side.
# modern.py puts this after modern.css on the two home pages
SHEET = '''@media (max-width: 899px) {
.coach-teaser:nth-child(3) { grid-column: 1 / -1; display: grid; grid-template-columns: calc(50% + 2px) minmax(0, 1fr); grid-template-rows: auto auto minmax(0, 1fr); border-left: 0; border-top: 2px solid #000; padding-bottom: 0; }
.coach-teaser:nth-child(3) picture { display: block; grid-column: 1; grid-row: 1 / span 3; border-right: 2px solid #000; }
.coach-teaser:nth-child(3) h3, .coach-teaser:nth-child(3) p { grid-column: 2; }
.coach-teaser:nth-child(3) img { height: 100%; min-height: 66vw; margin: 0; border-bottom: 0; }
.coach-teaser:nth-child(3) h3 { padding-top: 16px; }
.coach-teaser:nth-child(3) .body-text { padding-bottom: 20px; }
}
@media (min-width: 900px) {
.coach-teaser-grid { grid-template-columns: repeat(3, 1fr); }
.coach-teaser h3 { font-size: clamp(60px, 6.6vw, 170px); }
}
'''
NOTES = []


def section(s, name, need=True):
    """Start and end of the section with this class."""
    m = re.search(r'<section [^>]*class="[^"]*\b%s\b[^"]*"[^>]*>' % name, s)
    if not m:
        if need: NOTES.append('COVER: no %s' % name)
        return None
    return m.start(), m.end(), s.index('</section>', m.end())


def cover(s, t, lang):
    at = section(s, 'hero')
    if not at: return s
    a, b, c = at; h = s[b:c]
    eyebrow = re.search(r'(?s)<p class="hero-eyebrow">(.*?)</p>', h); h1 = re.search(r'(?s)<h1[^>]*>(.*?)</h1>', h); text = re.search(r'(?s)<p class="body-text">.*?</p>', h); links = re.findall(r'(?s)<a [^>]*class="btn [^"]*"[^>]*>.*?</a>', h)
    if not (eyebrow and h1 and text and len(links) == 2): NOTES.append('COVER: the words at the top changed shape'); return s
    new = ('<section id="home" class="hero cover">\n<div class="film">\n'
           '<picture class="film-still"><source media="(min-width: 900px)" type="image/webp" srcset="/images/film/win-01-wide.webp"><source type="image/webp" srcset="/images/film/win-01-tall.webp"><img src="/images/film/win-01-wide.jpg" width="1280" height="800" fetchpriority="high" decoding="async" alt="%s"></picture>\n'
           '<video muted loop playsinline preload="none" aria-hidden="true" tabindex="-1" data-tall="/images/film/win-01-tall.mp4" data-wide="/images/film/win-01-wide.mp4"></video>\n'
           '<button class="film-stop" type="button" data-play="%s" hidden>%s</button>\n<img class="film-crest" src="/images/calasans-brazilian-jiu-jitsu-logo.svg" width="254" height="141" alt="%s">\n<h1><span>%s</span></h1>\n</div>\n%s\n</section>\n\n<section class="lead">\n%s\n%s\n'
           % (t['film'], t['play'], t['stop'], eyebrow[1].strip(), h1[1].strip(), links[0].replace('class="btn btn-primary"', 'class="btn btn-primary go"'), text[0], links[1]))
    s = s[:a] + new + s[c:]
    s = re.sub(r'(?s)<link rel="preload" as="image"[^>]*>', '<link rel="preload" as="image" type="image/webp" fetchpriority="high" media="(max-width: 899px)" href="/images/film/win-01-tall.webp">\n'
               '<link rel="preload" as="image" type="image/webp" fetchpriority="high" media="(min-width: 900px)" href="/images/film/win-01-wide.webp">', s, count=1)
    return s.replace('<div class="nav-inner">', '<div class="nav-inner"><span class="nav-where">%s</span>' % t['where'], 1)


def programs(s):
    """The name of a program in two sizes: the words that tell them apart are large, "Jiu-Jitsu" is small."""
    def one(m):
        words = ' '.join(re.sub(r'<[^>]+>', ' ', m[2]).split())
        if words.endswith(' Jiu-Jitsu'): words = '%s <small>Jiu-Jitsu</small>' % words[:-10]
        elif words.startswith('Jiu-Jitsu '): words = '<small>Jiu-Jitsu</small> %s' % words[10:]
        return m[1] + words + m[3]
    return re.sub(r'(?s)(<h2 class="card-title">)(.*?)(</h2>)', one, s)


def lineage(s, t, lang, pic):
    at = section(s, 'home-story')
    if not at: return s
    a, b, c = at; h = s[b:c]
    title = re.search(r'(?s)<h3 class="credential-title">(.*?)</h3>\s*<ul>(.*?)</ul>', h); card = h.find('<div class="credential-card">')
    if not title: NOTES.append('COVER: no list of titles'); return s
    rows = []
    for li in re.findall(r'(?s)<li>(.*?)</li>', title[2]):
        words = re.sub(r'<[^>]+>', '', li).strip(); two = SPLIT.get(html.unescape(words)); link = re.match(r'(?s)(<a [^>]*>).*?</a>$', li.strip())
        if two: rows.append('<li><b>%s</b> <span>%s</span></li>' % ((link[1] + two[0] + '</a>') if link else two[0], two[1]))
        elif ': ' in words and not link: rows.append('<li><b>%s</b> <span>%s</span></li>' % tuple(words.split(': ', 1)))
        else: rows.append('<li><b>%s</b></li>' % li.strip())
    story = h[:card].rstrip()
    face = '<picture class="face"><source type="image/webp" sizes="(min-width: 900px) 50vw, 100vw" srcset="/images/pics/cut-profile-01-560.webp 560w, /images/pics/cut-profile-01-926.webp 926w"><img src="/images/pics/cut-profile-01.png" width="926" height="1130" loading="lazy" decoding="async" alt="%s"></picture>' % t['profile']
    page = ('/pt' if lang == 'pt' else '') + '/competition-team'
    new = s[a:b] + '\n' + face + story + '\n</div>\n</section>\n\n<!-- Record -->\n<section class="record">\n<div class="count"><a class="n" href="%s">%s</a>\n<p>%s</p></div>\n<div class="titles">\n<h2>%s</h2>\n<ul>\n%s\n</ul>\n</div>\n</section>\n\n<figure class="spread">%s</figure>\n' % (
        page, MEDALS, t['count'], title[1], '\n'.join(rows), pic('gi-hand-01', lang, '', '100vw'))
    end = c + len('</section>')
    return s[:a] + new + s[end:]


def coaches(s, t):
    """Xavier Torres after Paulo Games. Does nothing if he already arrives with the page from detroitfight.com."""
    at = section(s, 'home-coaches')
    if not at: return s
    a, b, c = at
    if 'Xavier Torres' in s[b:c]: return s
    m = re.search(r'(?s)(<div class="coach-teaser-grid">.*</div>\n)(</div>\n<p [^>]*><a href="[^"]*/coaches")', s[b:c])
    if not m: NOTES.append('COVER: no place for Xavier Torres among the coaches'); return s
    alt, title, text = t['xavier']
    card = ('<div class="coach-teaser">\n<picture><source type="image/webp" sizes="(min-width: 900px) 34vw, 50vw" srcset="/images/Xavier_profile-480.webp 480w, /images/Xavier_profile-720.webp 720w, /images/Xavier_profile-880.webp 880w">'
            '<img src="/images/Xavier_profile.jpg" width="880" height="1173" loading="lazy" decoding="async" alt="%s"></picture>\n<h3>Xavier Torres</h3>\n<p class="coach-teaser-title">%s</p>\n<p class="body-text">%s</p>\n</div>\n' % (alt, title, text))
    return s[:b + m.end(1)] + card + s[b + m.end(1):]


def back(s, t, need=True):
    """Sean on the green of the last call. Pages other than the home page may not have one."""
    at = section(s, 'final-cta', need)
    if not at: return s
    a, b, c = at
    face = '<picture class="face"><source type="image/webp" sizes="(min-width: 900px) 50vw, 110vw" srcset="/images/pics/cut-sean-01-600.webp 600w, /images/pics/cut-sean-01-1000.webp 1000w"><img src="/images/pics/cut-sean-01.png" width="1000" height="1203" loading="lazy" decoding="async" alt="%s"></picture>\n' % t['sean']
    return s[:b] + '\n' + face + s[b:].lstrip('\n')


JS = ("<script data-modern>(function(){var v=document.querySelector('.film video'),b=document.querySelector('.film-stop');if(!v||!b)return;"
      "var still=matchMedia('(prefers-reduced-motion: reduce)').matches||(navigator.connection&&navigator.connection.saveData),stop=b.textContent,play=b.dataset.play,by=false;"
      "function start(){if(!v.src)v.src=matchMedia('(min-width: 900px)').matches?v.dataset.wide:v.dataset.tall;var p=v.play();if(p&&p.catch)p.catch(function(){b.textContent=play})}"
      "v.addEventListener('playing',function(){v.classList.add('on');b.textContent=stop});v.addEventListener('pause',function(){b.textContent=play});"
      "b.hidden=false;if(still)b.textContent=play;b.addEventListener('click',function(){if(v.paused){by=false;start()}else{by=true;v.pause()}});"
      "function go(){if(!still)start();if('IntersectionObserver' in window)new IntersectionObserver(function(e){if(still||by||!v.src)return;if(e[0].isIntersecting)start();else v.pause()}).observe(v)}"
      "if(document.readyState==='complete')go();else addEventListener('load',go)})();</script>\n")


def home(s, lang, pic):
    if 'class="hero cover"' in s: return s
    s = s.replace('setTimeout(loadChat, 5000)', 'setTimeout(loadChat, 1500)')      # the chat bubble comes up soon after the page, also for someone who does not scroll
    t = T[lang]; s = back(coaches(lineage(programs(cover(s, t, lang)), t, lang, pic), t), t)
    return s.replace('<body>', '<body class="front">', 1).replace('</body>', JS + '</body>', 1)


def check(table):
    """The number on the home page is the number of Sean's rows in the table."""
    n = len(re.findall(r'(?s)<tr[^>]*>(?:(?!</tr>).)*?Sean Goolsby(?:(?!</tr>).)*?</tr>', table))
    if str(n) != MEDALS: NOTES.append('COVER: %s medals on the home page, %d in the table of competition-team' % (MEDALS, n))
