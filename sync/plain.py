#!/usr/bin/env python3
"""Takes out the lines that describe the page, and every bullet point.

Owner, January 1, 2027, with a photo of the Claudio Calasans page ("A Source for Every Title", "Gold medals only, newest first.
Each row links to where the result is reported."): "We shouldn't be describing what we are displaying anywhere on the website.
Also get rid of all the bullet points on the website as they are off center." The same hour Sean asked for a light gray
background and said the site "just seems a little cluttered overall".

What goes:
  labels     the small line above a heading ("A Look Inside", "FAQ for Oviedo"). KEEP lists the few that state a fact
  lines      sentences that only say what a page, a list or a table shows, where it was read or how it is sorted (CUTS)
  captions   the line under a photo or a screenshot, when all it does is say what is in it
  dots       the dots between links become space, the dots between words become commas
The markers of the lists are switched off in modern.css.

What stays: how to use a search, what is not official, what can change, prices, dates, and the links to the official rules and
charts. Page titles, descriptions, headings (but for the few in CUTS) and the alternative text of photos stay as well.

It runs at the end of modern.py on every page, so the Monday refresh of the tournament pages cannot bring a line back. A second
run changes nothing. An answer in a list of questions is changed in the page data too, so both keep saying the same.
CHECK: PLAIN names a page where a line of this kind is left or came back: give it an entry in CUTS.
"""
import re
KEEP = re.compile(r'^(?:\d{4}$|March 16|16 a 21|Head Coach|Professor Principal|Black Belt in Three|Faixa Preta em Três|No Card Needed|Sem Cartão)')
LABEL = re.compile(r'(?s)[ \t]*<(p|div|span) class="(?:section-tag|hero-eyebrow|card-tag|discipline-tag)"[^>]*>(.*?)</\1>\n?')
# (what the page says, what it says instead). Plain text or a pattern that starts with "re:". Order matters: longer lines first
CUTS = [
    # Claudio Calasans, competition team, coaches
    ('Gold medals only, newest first. Each row links to where the result is reported.', ''),
    ('Só medalhas de ouro, da mais recente para a mais antiga. Cada linha leva à página que registra o resultado.', ''),
    ('Titles won by Claudio Calasans, newest first. Each Source link opens the page that reports the result.', 'Titles won by Claudio Calasans'),
    ('Títulos de Claudio Calasans, do mais recente para o mais antigo. Cada link de fonte abre a página que registra o resultado.', 'Títulos de Claudio Calasans'),
    ('Every row in the table links to the official record. ', ''), ('Cada linha da tabela leva ao registro oficial. ', ''),
    (' They appear here from the most recent back, as his athlete page showed them on November 6, 2026.', ''),
    (' Elas aparecem aqui da mais recente para a mais antiga, conforme a página de atleta dele em 6 de novembro de 2026.', ''),
    (r're:\s*<p class="results-scroll-hint">.*?</p>', ''),
    ('Competition results of Calasans Brazilian Jiu Jitsu, year by year from the most recent. Every Source link leads to the official IBJJF record.', 'Competition results of Calasans Brazilian Jiu Jitsu'),
    ('Resultados de competição da Calasans Brazilian Jiu Jitsu, ano a ano a partir do mais recente. Cada link de Fonte leva ao registro oficial da IBJJF.', 'Resultados de competição da Calasans Brazilian Jiu Jitsu'),
    ('New results go up after every event. Competitors, send', 'Competitors, send'), ('Os novos resultados entram depois de cada evento. Se você compete', 'Se você compete'),
    ('These IBJJF results come from his athlete page, as it stood on November 6, 2026:', 'IBJJF results:'), ('Estes resultados da IBJJF vêm da página de atleta dele, consultada em 6 de novembro de 2026:', 'Resultados na IBJJF:'),
    ('<span class="chk">✓</span>', ''),
    # beginners, schedule, towns, 404
    ('This page covers how your first class goes, what to pack and how beginners move forward.', 'There are beginners in every class, and your first one is free.'),
    ('Esta página é para quem nunca pisou num tatame. Ela mostra o roteiro da primeira aula, o que pôr na mochila e de que jeito o iniciante progride.', 'Nunca pisou num tatame? Comece aqui. Toda turma tem iniciantes, e a primeira aula é de graça.'),
    (r're:\s*<p class="body-text">Kids Jiu-Jitsu · Jiu-Jitsu in the Gi · Jiu-Jitsu No Gi</p>', ''), (r're:\s*<p class="body-text">Jiu-Jitsu Infantil · Jiu-Jitsu com Kimono · Jiu-Jitsu sem Kimono</p>', ''),
    (r're:There is a page for (<a [^>]*>[^<]*</a>)( as well)?\.', r'See \1.'), (r're:(<a [^>]*>)The whole coaching staff</a> is one click away\.', r'\1Meet all the coaches</a>.'),
    ('Every distance here is measured in a straight line. Schools appear only as landmarks for distance, and Calasans Brazilian Jiu Jitsu has no affiliation with any school.', 'Distances in a straight line. Calasans Brazilian Jiu Jitsu has no affiliation with any school.'),
    ('As distâncias desta página são calculadas em linha reta. Escolas entram apenas como ponto de referência, e a Calasans Brazilian Jiu Jitsu não tem ligação com nenhuma delas.', 'Distâncias em linha reta. A Calasans Brazilian Jiu Jitsu não tem ligação com nenhuma escola.'),
    (' These are the places most visitors go next.', ''),
    ('Kids classes are marked in green. ', ''), ('As aulas infantis aparecem em verde. ', ''),
    (r're:We wrote a Jiu-Jitsu page for (?=<a )', 'See '),
    # guides
    ('Below is what differs between them, and the reason most people train both in the end.', 'Most people train both in the end.'), ('Abaixo está o que muda de uma para a outra e o motivo de quase todo mundo acabar treinando as duas.', 'Quase todo mundo acaba treinando as duas.'),
    ('Each step is laid out below for homeschool families in Seminole County who plan to pay for Jiu-Jitsu as physical education with scholarship funds.', 'For homeschool families in Seminole County who plan to pay for Jiu-Jitsu as physical education with scholarship funds.'),
    ('Abaixo está cada etapa para as famílias de homeschool do condado de Seminole que querem pagar o Jiu-Jitsu como educação física com os fundos da bolsa.', 'Para as famílias de homeschool do condado de Seminole que querem pagar o Jiu-Jitsu como educação física com os fundos da bolsa.'),
    (' This is a fair comparison, so you can choose the one that suits your child.', ''), (' A comparação abaixo é honesta, para você escolher a que combina com o seu filho.', ''),
    # summer camp, Pans, parents, visitors, technique library
    ('Each one goes on this page once it is decided.', ''), ('Cada item entra nesta página assim que for decidido.', ''),
    ('Which day your belt fights, how parking works at Silver Spurs Arena, and where to train that week.', 'At Silver Spurs Arena, about 25 miles from our mats in a straight line.'),
    (r're:Em que dia a sua faixa luta[^<]*', 'Na Silver Spurs Arena, a cerca de 40 km do nosso tatame em linha reta.'),
    ('What happens on the day, what to ask before you pay, and which events in Florida have kids divisions.', 'Talk to the coach who sees your child on the mat, then pick the event together.'),
    ('This list comes from our Florida tournament calendar. It shows only events where the organizer says kids or teens can enter. Others may have kids divisions too, so check the event page.', ''),
    (r're:This list comes from our (<a [^>]*>)Florida tournament calendar</a>\. It shows only events where the organizer says kids or teens can enter\. Others may have kids divisions too, so check the event page\.', r'Other events may have kids divisions too. See the \1Florida tournament calendar</a>.'),
    (' We list only what each one says on its own website.', ''), (' We add academies only from their own page.', ''),
    ('Short videos from our mats, sorted by the problem they solve. ', ''),
    # the tournament lists
    ('Every upcoming Brazilian Jiu-Jitsu and submission grappling event in Florida that we could confirm with the organizer, with the date, the real venue city and the registration link. The big championships outside Florida have their own view.', 'Find your next Brazilian Jiu-Jitsu or submission grappling event in Florida.'),
    ('Todos os próximos eventos de Jiu-Jitsu e grappling na Flórida que conseguimos confirmar com o organizador, com a data, a cidade real do local e o link de inscrição. Os grandes campeonatos fora da Flórida têm uma lista própria.', 'Encontre o seu próximo evento de Jiu-Jitsu ou grappling na Flórida.'),
    (r're:\s*<p class="body-text"[^>]*>(?:We read the organizers themselves: Smoothcomp|Lemos os próprios organizadores: Smoothcomp)[^<]*</p>', ''),
    (r're:(<h2 id="src-heading">)[^<]*', lambda m: m[1] + ('Distâncias' if PT[0] else 'Distances')),
    ('Results with a source for every medal.', 'Our medals since 2024.'), ('Resultados com a fonte de cada medalha.', 'As nossas medalhas desde 2024.'),
    (' are on the list today.', '.'),
    (r're:Every name links to the page where you register\. Florida is the list we know best: it has (<a [^>]*>)a calendar of its own</a>, checked every Monday\.', r"A tournament can move or sell out. Open the organizer's page before you book a trip. Competing in Florida? See the \1Florida calendar</a>."),
    ('Which tournaments are on this list?', 'Who runs Jiu-Jitsu tournaments in the United States?'),
    (r're:(\d+ tournaments in \d+ states[^.<"]*?as of [A-Z][a-z]+ \d+, \d{4}\.) We read the public list on Smoothcomp, where most organizers take registrations, among them ([^.]*)\. (The IBJJF[^.]*?) we read on their own sites\. Florida comes from our own calendar\.',
     r'\3 each keep a calendar on their own site. \2 take registrations on Smoothcomp. We have \1'),
    (r"re: You get every tournament on our list there, soonest first, each with a link to the organizer(?:'|&#x27;)s own page, where you register\.", ''),
    ('in the search on this page and set', 'in the search and set'),
    # rules, weights, sizes
    (r"re: Here is what (?:is legal|each one allows)[^.<]*\.", ''),
    ('No Gi only. Which submissions are legal at your age and skill level, the weight classes, and how the points work.', 'No Gi only, with a very open list of submissions.'),
    ('Which submissions are legal at your belt and age, every weight class in pounds, and what changed on January 1, 2027.', 'Rules Book 7.0 is in force from January 1, 2027.'),
    ('Which submissions are legal at your belt and age, the weight classes, and how the amateur Opens differ from the professional show.', 'Amateur tournaments with points and brackets.'),
    ('No. This page covers the Opens that anyone can enter. The World', 'No. Anyone can enter the Opens. The World'),
    (' Each page links to the real one.', ''), ('It changes your weight classes, which are under the chart.', 'It changes your weight classes.'),
    (' Every chart is below: men, women, juveniles and kids, in the Gi and No Gi.', ''), (' Every chart is below, with rash guard and belt size charts.', ''),
    (r"re:This is our summary of the organizers(?:'|&#x27;) charts, in pounds\. Each one links to the organizer(?:'|&#x27;)s own page\.", "All weights are in pounds. The organizer's own chart has the final word."),
    ('Each of the eight organizers on this page prints its own chart', 'Each organizer prints its own chart'), (' The search at the top of this page reads all of them for you.', ''),
    (r're: The size finder at the top of this page reads the charts of \d+ brands at once\.', ''),
    (r"re:We read each chart on the brand(?:'|&#x27;)s own site and link to it\. ", ''),
    (r're:\s*<p class="body-text">The Gameness page also prints hip and height for youth sizes\.[^<]*</p>', ''),
    ('Brands Not on This Page Yet', 'More Brands'), (r"re:\s*<p class=\"body-text\">We only print a chart we could read as text on the brand(?:'|&#x27;)s own site\.[^<]*</p>", ''),
    (' Its sizing page names a chart, but no chart came through as text. Shoyoroll says', ' Shoyoroll says'), (' Its size guide page did not open for our reader.', ''), (' Its gi pages show the chart as a picture. Hayabusa', ' Hayabusa'),
    (' Its chart loads without numbers for our reader.', ''), (r"re: The men(?:'|&#x27;)s and women(?:'|&#x27;)s charts are pictures\.", ''), (' The adult chart is a grid we could not read as text.', ''),
    (r're:(<p class="ls-n">)Read on the page of the (<a [^>]*>)', r'\1Official chart: \2'), (r're:(<p class="ls-n">)Read on (<a [^>]*>)', r'\1Official chart: \2'),
    (" Those charts were not on its size page as text when we read it.", ''),
    (r're:Every result with its source is on the (<a [^>]*>competition team page</a>)\. The official record is his (<a [^>]*>IBJJF athlete page</a>)\.', r'See the \1 and his \2.'),
    (r're:Our (<a [^>]*>)tournament rules pages</a> show which submissions are legal at each age, and every weight class for kids, for ', r'\1Rules and weight classes by organizer</a>: '),
    (r're:These facts come from (<a [^>]*>its event page</a>), read on [^,<]*, 20\d\d, and that page has the final word\.', r'For any change, see \1.'),
    (r're:Os dados vêm da (<a [^>]*>página oficial</a>), lida em [^,<]*, e é ela que vale\.', r'Para qualquer mudança, veja a \1.'),
    ('Temos uma página de Jiu-Jitsu para <a', 'Veja <a'),
    (r're:>Read on (?=[A-Z][a-z]+ \d)', '>Last checked '),
    (r"re:<li>We read this chart on the gi pages of Venum(?:'|&#x27;)s European store[^<]*</li>", ''), (r're:Read on the page of the ', 'For the '),
    (r're: Its page has two misprints at [^<]*?, which we read as 3 feet 10 inches\.', ''), (r're:Fuji prints the C00 height as [^<]*?We read the second number as 4 feet\. ', ''), ('On the charts we read, an A2', 'An A2'),
    (r're:From the (<a [^>]*>arena parking page</a>), read on [^.]*\.', r'See the \1.'), (r're:Fonte: (<a [^>]*>página de estacionamento da arena</a>), lida em [^.]*\.', r'Veja a \1.'),
    (r're:Há (?:também )?(<a [^>]*>)uma página para ', r'Veja \1Jiu-Jitsu para '),
    # where it comes from: the links to the official pages stay, with the day of the last check
    (r're:We read the (?:organizers|brands) themselves, not other blogs\. (?:Last read|Read) on ', 'Last checked '),
    (r"re:Dates and towns: the organizers(?:'|&#x27;) own pages, last read on ([^.]*)\. Where a town or a ZIP code is: GeoNames", r'Last checked \1. Map data: GeoNames'),
    # under photos and screenshots
    (r're:<figcaption>(?:An assigned drill with|The training log adds|Notes tied to|Head Coach and owner Sean Goolsby with a student|Notas ligadas|O diário soma|Um drill com|O professor principal e proprietário Sean Goolsby com uma)[^<]*</figcaption>', ''),
    ('A session report. The names and records on this page are sample data from the Enkashi demo.', 'Sample data from the Enkashi demo.'),
    ('Relatório de uma aula. Os nomes e registros desta página são dados de exemplo da demonstração do Enkashi.', 'Dados de exemplo da demonstração do Enkashi.'),
    ('Head Coach and owner Sean Goolsby at an IBJJF event. He is the 2026', 'Sean Goolsby is the 2026'), ('O professor principal e proprietário Sean Goolsby em um evento da IBJJF. Ele é o campeão', 'Sean Goolsby é o campeão'),
]
# lines of this kind that must not come back
LEFT = re.compile(r'(?i)(each row|every row|newest first|each source link|this page covers|(?:is|are) laid out below|every chart is below|sorted by the|a source for every|we read the (?:organizers|brands)|on this list\?|cada linha (?:leva|da tabela)|mais recente para a mais antiga|uma fonte para cada|abaixo está|ela mostra o)')
PT = [False]
NOTES = []


# Google weighs a heading more than the small label above it. Where a label with the words Jiu-Jitsu, BJJ or a town came out, the
# heading under it took the words (owner, January 1, 2027: "Just don't lose authority or ranking for jiu jitsu anywhere").
HEADS = {
    'competition-team.html': [('Tournament Record', 'IBJJF Tournament Record')],
    'jiu-jitsu-oviedo.html': [('Coaches Who Are Still Competing', 'Jiu-Jitsu Coaches Who Are Still Competing'), ('Mornings, Lunch Hour or After the Workday', 'Jiu-Jitsu in the Morning, at Lunch or After Work'),
                              ('Adult Jiu-Jitsu Classes, 14 Times Each Week', 'Adult Jiu-Jitsu (BJJ) for Oviedo, 14 Times Each Week')],
    'jiu-jitsu-winter-park.html': [('Times You Can Train', 'Jiu-Jitsu Class Times'), ('First Class Ever, or First Class in Years', 'Adult BJJ for Winter Park, New or Returning')],
    'jiu-jitsu.html': [('Questions People Ask', 'Jiu-Jitsu Questions People Ask'), ("In Our Members' Words", 'Jiu-Jitsu Reviews on Google')],
    'kids-jiu-jitsu-oviedo.html': [('What a Child Learns Here', 'What Kids Learn in Jiu-Jitsu')],
    'self-defense.html': [('What Live Resistance Teaches', 'What Live Resistance in Jiu-Jitsu Teaches')],
    'the-gym.html': [('A Look Inside', 'A Look Inside Our Jiu-Jitsu Academy')],
    'our-story.html': [('Our Story', 'The Story of Our Jiu-Jitsu Academy')],
    'pt/competition-team.html': [('Histórico em Torneios', 'Histórico em Torneios da IBJJF')],
    'pt/jiu-jitsu-oviedo.html': [('Professores Que Continuam Competindo', 'Professores de Jiu-Jitsu Que Continuam Competindo'), ('De Manhã, no Almoço ou Depois do Trabalho', 'Jiu-Jitsu de Manhã, no Almoço ou Depois do Trabalho'),
                                 ('Jiu-Jitsu para Adultos, 14 Aulas por Semana', 'Jiu-Jitsu (BJJ) para Adultos de Oviedo, 14 Aulas por Semana')],
    'pt/jiu-jitsu-winter-park.html': [('Horários para Treinar', 'Horários das Aulas de Jiu-Jitsu'), ('Primeira Aula da Vida ou Primeira em Anos', 'BJJ Adulto para Winter Park, do Zero ou de Volta')],
    'pt/jiu-jitsu.html': [('Dúvidas Comuns', 'Dúvidas Comuns sobre Jiu-Jitsu'), ('Com a Palavra, os Alunos', 'Avaliações do Jiu-Jitsu no Google')],
    'pt/kids-jiu-jitsu-oviedo.html': [('O Que a Criança Aprende', 'O Que a Criança Aprende no Jiu-Jitsu')],
    'pt/self-defense.html': [('O Que a Resistência Real Ensina', 'O Que a Resistência Real do Jiu-Jitsu Ensina')],
    'pt/the-gym.html': [('Conheça a Academia por Dentro', 'Conheça a Academia de Jiu-Jitsu por Dentro')],
}
RULES = {'adcc': 'Official ADCC Rules', 'agf': 'Official AGF Rules', 'fuji-bjj': 'Official FUJI BJJ Rules', 'grappling-industries': 'Official Grappling Industries Rules', 'ibjjf': 'Official IBJJF Rules',
         'jjwl': 'Official JJWL Rules', 'naga': 'Official NAGA Rules', 'ufc-bjj': 'Official UFC BJJ Rules', 'jiu-jitsu-tournament': 'Official <span class="nb">Jiu-Jitsu</span> Rules by Organizer'}


def headings(name, body):
    have = lambda h: ' '.join(re.sub(r'<[^>]+>', '', h).replace('&#x27;', "'").replace('&nbsp;', ' ').split())
    for old, new in HEADS.get(name, []):
        done = [0]
        def one(m):
            if have(m[2]) == new: done[0] += 1; return m[0]
            if have(m[2]) != old: return m[0]
            done[0] += 1; return m[1] + new.replace('Jiu-Jitsu', '<span class="nb">Jiu-Jitsu</span>') + m[3]
        body = re.sub(r'(?s)(<h[12]\b[^>]*>)(.*?)(</h[12]>)', one, body)
        if not done[0]: NOTES.append('PLAIN %s: no heading "%s"' % (name, old))
    return body


def calendars(body):
    """The list of where the tournaments were read becomes links to the organizers' own calendars."""
    m = re.search(r'(?s)<section class="section lib rl-w" aria-labelledby="list">\s*<h2 id="list">What Is on This List</h2>.*?</section>', body)
    if not m: return body
    rows = re.findall(r'(?s)<th scope="row">([^<]*)</th><td>\d+</td><td><a href="([^"]*)"([^>]*)>', m[0])
    full = {'NAGA': 'NAGA', 'AGF': 'American Grappling Federation (AGF)', 'IBJJF': 'IBJJF', 'JJWL': 'Jiu Jitsu World League (JJWL)', 'Smoothcomp': 'Smoothcomp: Grappling Industries, FUJI BJJ, NEWBREED', 'Florida calendar': 'Florida Jiu-Jitsu Tournaments'}
    new = '<section class="section lib rl-w" aria-labelledby="list">\n  <h2 id="list">Official Tournament Calendars</h2>\n  <ul class="lib-l">\n%s\n  </ul>\n</section>' % '\n'.join('    <li><a href="%s"%s>%s</a></li>' % (u, x, full.get(n, n)) for n, u, x in rows)
    return body[:m.start()] + new + body[m.end():]


def first(body):
    """The photo on the first screen loads at once, the rest wait."""
    at = body.find('<main'); m = re.compile(r'<img\b[^>]*>').search(body, max(at, 0))
    if not m or 'loading="lazy"' not in m[0] or 0 <= body.find('<h2', at) < m.start(): return body
    return body[:m.start()] + m[0].replace('loading="lazy"', 'fetchpriority="high"') + body[m.end():]


def dots(s):
    """Dots between links become space (.links in modern.css), dots between words become commas."""
    def one(m):
        x = m[3]
        if not re.search(r'·|&middot;', x): return m[0]
        new = re.sub(r'(</a>)(?:\s|&nbsp;)*(?:·|&middot;)(?:\s|&nbsp;)*(?=<a )', r'\1 ', x); tag = m[2]
        if new != x: tag = tag.replace('class="', 'class="links ', 1) if 'class="' in tag else tag + ' class="links"'
        return '<%s%s>%s</%s>' % (m[1], tag, re.sub(r'(?:\s|&nbsp;)*(?:·|&middot;)(?:\s|&nbsp;)*', ', ', new), m[1])
    return re.sub(r'(?s)<(p)\b([^>]*)>((?:(?!</?p\b).)*)</p>', one, s)


def page(name, s):
    PT[0] = name.startswith('pt/'); at = s.find('<body')
    if at < 0: return s
    head, body = s[:at], s[at:]
    body = LABEL.sub(lambda m: m[0] if KEEP.match(' '.join(re.sub(r'<[^>]+>', '', m[2]).split())) else '', body)
    body = re.sub(r'(<h2 id="src">)Where This Comes From', r'\1' + ('Credits' if 'GeoNames' in body else 'Official Size Charts' if 'gi-size' in name else 'Official Weight Class Charts' if 'weight' in name else RULES.get(name.replace('-rules.html', ''), 'Official Rules')), body)
    ld = re.findall(r'(?s)<script type="application/ld\+json">.*?</script>', head)
    body = calendars(body)
    for old, new in CUTS:
        go = (lambda x: re.sub(old[3:], new, x)) if old.startswith('re:') else (lambda x: x.replace(old, new))
        body = go(body)
        for i, x in enumerate(ld):      # the questions in the page data say what the page says
            if '"FAQPage"' in x: y = go(x); head = head.replace(x, y); ld[i] = y
    body = re.sub(r'(?s)[ \t]*<p class="body-text"[^>]*>\s*</p>\n?', '', body)
    body = first(headings(name, dots(body)))
    words = re.sub(r'(?s)<(script|style|noscript)\b.*?</\1>|<[^>]+>', ' ', body[:body.find('<footer')])
    for m in LEFT.finditer(words): NOTES.append('PLAIN %s: "%s"' % (name, ' '.join(words[max(0, m.start() - 40):m.end() + 40].split())))
    return head + body
