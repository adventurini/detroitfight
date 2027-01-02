#!/usr/bin/env python3
"""Sixth stage of the build: the pages this site has of its own that detroitfight.com does not (owner, December 31, 2026).

  /florida-jiu-jitsu-tournaments   written from sync/library/events.json and watchlist.json, in both languages
  /calendar/*.ics                  one calendar file per event, and one with every Florida event
  every page in sync/library/pages one html file and one json file per page and language
  /ibjjf-rules and the others      the tournament rules, one json file per organizer in sync/library/rules (see library_rules.py)
  the links to them                the Resources row in every footer, the top bar, and the sentences in LINKS

It runs by itself at the end of sync/sync.py. The Monday refresh of the tournament calendar runs it alone:

    python3 sync/library.py                    write the pages again from the data that is there
    python3 sync/library.py refresh FILE       take in a harvest (see sync/library/README.md), then write the pages
    python3 sync/library.py check              only check the data

Running it twice gives the same files. It never touches a page it does not own, apart from the marked link blocks.
"""
import datetime, html, json, os, re, shutil, sys
HERE = os.path.dirname(os.path.abspath(__file__)); LIB = os.path.join(HERE, 'library'); ROOT = os.path.dirname(HERE)
SITE = 'https://winterspringsjiujitsu.com'; BRAND = 'Calasans Brazilian Jiu Jitsu'
CAL = 'florida-jiu-jitsu-tournaments'
try:
    from zoneinfo import ZoneInfo; NOW = datetime.datetime.now(ZoneInfo('America/New_York'))
except Exception: NOW = datetime.datetime.now()
TODAY = NOW.date().isoformat()
M = {'en': 'January February March April May June July August September October November December'.split(),
     'pt': 'janeiro fevereiro março abril maio junho julho agosto setembro outubro novembro dezembro'.split()}
D = {'en': 'Mon Tue Wed Thu Fri Sat Sun'.split(), 'pt': 'seg ter qua qui sex sáb dom'.split()}
esc = lambda s: html.escape(s or '', quote=True)
load = lambda f: json.load(open(os.path.join(LIB, f), encoding='utf-8'))
iso = datetime.date.fromisoformat

HOSTS = ('smoothcomp.com', 'ibjjf.com', 'nagafighter.com', 'newbreedbjj.com', 'pbjjf.org', 'jjworldleague.com', 'adcombat.com', 'adcc-official.com', 'ufcbjjopens.com',
         'tapcancerout.org', 'usafitfest.com', 'americangrapplingfederation.com', 'ajptour.com', 'grapplingindustries.com', 'jitzking.com', 'copaamericabjj.com', 'fujibjj.com')
STATUS = ('confirmed', 'tentative', 'cancelled')


def host_ok(u):
    m = re.match(r'https://([a-z0-9.-]+)(/[^\s"<>]*)?$', u or ''); return bool(m) and any(m[1] == h or m[1].endswith('.' + h) for h in HOSTS)


def problems(doc, watch=()):
    """Everything that would stop an update. An empty list means the data is good."""
    out, ids, same, off = [], set(), {}, held(watch)
    if not doc.get('events'): return ['no events at all']
    for x in doc['events']:
        i = x.get('id', '?')
        for k in ('id', 'org', 'title', 'start', 'end', 'city', 'url', 'evidence', 'verified', 'status'):
            if not x.get(k): out.append('%s: no %s' % (i, k))
        if i in ids: out.append('%s: this id is there twice' % i)
        ids.add(i)
        try:
            a, b, v = iso(x['start']), iso(x['end']), iso(x['verified'])
            if b < a: out.append('%s: ends before it starts' % i)
            if (b - a).days > 14: out.append('%s: longer than 15 days' % i)
            if v.isoformat() > TODAY: out.append('%s: checked in the future' % i)
            if abs((a - NOW.date()).days) > 1100: out.append('%s: the date is too far away' % i)
            if x.get('deadline') and iso(x['deadline']) > b: out.append('%s: registration ends after the event' % i)
        except Exception as err: out.append('%s: a date is not a date (%s)' % (i, err))
        for k in ('url', 'evidence'):
            if not host_ok(x.get(k)): out.append('%s: the %s is not an https address of a known organizer: %s' % (i, k, x.get(k)))
        if x.get('zip') and x['zip'] not in PLACES['z']: out.append('%s: %s is not a ZIP code in or near Florida' % (i, x['zip']))
        if x.get('at') and not (len(x['at']) == 2 and 24.3 < x['at'][0] < 31.01 and -87.7 < x['at'][1] < -79.9): out.append('%s: "at" is not in Florida' % i)
        elif x.get('at') and PLACES['c'].get(x['city']) and miles(x['at'], PLACES['c'][x['city']]) > 25: out.append('%s: "at" is %d miles from %s' % (i, miles(x['at'], PLACES['c'][x['city']]), x['city']))
        if x.get('at') and x.get('zip') in PLACES['z'] and miles(x['at'], PLACES['z'][x['zip']]) > 12: out.append('%s: "at" is %d miles from the ZIP code %s' % (i, miles(x['at'], PLACES['z'][x['zip']]), x['zip']))
        if i in off and x.get('status') == 'confirmed': out.append('%s: the watchlist says it is postponed, so it cannot be on the calendar with a day' % i)
        if x.get('status') not in STATUS: out.append('%s: status %s' % (i, x.get('status')))
        if set(x.get('format', [])) - {'gi', 'nogi'}: out.append('%s: format' % i)
        for k in ('title', 'note', 'who', 'venue', 'city'):
            if re.search(r'[–—<>]|\bUFC Gym\b', x.get(k) or ''): out.append('%s: a character or name that is not allowed in %s' % (i, k))
        key = (x.get('org'), x.get('start'), x.get('city'))
        if key in same and x.get('org') != 'IBJJF': out.append(   # the IBJJF runs several events in one hall on one day
            '%s: same organizer, day and city as %s' % (i, same[key]))
        same[key] = i
    for w in watch:
        if not host_ok(w.get('url')): out.append('%s: address' % w.get('id'))
    return out


# ---------- words ----------
T = {
 'en': dict(
    title='Florida Jiu-Jitsu Tournaments {y}: BJJ Calendar', desc='Every Florida BJJ tournament we could confirm for {y}, from the Panhandle to Miami, plus the major championships. Dates, venues and registration links.',
    eyebrow='Checked Every Monday', h1='Florida Jiu-Jitsu Tournaments {y}',
    lead='Every upcoming Brazilian Jiu-Jitsu and submission grappling event in Florida that we could confirm with the organizer, with the date, the real venue city and the registration link. The big championships outside Florida have their own view.',
    disc='These events belong to their organizers, not to us. Check the date and the rules on the registration page before you pay or travel.',
    last='Last full check: {d}', view='Show', fl='Florida', major='Major championships', all='All events', month='Month', anym='Any month', org='Organizer', anyo='Any organizer', fmt='Format', anyf='Gi or No Gi', gi='Gi', nogi='No Gi',
    city='City, ZIP code or state', cityph='Orlando or 32801', dist='Miles', far='30', reset='Reset', n1='1 event', nn='{n} events', none='No event matches these filters. Try another month or press Reset.',
    hint='Type a city or a ZIP code and set the miles to any number. Type Florida for the whole state, the name of another state, or USA for the whole country.', geo='Distances are a straight line from the middle of the city or ZIP code to the venue, or to the middle of its city when its organizer gives no address. City locations come from', unit='1',
    js=dict(n1='1 event within {r} miles of {p}', nn='{n} events within {r} miles of {p}', d='About {d} miles from {p}', none='No event within {r} miles of {p} with these filters.', near='The closest one is {t} in {c}, about {d} miles away.', more=' and more', pick='Which one? {l}. Keep typing or pick from the list.', zip='Type all 5 digits of the ZIP code.', unk='We do not know that place in Florida. Check the spelling, type a ZIP code or search every state.', load='Loading the map of Florida.', fail='The search by distance did not load. Check your connection and type the city again.',
            f1='1 event in Florida', fn='{n} events in Florida', st='This calendar covers Florida only. Tournaments in {p} are on our national list.', us='This calendar covers Florida only. The rest of the country is on our national list.', gst='See {p}', gus='See the whole country', gll='Search every state from here', gq='Search every state'),
    up='Upcoming Events', reg='Registration page', regc='Event page', add='Add to calendar', google='Google Calendar', checked='Checked {d}', by='Register by {d}', closed='Registration closed', rules='{o} rules and weight classes', maj='Major', moved='New date', both='Gi and No Gi', ask='See divisions on the event page',
    feed='Put Every Florida Event in Your Calendar', feedp='Subscribe once and new dates show up by themselves. On an iPhone or a Mac tap the first button. In Google Calendar choose Other calendars, From URL, and paste the address.', feedb='Subscribe', feedd='Download the file',
    tent='Not Dated Yet', tentp='Events that are postponed, or that have only a month or no date so far. We never guess a date from last year.', post='Postponed', wait='Date to come', site='Organizer page',
    mats='Get Ready With Us', matsp='We train for these events in Winter Springs, about 25 miles in a straight line from Silver Spurs Arena in Kissimmee.',
    links=[('/schedule', 'Class schedule', 'Morning, midday and evening Jiu-Jitsu classes.'), ('/visit', 'Visiting Orlando to compete?', 'Train with us before Pans or on a trip. Any academy is welcome.'), ('/competition-team', 'Competition team', 'Results with a source for every medal.'), ('/enkashi', 'Enkashi', 'How Head Coach and owner Sean Goolsby reviews match video with his private students.'), ('/jiu-jitsu-tournament-rules', 'Tournament rules compared', 'Legal submissions and weight classes of eight organizers, by belt and age.'), ('/florida-youth-jiu-jitsu-tournaments', "Kids' first tournament", 'A guide for parents: rules, weigh ins and what to pack.')],
    miss='An event is missing or a date is wrong? Text us the link at', src='How We Check', srcp='We read the organizers themselves: Smoothcomp for the whole state, the IBJJF, JJWL, NAGA, NEWBREED, PBJJF, ADCC and UFC BJJ Opens. When a page cannot be read, the event keeps its last checked date and nothing is marked as cancelled. An event whose name says one city and whose venue is in another shows the venue.', to=' to ', crumb='Florida Tournaments', noscript='The filters need JavaScript. The full list is below.', map=', FL', mapw='Map', askad='Ask the organizer for the address.'),
 'pt': dict(
    title='Campeonatos de Jiu-Jitsu na Flórida {y}: Calendário', desc='Os campeonatos de Jiu-Jitsu na Flórida que confirmamos para {y}, mais os grandes campeonatos. Datas, locais e links de inscrição.',
    eyebrow='Conferido Toda Segunda', h1='Campeonatos de Jiu-Jitsu na Flórida {y}',
    lead='Todos os próximos eventos de Jiu-Jitsu e grappling na Flórida que conseguimos confirmar com o organizador, com a data, a cidade real do local e o link de inscrição. Os grandes campeonatos fora da Flórida têm uma lista própria.',
    disc='Estes eventos são dos organizadores, não nossos. Confira a data e as regras na página de inscrição antes de pagar ou viajar.',
    last='Última conferência completa: {d}', view='Mostrar', fl='Flórida', major='Grandes campeonatos', all='Todos', month='Mês', anym='Qualquer mês', org='Organizador', anyo='Qualquer organizador', fmt='Formato', anyf='Com ou sem kimono', gi='Com kimono', nogi='Sem kimono',
    city='Cidade, ZIP code ou estado', cityph='Orlando ou 32801', dist='Raio em km', far='50', reset='Limpar', n1='1 evento', nn='{n} eventos', none='Nenhum evento com esses filtros. Tente outro mês ou toque em Limpar.',
    hint='Digite uma cidade ou um ZIP code e coloque a distância que quiser, em km. Digite Flórida para o estado inteiro, o nome de outro estado, ou EUA para o país inteiro.', geo='As distâncias são em linha reta do centro da cidade ou do ZIP code até o local do evento, ou até o centro da cidade dele quando o organizador não dá o endereço. A localização das cidades vem do', unit='1.609',
    js=dict(n1='1 evento a até {r} km de {p}', nn='{n} eventos a até {r} km de {p}', d='A cerca de {d} km de {p}', none='Nenhum evento a até {r} km de {p} com esses filtros.', near='O mais próximo é {t} em {c}, a cerca de {d} km.', more=' e outras', pick='Qual delas? {l}. Continue digitando ou escolha na lista.', zip='Digite os 5 números do ZIP code.', unk='Não conhecemos esse lugar na Flórida. Confira a grafia, digite um ZIP code ou busque em todos os estados.', load='Carregando o mapa da Flórida.', fail='A busca por distância não carregou. Confira sua conexão e digite a cidade de novo.',
            f1='1 evento na Flórida', fn='{n} eventos na Flórida', st='Este calendário é só da Flórida. Os outros estados estão na nossa lista nacional, em inglês.', us='Este calendário é só da Flórida. O resto do país está na nossa lista nacional, em inglês.', gst='Ver {p}', gus='Ver o país inteiro', gll='Buscar em todos os estados a partir daqui', gq='Buscar em todos os estados'),
    up='Próximos Eventos', reg='Página de inscrição', regc='Página do evento', add='Salvar no calendário', google='Google Agenda', checked='Conferido em {d}', by='Inscrição até {d}', closed='Inscrição encerrada', rules='Regras e pesos: {o}, em inglês', maj='Grande', moved='Nova data', both='Com e sem kimono', ask='Veja as categorias na página do evento',
    feed='Todos os Eventos da Flórida no Seu Calendário', feedp='Assine uma vez e as novas datas aparecem sozinhas. No iPhone ou no Mac toque no primeiro botão. No Google Agenda escolha Outras agendas, Do URL, e cole o endereço.', feedb='Assinar', feedd='Baixar o arquivo',
    tent='Ainda Sem Data', tentp='Eventos adiados, ou que só têm o mês ou nenhuma data até agora. Nunca adivinhamos a data pelo ano passado.', post='Adiado', wait='Data a definir', site='Página do organizador',
    mats='Prepare se Com a Gente', matsp='Treinamos para esses eventos em Winter Springs, a cerca de 40 km em linha reta da Silver Spurs Arena, em Kissimmee.',
    links=[('/pt/schedule', 'Horários das aulas', 'Jiu-Jitsu de manhã, no almoço e à noite.'), ('/visit', 'Vai competir em Orlando?', 'Treine com a gente antes do Pan ou na viagem. Página em inglês.'), ('/pt/competition-team', 'Equipe de competição', 'Resultados com a fonte de cada medalha.'), ('/pt/enkashi', 'Enkashi', 'Como o professor principal e proprietário Sean Goolsby analisa vídeos de luta com seus alunos particulares.'), ('/jiu-jitsu-tournament-rules', 'Regras dos campeonatos', 'Finalizações permitidas e categorias de peso de oito organizadores, em inglês.'), ('/florida-youth-jiu-jitsu-tournaments', 'Primeiro campeonato infantil', 'Guia para pais, em inglês: regras, pesagem e o que levar.')],
    miss='Falta um evento ou uma data está errada? Mande o link por mensagem para', src='Como Conferimos', srcp='Lemos os próprios organizadores: Smoothcomp para o estado inteiro, IBJJF, JJWL, NAGA, NEWBREED, PBJJF, ADCC e UFC BJJ Opens. Quando uma página não abre, o evento mantém a data da última conferência e nada é marcado como cancelado. Se o nome diz uma cidade e o local fica em outra, mostramos a cidade do local.', to=' a ', crumb='Campeonatos na Flórida', noscript='Os filtros precisam de JavaScript. A lista completa está abaixo.', map=', FL', mapw='Mapa', askad='Pergunte o endereço ao organizador.')}
NOTES_PT = load('pt.json') if os.path.exists(os.path.join(LIB, 'pt.json')) else {}


def day(s, lang, year=True):
    d = iso(s)
    if lang == 'pt': return '%d de %s' % (d.day, M['pt'][d.month - 1]) + (' de %d' % d.year if year else '')
    return '%s %d' % (M['en'][d.month - 1], d.day) + (', %d' % d.year if year else '')


def span(x, lang):
    a, b = iso(x['start']), iso(x['end'])
    if a == b: return '%s, %s' % (D[lang][a.weekday()], day(x['start'], lang))
    if lang == 'pt':
        return ('%d a %s' % (a.day, day(x['end'], lang))) if a.month == b.month else day(x['start'], lang, False) + ' a ' + day(x['end'], lang)
    return '%s %d to %s%d, %d' % (M['en'][a.month - 1], a.day, '' if a.month == b.month else M['en'][b.month - 1] + ' ', b.day, b.year)


PLACES = load('places.json') if os.path.exists(os.path.join(LIB, 'places.json')) else {'c': {}, 'z': {}}      # written by sync/tools/places.py
MILES = 30          # what the Miles box starts with. The visitor can set any number (owner, January 1, 2027: "setting it static at 30 miles is silly")


def spot(x):
    """Where a Florida event is: the venue itself ("at"), or the middle of its ZIP code, or else of its city."""
    if x['state'] != 'FL': return None
    return x.get('at') or PLACES['z'].get(x.get('zip') or '') or PLACES['c'].get(x['city'])


def miles(a, b):
    import math
    p, q = math.radians(a[0]), math.radians(b[0]); d = math.radians(b[1] - a[1])
    return 3958.8 * 2 * math.asin(math.sqrt(math.sin((q - p) / 2) ** 2 + math.cos(p) * math.cos(q) * math.sin(d / 2) ** 2))


def place(x): return x['city'] + (', ' + x['state'] if x['state'] else ', ' + x['country'])


# Where an event is (owner, January 1, 2027: "I don't think the calendar is getting the addresses of the tournaments right for most of the tournaments.")
def street(x):
    """True when the venue has its street: a part that starts with a number, as in "Kissimmee Middle School, 2410 Dyer Blvd"."""
    return bool(re.search(r', \d', x.get('venue') or ''))


def address(x):
    """Hall, street, town, state and ZIP code, as on an envelope."""
    return ', '.join(y for y in (x.get('venue'), place(x)) if y) + (' ' + x['zip'] if x.get('zip') and x.get('venue') else '')


def maplink(x):
    """The venue on a map: by its address when we have the street, else by the pin its organizer set, else by the name of the hall. Nothing when we only know the town."""
    from urllib.parse import urlencode
    q = address(x) if street(x) else '%s,%s' % tuple(x['at']) if x.get('at') else address(x) if x.get('venue') else ''
    return 'https://www.google.com/maps/search/?' + urlencode({'api': 1, 'query': q}) if q else ''


def held(watch=None):
    """The ids of the events that the watchlist has as postponed. They are never listed with a day."""
    return {'smoothcomp-' + m[1] for w in (load('watchlist.json') if watch is None else watch) if w.get('status') == 'postponed' for m in [re.search(r'smoothcomp\.com/en/event/(\d+)', w.get('url') or '')] if m}


def tr(s, lang):
    if lang != 'pt' or not s: return s
    if s not in NOTES_PT: MISSING.add(s)
    return NOTES_PT.get(s, s)


MISSING = set()


# ---------- calendar files ----------
def fold(line):
    out, b = [], line.encode('utf-8')
    while len(b) > 73:
        n = 73
        while (b[n] & 0xC0) == 0x80: n -= 1
        out.append(b[:n].decode('utf-8')); b = b[n:]
    return '\r\n '.join(out + [b.decode('utf-8')])


def ics_event(x):
    t = lambda s: s.replace('\\', '\\\\').replace(';', '\\;').replace(',', '\\,').replace('\n', '\\n')
    end = (iso(x['end']) + datetime.timedelta(days=1)).strftime('%Y%m%d')
    about = '. '.join(y.rstrip('.') for y in (x['who'], x['note'], 'Register by ' + day(x['deadline'], 'en') if x.get('deadline') else '', 'Registration and rules: ' + x['url']) if y) + ('' if x['venue'] or not x.get('at') else '\nMap: ' + maplink(x))
    return ['BEGIN:VEVENT', 'UID:%s@winterspringsjiujitsu.com' % x['id'], 'DTSTAMP:%sT120000Z' % x['verified'].replace('-', ''), 'SEQUENCE:%d' % x.get('seq', 0),
            'DTSTART;VALUE=DATE:' + x['start'].replace('-', ''), 'DTEND;VALUE=DATE:' + end, 'SUMMARY:' + t(x['title']),
            'LOCATION:' + t(address(x))] + (['GEO:%s;%s' % tuple(x['at'])] if x.get('at') and not x['venue'] else []) + ['DESCRIPTION:' + t(about), 'URL:' + x['url'], 'STATUS:' + ('TENTATIVE' if x['status'] == 'tentative' else 'CONFIRMED'), 'TRANSP:TRANSPARENT', 'END:VEVENT']


def ics(events, name=None):
    head = ['BEGIN:VCALENDAR', 'VERSION:2.0', 'PRODID:-//Calasans Brazilian Jiu Jitsu//Tournament calendar//EN', 'CALSCALE:GREGORIAN', 'METHOD:PUBLISH']
    if name: head += ['X-WR-CALNAME:' + name, 'REFRESH-INTERVAL;VALUE=DURATION:P1D', 'X-PUBLISHED-TTL:P1D']
    return '\r\n'.join(fold(y) for y in head + [z for x in events for z in ics_event(x)] + ['END:VCALENDAR']) + '\r\n'


def gcal(x):
    from urllib.parse import urlencode
    end = (iso(x['end']) + datetime.timedelta(days=1)).strftime('%Y%m%d')
    return 'https://calendar.google.com/calendar/render?' + urlencode({'action': 'TEMPLATE', 'text': x['title'], 'dates': x['start'].replace('-', '') + '/' + end, 'location': address(x), 'details': 'Registration and rules: ' + x['url'] + ('' if x['venue'] or not x.get('at') else '\nMap: ' + maplink(x))})


# ---------- the calendar page ----------
CSS = '''<style>
.tc{max-width:1000px;margin:0 auto;padding:0 20px}
.tc-f{display:grid;grid-template-columns:minmax(0,1.5fr) minmax(0,.6fr) minmax(0,1fr) minmax(0,1fr) minmax(0,1fr) auto;gap:12px;align-items:end;background:var(--black);border:1px solid rgba(125,155,118,.25);padding:20px;margin:0 0 20px}
.tc-f label{display:block;font-size:15px;color:var(--grey)}
.tc-f select,.tc-f input{width:100%;min-height:46px;margin-top:4px;padding:8px 10px;font:inherit;font-size:17px;color:#fff;background:#0A0A0A;border:1px solid #6b7a67;border-radius:2px}
.tc-h{grid-column:1/-1;margin:0;font-size:16px;color:var(--grey)}
.tc-mi{color:#fff;font-size:17px;font-weight:700}
.tc-v{grid-column:1/-1;border:0;display:flex;flex-wrap:wrap;gap:8px}
.tc-v legend{font-size:15px;color:var(--grey);margin-bottom:6px}
.tc-v label{position:relative;display:inline-flex;align-items:center;min-height:46px;padding:0 18px;border:1px solid #6b7a67;font-size:17px;color:#fff;cursor:pointer}
.tc-v input{position:absolute;width:1px;height:1px;min-height:0;opacity:0}
.tc-v label:has(input:checked){background:var(--green);border-color:var(--green);color:#0A0A0A;font-weight:700}
.tc-v label:has(input:focus-visible),.tc-f select:focus-visible,.tc-f input:focus-visible,.tc a:focus-visible,.tc button:focus-visible{outline:3px solid #fff;outline-offset:2px}
.tc-b{display:flex;justify-content:space-between;align-items:center;gap:12px;margin:0 0 8px;font-size:18px}
.tc-b{flex-wrap:wrap}main .tc-b a{display:inline-flex;align-items:center;min-height:44px;padding:0 18px;border:2px solid black;background:white;color:black!important;font-size:17px;font-weight:600;text-decoration:none!important}main .tc-b a[hidden]{display:none}@media(hover:hover){main .tc-b a:hover{background:var(--tatami)}}
.tc-b button{min-height:44px;padding:0 18px;font:inherit;color:#fff;background:none;border:1px solid #6b7a67;cursor:pointer}
.tc h3.tc-m{margin:36px 0 10px;font-size:30px;color:var(--green)}
.tc ol,.tc ul.tc-w{list-style:none}
.tc-e{display:grid;grid-template-columns:150px 1fr auto;gap:6px 24px;padding:18px 0;border-top:1px solid rgba(255,255,255,.14)}
.tc-e[hidden],.tc-g[hidden],.tc-f[hidden],.tc-b[hidden]{display:none}
.tc-d{font-weight:700;font-size:18px}
.tc-t{font-family:var(--font-body);font-size:21px;font-weight:700;letter-spacing:0;text-transform:none;line-height:1.25}
.tc-t a{color:#fff;text-decoration:underline;text-decoration-color:rgba(125,155,118,.7);text-underline-offset:3px}
.tc-p{color:var(--grey);font-size:17px}
.tc-s{color:#b5b5b5;font-size:15px}.tc-s a,.tc-p a{color:#fff;text-decoration:underline;text-underline-offset:3px}
.tc-k{display:inline-block;margin:0 6px 4px 0;padding:1px 8px;font-size:14px;border:1px solid #6b7a67;color:#fff}
.tc-k.on{background:var(--green);border-color:var(--green);color:#0A0A0A;font-weight:700}
.tc-a{display:flex;flex-direction:column;gap:8px;min-width:170px}
.tc-a a{display:flex;align-items:center;justify-content:center;min-height:44px;padding:0 14px;border:1px solid var(--green);font-size:16px;text-align:center;text-decoration:none!important}
.tc-a a:first-child{background:var(--green);color:#0A0A0A;font-weight:700}
.tc-0{padding:28px 0;font-size:19px}
.tc-u{display:flex;flex-wrap:wrap;justify-content:center;gap:8px;max-width:900px;margin:26px auto 0}.tc-u p{width:100%;text-align:center;font-weight:700;font-size:18px;color:#fff}
.tc-u a{display:inline-flex;align-items:center;min-height:44px;padding:0 14px;border:1px solid #6b7a67;color:#fff;font-size:17px}.tc-u a:last-child{border-color:var(--green);color:var(--green);font-weight:700}
.tc-u a:hover{border-color:var(--green)}.tc-u a:focus-visible{outline:3px solid #fff;outline-offset:2px}
.tc-w li{padding:14px 0;border-top:1px solid rgba(255,255,255,.14)}
.tc-c{display:grid;grid-template-columns:repeat(auto-fit,minmax(230px,1fr));gap:14px;margin-top:24px}
.tc-c a{display:block;padding:20px;background:var(--black);border:1px solid rgba(125,155,118,.25);color:var(--grey);font-size:16px}
.tc-c a strong{display:block;color:#fff;font-size:20px}
@media(max-width:1000px){.tc-f{grid-template-columns:repeat(6,minmax(0,1fr))}.tc-f>label,.tc-f>button{grid-column:span 3}.tc-f>.tc-near{grid-column:span 4}.tc-f>.tc-far{grid-column:span 2}}
@media(max-width:820px){.tc-e{grid-template-columns:1fr}.tc-a{display:grid;grid-template-columns:repeat(3,1fr);min-width:0;margin-top:8px}.tc-a a{padding:4px 6px;font-size:15px;line-height:1.15}}
@media(max-width:380px){.tc-f>label,.tc-f>button,.tc-f>.tc-near,.tc-f>.tc-far{grid-column:1/-1}}
</style>
'''
JS = '''<script>
(function(){
  var f=document.getElementById('tc-f'); if(!f) return;
  var all=[].slice.call(document.querySelectorAll('.tc-e')), groups=[].slice.call(document.querySelectorAll('.tc-g')), n=document.getElementById('tc-n'), none=document.getElementById('tc-0');
  var t=JSON.parse(n.dataset.t), unit=+n.dataset.unit, empty=none.textContent, box=f.elements.c, dist=f.elements.d, link=document.getElementById('tc-us'), map=null, state='', ST=__STATES__, LAND=['usa','us','united states','united states of america','america','eua','estados unidos'];
  var today; try{ today=new Intl.DateTimeFormat('en-CA',{timeZone:'America/New_York',year:'numeric',month:'2-digit',day:'2-digit'}).format(new Date()); }catch(e){ today=new Date().toISOString().slice(0,10); }
  function plain(s){ return s.toLowerCase().normalize('NFD').replace(/[\\u0300-\\u036f'\\u2018\\u2019.]/g,'').replace(/[^a-z0-9]+/g,' ').trim().replace(/\\bsaint\\b/g,'st').replace(/\\bfort\\b/g,'ft').replace(/\\bmount\\b/g,'mt'); }
  function say(s,v){ return s.replace(/\\{(\\w)\\}/g,function(m,k){ return v[k]; }); }
  function miles(a,b){ var r=Math.PI/180, x=Math.sin((b[0]-a[0])*r/2), y=Math.sin((b[1]-a[1])*r/2); return 7917.6*Math.asin(Math.sqrt(x*x+Math.cos(a[0]*r)*Math.cos(b[0]*r)*y*y)); }
  function far(d){ return Math.max(1,Math.round(d*unit)); }
  function reach(){ return Math.min(9999,Math.max(1,+dist.value.replace(/[.,]\\d{1,2}$/,'').replace(/\\D/g,'')||+dist.defaultValue)); }   // in the unit of the page; an empty box counts as the number it started with
  function land(c,q,enter){                                                                      // a whole state, or the whole country
    if(LAND.indexOf(c)>=0) return {us:'#usa',say:t.us,go:t.gus};
    if(c==='fl'||c==='fla') return {fl:1};
    var s=ST[c.replace(/^state of /,'').replace(/^estado d[aeo] /,'')], k;
    if(!s&&/^[a-z]{2}$/i.test(q)&&(enter||q===q.toUpperCase())) for(k in ST) if(ST[k][0]===q.toUpperCase()){ s=ST[k]; }
    return !s?null:s[0]==='FL'?{fl:1}:{us:'#state='+s[0],say:say(t.st,{p:s[1]}),go:say(t.gst,{p:s[1]})};
  }
  all.forEach(function(x){ x.ll=x.dataset.ll?x.dataset.ll.split(',').map(Number):null; x.town=plain(x.dataset.city.split(',')[0]); });
  function load(){
    if(map||state==='load') return; state='load';
    fetch('/calendar/places.json').then(function(r){ if(!r.ok) throw 0; return r.json(); }).then(function(p){
      map={z:p.z,c:{},n:[]}; var l=document.createDocumentFragment(); ['Florida','USA'].concat(Object.keys(ST).map(function(k){ return ST[k][1]; }).filter(function(s){ return s!=='Florida'; })).forEach(function(k){ var o=document.createElement('option'); o.value=k; l.appendChild(o); });
      Object.keys(p.c).forEach(function(k){ var o=document.createElement('option'); o.value=k; l.appendChild(o); map.c[plain(k)]={p:k,ll:p.c[k]}; });
      map.n=Object.keys(map.c); document.getElementById('tc-l').appendChild(l); state=''; go();
    }).catch(function(){ state='fail'; go(); });
  }
  function find(q,enter){
    if(!q) return null;
    var whole=land(plain(q),q,enter); if(whole) return whole;
    q=q.replace(/[\\s,]+(usa|u\\.s\\.a?\\.?|united states|eua|estados unidos)$/i,'');
    var zip=q.match(/^(\\d{5})(-\\d{4})?$/), c=plain(q).replace(/ (fl|fla|florida)( \\d{5})?$/,'');
    if(!map) return {wait:state==='fail'?t.fail:t.load};
    if(zip) return map.z[zip[1]]?{p:zip[1],ll:map.z[zip[1]]}:{bad:1};
    if(/^\\d+$/.test(q)) return q.length<5?{wait:t.zip}:{bad:1};
    if(map.c[c]) return map.c[c];
    if(all.some(function(x){ return !x.ll&&x.town===c; })) return {p:q,town:c};
    var m=map.n.filter(function(k){ return k.indexOf(c)===0; });
    if(m.length===1) return map.c[m[0]];
    return m.length?{wait:say(t.pick,{l:m.slice(0,6).map(function(k){ return map.c[k].p; }).join(', ')+(m.length>6?t.more:'')})}:{bad:1};
  }
  function go(){
    var at=find(box.value.trim()), near=null, shown=0, r=reach(), max=r/unit, to='';
    if(at&&at.town&&f.elements.v.value==='fl') f.elements.v.value='all';
    var v=f.elements.v.value, m=f.elements.m.value, o=f.elements.o.value, k=f.elements.k.value;
    all.forEach(function(x){
      var d=x.dataset, ok=d.end>=today && (v==='all'||(v==='fl'?d.fl==='1':d.major==='1')) && (!m||(d.start.slice(0,7)<=m&&d.end.slice(0,7)>=m)) && (!o||d.org===o) && (!k||(' '+d.format+' ').indexOf(' '+k+' ')>=0), mi=null, s=x.querySelector('.tc-mi');
      if(ok&&at&&(at.bad||at.us||(at.fl&&d.fl!=='1'))) ok=false;
      if(ok&&at&&at.town) ok=x.town===at.town;
      if(ok&&at&&at.ll){ mi=x.ll?miles(at.ll,x.ll):1e9; if(mi<1e9&&(!near||mi<near.mi)) near={mi:mi,t:x.querySelector('.tc-t').textContent,c:d.city.split(',')[0]}; ok=mi<=max; }
      if(s) s.remove();
      if(ok&&mi>=2){ s=document.createElement('p'); s.className='tc-mi'; s.textContent=say(t.d,{d:far(mi),p:at.p}); x.querySelector('.tc-p').after(s); }
      x.hidden=!ok; if(ok) shown++;
    });
    groups.forEach(function(g){ g.hidden=!g.querySelector('.tc-e:not([hidden])'); });
    n.textContent=at&&at.wait?at.wait:at&&at.bad?t.unk:at&&at.us?at.say:at&&at.fl?say(shown===1?t.f1:t.fn,{n:shown}):at&&at.ll?one(say(shown===1?t.n1:t.nn,{n:shown,p:at.p,r:r})):shown===1?n.dataset.one:n.dataset.many.replace('{n}',shown);
    none.textContent=at&&at.ll?one(say(t.none,{p:at.p,r:r}))+(near?' '+say(t.near,{t:near.t,c:near.c,d:far(near.mi)}):''):empty;
    none.hidden=shown>0||!!(at&&(at.bad||at.us));
    if(at&&at.us){ to=at.us; link.textContent=at.go; }
    else if(at&&at.bad){ to='#q='+encodeURIComponent(box.value.trim())+'&r='+Math.round(max); link.textContent=t.gq; }
    else if(at&&at.ll){ to='#near='+encodeURIComponent(/^\\d/.test(at.p)?'ZIP code '+at.p:at.p+', FL')+'&r='+Math.max(1,Math.round(max))+'&at='+at.ll.join(','); link.textContent=t.gll; }
    link.hidden=!to; link.href='/jiu-jitsu-tournaments-near-me'+to;
  }
  function one(s){ return s.replace(/ 1 miles/,' 1 mile'); }
  function type(){ if(box.value.trim()) load(); go(); }
  box.addEventListener('focus',load); f.addEventListener('input',type); f.addEventListener('change',type);
  f.addEventListener('submit',function(e){ e.preventDefault(); });
  f.addEventListener('keydown',function(e){ if(e.key!=='Enter'||e.target.tagName!=='INPUT'||e.target.type==='radio') return; e.preventDefault(); var at=find(box.value.trim(),1); if(at&&at.us) location.href='/jiu-jitsu-tournaments-near-me'+at.us; else e.target.blur(); });      // two text boxes and no button: a browser sends no submit for Enter
  dist.addEventListener('focus',function(){ setTimeout(function(){ dist.select(); },0); }); dist.addEventListener('blur',function(){ dist.value=reach(); go(); });
  document.getElementById('tc-r').addEventListener('click',function(){ f.reset(); go(); });
  f.hidden=false; document.querySelector('.tc-b').hidden=false; type();
})();
</script>
'''


TRACK = '''<script>
document.addEventListener('click',function(e){
  var a=e.target.closest&&e.target.closest('a[data-ev]'); if(!a||typeof gtag!=='function') return;
  gtag('event',a.dataset.ev,{event_label:a.dataset.id||'',link_url:a.href,page_site:location.hostname,transport_type:'beacon'});
});
</script>
'''


def row(x, lang):
    t = T[lang]; k = x['format']; fmt = t['both'] if len(k) == 2 else t[k[0]] if k else ''
    tags = ''.join('<span class="tc-k%s">%s</span>' % (c, esc(w)) for c, w in ((' on', t['maj'] if x['major'] else ''), ('', x['org']), ('', fmt), (' on', t['moved'] if x['start'] != x['original_start'] else '')) if w)
    dl = ''
    if x.get('deadline'): dl = (t['by'].format(d=day(x['deadline'], lang)) if x['deadline'] >= TODAY else t['closed']) + '. '
    spotline = esc(address(x)); link = maplink(x)
    if link: spotline = '<a class="tc-map" href="%s" target="_blank" rel="noopener" data-ev="tournament_map" data-id="%s" aria-label="%s: %s">%s</a>' % (esc(link), x['id'], esc(t['mapw']), spotline, spotline)
    if not x['venue']: spotline += '. ' + esc(t['askad'])
    lines = [spotline, esc('. '.join(y.rstrip('.') for y in (tr(x['who'], lang) or (t['ask'] if not k else ''), tr(x['note'], lang)) if y))]
    label = esc(x['title']); g = guide(x, lang)          # with a page of our own the name opens it; the button still goes to the organizer
    name = '<a href="%s" data-ev="event_guide" data-id="%s">%s</a>' % (g[0], x['id'], label) if g else '<a href="%s" target="_blank" rel="noopener" data-ev="tournament_registration" data-id="%s">%s</a>' % (esc(x['url']), x['id'], label)
    more = '<p class="tc-p"><a href="%s" data-ev="event_guide" data-id="%s" style="text-decoration:underline;text-underline-offset:3px;">%s</a></p>' % (g[0], x['id'], esc(g[1])) if g and g[1] else ''
    return ('<li class="tc-e" id="%s" data-start="%s" data-end="%s" data-org="%s" data-format="%s" data-city="%s"%s data-fl="%d" data-major="%d">'
            '<div><p class="tc-d"><time datetime="%s">%s</time></p></div><div><h4 class="tc-t">%s</h4><p>%s</p>%s<p class="tc-s">%s%s</p></div>'
            '<div class="tc-a"><a href="%s" target="_blank" rel="noopener" data-ev="tournament_registration" data-id="%s" aria-label="%s: %s">%s</a><a href="/calendar/%s.ics" data-ev="calendar_add" data-id="%s" aria-label="%s: %s">%s</a><a href="%s" target="_blank" rel="noopener nofollow" data-ev="calendar_add" data-id="%s" aria-label="%s: %s">%s</a></div></li>') % (
            x['id'], x['start'], x['end'], esc(x['org']), ' '.join(k), esc(place(x)), ' data-ll="%s,%s"' % tuple(spot(x)) if spot(x) else '', x['state'] == 'FL', x['major'], x['start'], esc(span(x, lang)), name, tags,
            ''.join('<p class="tc-p">%s</p>' % y for y in lines if y) + more, ('<a href="/%s">%s</a>. ' % (RULES[x['org']], esc(t['rules'].format(o=x['org']))) if RULES.get(x['org']) else '') + esc(dl), esc(t['checked'].format(d=day(x['verified'], lang))),
            esc(x['url']), x['id'], esc(t['reg']), label, esc(t['reg'] if x.get('registration', True) else t['regc']), x['id'], x['id'], esc(t['add']), label, esc(t['add']), esc(gcal(x)), x['id'], esc(t['google']), label, esc(t['google']))


def year(): return (NOW.date() + datetime.timedelta(days=14)).year


def upcoming(): return [x for x in sorted(load('events.json')['events'], key=lambda x: (x['start'], x['title'])) if x['end'] >= TODAY and x['status'] == 'confirmed']


def states(lang):
    """Every state by its plain name, for the box on the calendar. In Portuguese also the names Brazilians use."""
    import library_us as US
    s = {US.plain(v): [k, v] for k, v in US.STATES.items()}
    if lang == 'pt':
        for k, v in dict(GA='Geórgia', CA='Califórnia', NY='Nova York', NJ='Nova Jersey', NC='Carolina do Norte', SC='Carolina do Sul', PA='Pensilvânia', VA='Virgínia', WV='Virgínia Ocidental', HI='Havaí', NM='Novo México', LA='Luisiana', ND='Dakota do Norte', SD='Dakota do Sul', NH='Nova Hampshire').items(): s[US.plain(v)] = [k, v]
    return json.dumps(s, ensure_ascii=False, separators=(',', ':'))


def rule_row(lang):
    """The rules of every organizer, one tap away at the top of the calendar (owner, December 31, 2026, 10:23 PM)."""
    if not RULEROW: return ''
    w = ('Regras por organizador (em inglês)', 'Comparar todos') if lang == 'pt' else ('Rules by organizer', 'Compare all')
    return '\n  <nav class="tc-u" aria-labelledby="tc-u"><p id="tc-u">%s</p>%s</nav>' % (w[0], ''.join('<a href="/%s">%s</a>' % (a, esc(b)) for a, b in RULEROW + [(HUB, w[1])]))


def calendar(lang):
    t = T[lang]; ev = upcoming(); doc = load('events.json'); y = year(); months = {}
    for x in ev: months.setdefault(x['start'][:7], []).append(x)
    mon = lambda k: '%s %s' % (M[lang][int(k[5:]) - 1].capitalize(), k[:4])
    every = sorted({k for x in ev for k in (x['start'][:7], x['end'][:7])})
    opt = lambda v, w: '<option value="%s">%s</option>' % (esc(v), esc(w))
    form = ('<form id="tc-f" class="tc-f" hidden><fieldset class="tc-v"><legend>%s</legend>%s</fieldset><p class="tc-h" id="tc-h">%s</p><label class="tc-near">%s<input name="c" type="search" list="tc-l" autocomplete="off" autocapitalize="words" enterkeyhint="search" aria-describedby="tc-h" placeholder="%s"></label><datalist id="tc-l"></datalist><label class="tc-far">%s<input name="d" type="text" inputmode="numeric" autocomplete="off" enterkeyhint="done" maxlength="5" value="%s"></label><label>%s<select name="m">%s</select></label><label>%s<select name="o">%s</select></label><label>%s<select name="k">%s</select></label><button type="button" id="tc-r" class="btn btn-outline-green" style="min-height:46px;padding:0 12px;">%s</button></form>') % (
        esc(t['view']), ''.join('<label><input type="radio" name="v" value="%s"%s>%s</label>' % (v, ' checked' if v == 'fl' else '', esc(w)) for v, w in (('fl', t['fl']), ('major', t['major']), ('all', t['all']))),
        esc(t['hint']), esc(t['city']), esc(t['cityph']), esc(t['dist']), t['far'], esc(t['month']), opt('', t['anym']) + ''.join(opt(k, mon(k)) for k in every), esc(t['org']), opt('', t['anyo']) + ''.join(opt(o, o) for o in sorted({x['org'] for x in ev}, key=str.lower)),
        esc(t['fmt']), opt('', t['anyf']) + opt('gi', t['gi']) + opt('nogi', t['nogi']), esc(t['reset']))
    listing = ''.join('<section class="tc-g" aria-label="%s"><h3 class="tc-m">%s</h3><ol>%s</ol></section>' % (esc(mon(k)), esc(mon(k)), ''.join(row(x, lang) for x in v)) for k, v in months.items())
    def w(z):
        s = {'postponed': t['post'], 'month': mon(z['when']) if z.get('when') else '', 'waiting': t['wait'], 'tentative': t['wait']}[z['status']]
        return '<li><p class="tc-d">%s</p><p class="tc-t">%s</p><p class="tc-p">%s</p><p class="tc-s"><a href="%s" target="_blank" rel="noopener">%s</a>. %s</p></li>' % (esc(s), esc(tr(z['title'], lang)), esc(tr(z['note'], lang)), esc(z['url']), esc(t['site']), esc(t['checked'].format(d=day(z['verified'], lang))))
    tent = sorted(load('watchlist.json'), key=lambda z: (not z['florida'], z.get('when') or '9999', z['title']))
    feed = SITE.replace('https://', 'webcal://') + '/calendar/florida-jiu-jitsu-tournaments.ics'
    main = CSS + '''<section class="sub-hero">
  <p class="hero-eyebrow">%s</p>
  <h1>%s</h1>
  <p class="body-text">%s</p>
  <p class="body-text" style="font-size:17px;margin-bottom:0;">%s <strong>%s</strong></p>%s
</section>
<section class="section" style="padding-top:56px;" aria-labelledby="up-heading"><div class="tc">
  <h2 id="up-heading" style="margin-bottom:18px;">%s</h2>
  <noscript><p class="body-text" style="margin-bottom:18px;">%s</p></noscript>
  %s
  <div class="tc-b" hidden><p id="tc-n" role="status" aria-live="polite" data-one="%s" data-many="%s" data-unit="%s" data-t="%s"></p><a id="tc-us" href="/jiu-jitsu-tournaments-near-me" hidden></a></div>
  <p id="tc-0" class="tc-0" hidden>%s</p>
  %s
</div></section>
<div class="page-divider"></div>
<section class="section" aria-labelledby="feed-heading"><div class="tc">
  <h2 id="feed-heading">%s</h2>
  <p class="body-text" style="margin:16px 0 20px;">%s</p>
  <p style="margin-bottom:20px;overflow-wrap:anywhere;"><code>%s/calendar/florida-jiu-jitsu-tournaments.ics</code></p>
  <p class="hero-buttons"><a class="btn btn-primary" href="%s" data-ev="calendar_subscribe">%s</a> <a class="btn btn-secondary" href="/calendar/florida-jiu-jitsu-tournaments.ics" data-ev="calendar_subscribe">%s</a></p>
</div></section>
<div class="page-divider"></div>
<section class="section" aria-labelledby="tent-heading"><div class="tc">
  <h2 id="tent-heading">%s</h2>
  <p class="body-text" style="margin:16px 0 20px;">%s</p>
  <ul class="tc-w">%s</ul>
</div></section>
<div class="page-divider"></div>
<section class="section" aria-labelledby="mats-heading"><div class="tc">
  <h2 id="mats-heading">%s</h2>
  <p class="body-text" style="margin-top:16px;">%s</p>
  <div class="tc-c">%s</div>
</div></section>
<div class="page-divider"></div>
<section class="section" aria-labelledby="src-heading"><div class="tc">
  <h2 id="src-heading">%s</h2>
  <p class="body-text" style="margin-top:16px;">%s</p>
  <p class="body-text" style="margin-top:16px;">%s <a href="https://www.geonames.org/" target="_blank" rel="noopener">GeoNames</a> (<a href="https://creativecommons.org/licenses/by/4.0/" target="_blank" rel="noopener">CC BY 4.0</a>).</p>
  <p class="body-text" style="margin-top:16px;">%s <a href="sms:+14077804136">407-780-4136</a>.</p>
</div></section>
''' % (esc(t['eyebrow']), esc(t['h1'].format(y=y)), esc(t['lead']), esc(t['disc']), esc(t['last'].format(d=day(doc['checked'], lang))), rule_row(lang), esc(t['up']), esc(t['noscript']), form, esc(t['n1']), esc(t['nn']), t['unit'], esc(json.dumps(t['js'], ensure_ascii=False)), esc(t['none']), listing,
       esc(t['feed']), esc(t['feedp']), SITE, feed, esc(t['feedb']), esc(t['feedd']), esc(t['tent']), esc(t['tentp']), ''.join(w(z) for z in tent), esc(t['mats']), esc(t['matsp']),
       ''.join('<a href="%s"><strong>%s</strong>%s</a>' % (a, esc(b), esc(c)) for a, b, c in t['links'] if exists(a)), esc(t['src']), esc(t['srcp']), esc(t['geo']), esc(t['miss'])) + JS.replace('__STATES__', states(lang))
    url = SITE + ('/pt/' if lang == 'pt' else '/') + CAL
    ld = [{'@context': 'https://schema.org', '@type': 'CollectionPage', 'url': url, 'name': t['h1'].format(y=y), 'description': t['desc'].format(y=y), 'inLanguage': 'pt-BR' if lang == 'pt' else 'en', 'dateModified': doc['checked'],
           'isPartOf': {'@id': SITE + '/#website'}, 'publisher': {'@id': SITE + '/#business'},
           'mainEntity': {'@type': 'ItemList', 'numberOfItems': len(ev), 'itemListOrder': 'https://schema.org/ItemListOrderAscending',
                          'itemListElement': [{'@type': 'ListItem', 'position': i + 1, 'name': '%s, %s, %s' % (x['title'], span(x, lang), place(x)), 'url': SITE + guide(x, lang)[0] if guide(x, lang) else url + '#' + x['id']} for i, x in enumerate(ev)]}}]
    return dict(title=t['title'].format(y=y), desc=t['desc'].format(y=y), crumb=t['crumb'], ld=ld, twin=True), main


OWN = {}          # address -> True for every page this stage writes
RULES = {}        # organizer -> the address of its rules page
RULEROW = []      # (address, name) of every rules page, for the row at the top of the calendar
HUB = 'jiu-jitsu-tournament-rules'
GUIDE = {}        # (event id, language) -> (address, teaser) for an event that has a page of its own here


def guide(x, lang): return GUIDE.get((x['id'], lang)) or GUIDE.get((x['id'], 'en'))


def exists(path):
    p = path.strip('/'); return path in OWN or os.path.exists(os.path.join(ROOT, p + '.html'))


# ---------- the tabs over the tournament tools (owner, January 1, 2027: "Should their be tabs for "my weight classes" and "rules for me"") ----------
# Three pages of their own, each with its address and its place in Google, that feel like one tool: the row sits right over the tool, a tab opens the
# next page with the row at the top of the screen, and what a visitor picked on one page is already picked on the other (in this browser tab only, see ME).
NEAR, WEIGHT = 'jiu-jitsu-tournaments-near-me', 'jiu-jitsu-weight-classes'
TABS = {'en': ('Tournament tools', 'Tournaments', 'My Weight Class', 'Rules for Me'), 'pt': ('Ferramentas de campeonato', 'Campeonatos', 'Meu Peso', 'Regras para Mim')}
ME = '''var ME={get:function(){try{return JSON.parse(sessionStorage.getItem('tools.me'))||{};}catch(q){return {};}},set:function(v){try{var o=ME.get(),k;for(k in v)if(v[k])o[k]=v[k];sessionStorage.setItem('tools.me',JSON.stringify(o));}catch(q){}},
pick:function(f,names,step){var o=ME.get();names.forEach(function(k){var x=/^[A-Za-z0-9]{1,6}$/.test(o[k]||'')&&f.querySelector('input[name='+k+'][value="'+o[k]+'"]');if(x&&!x.parentNode.hidden)x.checked=true;if(step)step();});return o;}};
'''
TABJS = '''<script>
(function(){
  var n=document.getElementById('tools'),a=n.querySelector('a'),s,v; try{ s=sessionStorage; s.getItem('x'); }catch(e){ return; }
  if(!a.hasAttribute('aria-current')){ v=s.getItem('tools.from'); if(v&&/^\\/(pt\\/)?[a-z-]+#[^"<>\\s]*$/.test(v)) a.href=v; }
  n.addEventListener('click',function(e){ if(!e.target.closest('a')) return; try{ if(a.hasAttribute('aria-current')) s.setItem('tools.from',location.pathname+(location.hash||'#tools')); s.setItem('tools.go','1'); }catch(x){} });
  if(s.getItem('tools.go')){ s.removeItem('tools.go'); n.scrollIntoView(); addEventListener('load',function(){ n.scrollIntoView(); }); }
})();
</script>
'''


def tabs(slug, lang, main):
    """The row of tabs under the top of the page, on the tournament lists, the weight classes and the rules."""
    at = {CAL: 1, NEAR: 1, WEIGHT: 2, HUB: 3}.get(slug, 0)
    if not at and slug not in [a for a, _ in RULEROW] or '/' + WEIGHT not in OWN or '/' + HUB not in OWN: return main          # OWN, not exists(): the first page is written before the others are there
    t = TABS[lang]; to = (('/pt/' if lang == 'pt' else '/') + CAL if slug != NEAR else '/' + NEAR, '/' + WEIGHT, '/' + HUB)
    row = ''.join('<a href="%s#tools"%s%s data-ev="tool_tab" data-id="%s">%s</a>' % (u, ' aria-current="page"' if i == at else '', ' hreflang="en"' if lang == 'pt' and i > 1 else '', ('tournaments', 'weight', 'rules')[i - 1], esc(w)) for i, (u, w) in enumerate(zip(to, t[1:]), 1))
    return main.replace('</section>\n', '</section>\n<nav class="tl" id="tools" aria-label="%s">%s</nav>\n%s' % (esc(t[0]), row, TABJS), 1)


# ---------- a page on the site's own chrome ----------
def write(slug, lang, meta, main):
    main = tabs(slug, lang, main)
    # "shell" names the page whose top, foot and styles the new page takes. A town page takes the Oviedo page, which holds the styles of a town page
    s = open(os.path.join(ROOT, ('pt/' if lang == 'pt' else '') + meta.get('shell', 'competition-team') + '.html'), encoding='utf-8').read()
    path = ('/pt/' if lang == 'pt' else '/') + slug; url = SITE + path; twin = meta.get('twin'); q = lambda v: esc(v)
    s = re.sub(r'(?s)<title>.*?</title>', lambda m: '<title>%s</title>' % html.escape(meta['title'], quote=False), s, count=1)
    s = re.sub(r'(<meta name="description" content=")[^"]*"', lambda m: m[1] + q(meta['desc']) + '"', s, count=1)
    s = re.sub(r'<link rel="canonical"[^>]*>', '<link rel="canonical" href="%s">' % url, s, count=1)
    s = re.sub(r'<link rel="alternate" hreflang="[^>]*>\n?', '', s)
    if twin: s = s.replace('<link rel="canonical" href="%s">' % url, '<link rel="canonical" href="%s">' % url + ''.join('\n<link rel="alternate" hreflang="%s" href="%s%s%s">' % (c, SITE, p, slug) for c, p in (('en', '/'), ('pt-BR', '/pt/'), ('x-default', '/'))), 1)
    s = re.sub(r'(<meta property="og:url" content=")[^"]*"', lambda m: m[1] + url + '"', s)
    s = re.sub(r'(<meta (?:property="og:title"|name="twitter:title") content=")[^"]*"', lambda m: m[1] + q(meta['title']) + '"', s)
    s = re.sub(r'(<meta (?:property="og:description"|name="twitter:description") content=")[^"]*"', lambda m: m[1] + q(meta['desc']) + '"', s)
    if meta.get('image'): s = re.sub(r'(<meta (?:property="og:image"|name="twitter:image") content=")[^"]*"', lambda m: m[1] + SITE + meta['image'] + '"', s)
    business = None
    for m in re.finditer(r'(?s)<script type="application/ld\+json">(.*?)</script>', s):
        d = json.loads(m[1])
        for g in d.get('@graph', [d]):
            if g.get('@type') == 'SportsActivityLocation': business = g
    trail = [('Início' if lang == 'pt' else 'Home', SITE + ('/pt' if lang == 'pt' else '/'))] + ([(meta['parent'][0], SITE + meta['parent'][1])] if meta.get('parent') else []) + [(meta['crumb'], url)]
    crumbs = {'@type': 'BreadcrumbList', 'itemListElement': [{'@type': 'ListItem', 'position': i, 'name': n, 'item': u} for i, (n, u) in enumerate(trail, 1)]}
    s = re.sub(r'(?s)<script type="application/ld\+json">.*?</script>\s*', '', s)
    blocks = [{'@context': 'https://schema.org', '@graph': [crumbs] + ([business] if business else [])}] + meta.get('ld', [])
    s = s.replace('</head>', ''.join('<script type="application/ld+json">%s</script>\n' % json.dumps(b, ensure_ascii=False, separators=(',', ':')).replace('</', '<\\/') for b in blocks) + '</head>', 1)
    s = re.sub(r'(?s)(<main\b[^>]*>).*?(</main>)', lambda m: m[1] + '\n\n' + (main.strip() + '\n' + TRACK).strip() + '\n\n' + m[2], s, count=1)
    other = ('/' if lang == 'pt' else '/pt/') + slug if twin else '/pt'
    s = re.sub(r'(<a href=")[^"]*("[^>]*data-lang-switch)', lambda m: m[1] + other + m[2], s)
    p = os.path.join(ROOT, path.strip('/') + '.html'); os.makedirs(os.path.dirname(p), exist_ok=True); put(p, s)
    if len(meta['desc']) > 160: print('CHECK: LIBRARY %s: the description is %d characters' % (path, len(meta['desc'])))
    words_ok(path, main)
    return path


def put(p, s):
    tmp = p + '.tmp'; open(tmp, 'w', encoding='utf-8', newline='').write(s); os.replace(tmp, p)


def words_ok(path, main):
    """The owner's writing rules: no dashes, no hyphens apart from Jiu-Jitsu and phone numbers, no UFC Gym."""
    t = html.unescape(re.sub(r'<[^>]+>', ' ', re.sub(r'(?s)<(script|style|code)[^>]*>.*?</\1>|<blockquote>\s*<p>.*?</p>', ' ', main)))      # a review is quoted as written
    for m in re.finditer(r'\S*[–—]\S*|[A-Za-zÀ-ÿ0-9]*[A-Za-zÀ-ÿ]-[A-Za-zÀ-ÿ]+', t):
        if not re.fullmatch(r'(?i)jiu-jitsu', m[0]): print('CHECK: LIBRARY %s: a dash or hyphen: %s' % (path, m[0]))
    if re.search(r'(?i)ufc gym|open mat with us|\bDFC\b', t): print('CHECK: LIBRARY %s: a name or phrase that is not allowed' % path)


# ---------- links on the other pages ----------
# The menu on phones and tablets (owner, December 31, 2026, 10:24 PM: on his iPhone the list was longer than the screen, did not scroll, and Free Trial could not be reached).
# Two columns, so that the whole menu fits on the screen of every phone held upright. On a shorter screen the list scrolls and the page behind it stays still.
# 100dvh is the part of the screen that Safari really shows; 100vh also counts the part under its address bar.
MENU = ('.nav-only-phone{display:none}@media(max-width:1279px){.nav-only-phone{display:block}html:has(.nav-links.open){overflow:hidden}'
        '.nav-links{height:calc(100vh - 70px);height:calc(100dvh - 70px);padding:8px 0 calc(28px + env(safe-area-inset-bottom));overscroll-behavior:contain;-webkit-overflow-scrolling:touch}'
        '.nav-links.open{display:grid;grid-template-columns:1fr 1fr;align-content:start}.nav-links li.nav-lang,.nav-links li:last-child{grid-column:1/-1}'
        '.nav-links a{padding:14px 8px}.nav-links a.nav-cta{margin:18px 30px 0;padding:12px 18px!important}}')


def footer_row(lang):
    a = '<a href="%s" style="color:var(--light-grey); font-size:13px; font-weight:300;">%s</a>'
    items = [(('/pt/' if lang == 'pt' else '/') + CAL, 'Campeonatos na Flórida' if lang == 'pt' else 'Florida Jiu-Jitsu Tournament Calendar'), ('/jiu-jitsu-tournaments-near-me', 'Campeonatos nos Estados Unidos' if lang == 'pt' else 'Tournaments Near Me'), ('/pt/enkashi' if lang == 'pt' else '/enkashi', 'Enkashi'), ('/visit', 'Visitantes' if lang == 'pt' else 'Visitors and Pan Week'),
             ('/florida-visitor-training', 'Onde treinar na Flórida' if lang == 'pt' else 'Visitor Training in Florida'), ('/florida-youth-jiu-jitsu-tournaments', 'Campeonatos infantis' if lang == 'pt' else 'Youth Tournament Guide'), ('/jiu-jitsu-tournament-rules', 'Regras dos campeonatos' if lang == 'pt' else 'Tournament Rules'), ('/jiu-jitsu-weight-classes', 'Categorias de peso' if lang == 'pt' else 'Weight Classes'), ('/bjj-gi-size-chart', 'Tamanhos de kimono' if lang == 'pt' else 'Gi Size Chart'), ('/sean-goolsby-jiu-jitsu', 'Vídeos do Sean' if lang == 'pt' else 'Technique Library'),
             (('/pt' if lang == 'pt' else '') + '/summer-camp', 'Colônia de férias 2027' if lang == 'pt' else 'Summer Camp 2027')]
    items = [i for i in items if exists(i[0])]
    return '<!--library--><br>\n<span style="color:var(--light-grey); font-size:13px; font-weight:300;">%s</span>\n%s\n<!--/library-->' % ('Recursos:' if lang == 'pt' else 'Resources:', '\n&nbsp;·&nbsp;\n'.join(a % (u, esc(w)) for u, w in items))


def link_pages():
    """The Resources row in every footer, the calendar and the rules in the top bar and the phone menu, and one sentence on the pages in links.json."""
    rows = load('links.json') if os.path.exists(os.path.join(LIB, 'links.json')) else {}
    seen = set()
    for d, dirs, fs in os.walk(ROOT):
        dirs[:] = [x for x in dirs if x not in ('.git', '.github', 'sync', 'images', 'fonts', 'favicon', 'api', 'calendar')]
        for f in fs:
            if not f.endswith('.html') or f.startswith('google'): continue
            p = os.path.join(d, f); name = os.path.relpath(p, ROOT).replace(os.sep, '/'); lang = 'pt' if name.startswith('pt/') else 'en'
            s = old = open(p, encoding='utf-8').read(); s = re.sub(r'(?s)<!--library-->.*?<!--/library-->', '', s)
            k = s.rfind('<footer'); end = re.compile(r'\s*</p>\s*</div>\s*<div class="footer-right">').search(s, k) if k > 0 else None
            if end: at = end.start(); s = s[:at] + footer_row(lang) + '\n      ' + s[at:].lstrip()
            elif k > 0: print('CHECK: LIBRARY %s: no place for the Resources row in the footer' % name)
            cal = ('/pt/' if lang == 'pt' else '/') + CAL; word = 'Campeonatos' if lang == 'pt' else 'Tournaments'
            rules = '<a href="/%s" aria-label="%s">%s</a>' % ((HUB, 'Regras dos campeonatos', 'Regras') if lang == 'pt' else (HUB, 'Tournament Rules', 'Rules')) if exists('/' + HUB) else ''
            s = re.sub(r'(<div class="nav-contact">)', lambda m: m[1] + '<!--library--><a href="%s">%s</a>%s<!--/library-->' % (cal, word, rules), s, count=1)
            s = re.sub(r'(<li><a href="/(?:pt/)?free-trial" class="nav-cta">)', lambda m: '<!--library--><li class="nav-only-phone"><a href="%s">%s</a></li>%s<style>%s</style><!--/library-->' % (cal, word, rules and '<li class="nav-only-phone">%s</li>' % rules, MENU) + m[1], s, count=1)
            for r in rows.get(name, []):
                if r['after'] not in s: print('CHECK: LIBRARY %s: no place for the link after "%s"' % (name, r['after'][:80])); continue
                s = s.replace(r['after'], r['after'] + '<!--library-->' + r['html'] + '<!--/library-->', 1); seen.add(name)
            if s != old: put(p, s)
    for n in set(rows) - seen: print('CHECK: LIBRARY %s: a link was not placed' % n)


def llms():
    p = os.path.join(ROOT, 'llms.txt'); s = re.sub(r'(?s)\n*## Resources\n.*?(?=\n## |\Z)', '', open(p, encoding='utf-8').read()).rstrip()
    ev = [x for x in upcoming() if x['state'] == 'FL']
    L = ['', '', '## Resources', '- Florida Jiu-Jitsu tournament calendar, checked every Monday, last full check %s: %s/%s' % (load('events.json')['checked'], SITE, CAL)] + ['- %s: %s%s' % (m['llms'], SITE, u) for u, m in OWN.items() if isinstance(m, dict) and m.get('llms')]
    L += ['- Next Florida tournaments:'] + ['  - %s: %s, %s. %s' % (span(x, 'en'), x['title'], place(x), x['url']) for x in ev[:12]]
    put(p, s + '\n'.join(L) + '\n')


def sitemap():
    """New addresses go in; then finish.sitemap() gives every page the date of its last real change."""
    p = os.path.join(ROOT, 'sitemap.xml'); s = open(p, encoding='utf-8').read()
    add = ''.join('  <url>\n    <loc>%s%s</loc>\n    <lastmod>%s</lastmod>\n  </url>\n' % (SITE, u, TODAY) for u in OWN if '<loc>%s%s</loc>' % (SITE, u) not in s)
    put(p, s.replace('</urlset>', add + '</urlset>'))
    sys.path.insert(0, os.path.join(ROOT, 'sync')); import finish; finish.sitemap(ROOT, TODAY)


def forwards():
    """The old camp addresses, which the gym's site sends to its home page, open the camp page here."""
    p = os.path.join(ROOT, 'vercel.json'); old = open(p, encoding='utf-8').read(); v = json.loads(old)
    for r in v['redirects']:
        if r.get('source') in ('/camp', '/kids-camp') and exists('/summer-camp'): r['destination'] = '/summer-camp'
    new = json.dumps(v, indent=2, ensure_ascii=False)
    if new != old: put(p, new)


def build():
    bad = problems(load('events.json'), load('watchlist.json'))
    if bad: print('\n'.join('CHECK: LIBRARY ' + b for b in bad)); raise SystemExit('the tournament data is not good, no page was written')
    OWN.clear(); pages = []
    for u in ('/' + CAL, '/pt/' + CAL): OWN[u] = True
    pdir = os.path.join(LIB, 'pages')
    for f in sorted(os.listdir(pdir)) if os.path.isdir(pdir) else []:
        m = re.match(r'(.+)\.(en|pt)\.json$', f)
        if m: meta = json.load(open(os.path.join(pdir, f), encoding='utf-8')); pages.append((m[1], m[2], meta)); OWN[('/pt/' if m[2] == 'pt' else '/') + m[1]] = meta
    import library_rules, library_sizes, library_us; rules = [x for x in library_rules.pages() + library_sizes.pages() + library_us.pages() if x[2] or exists('/' + x[0])]      # a page with a problem keeps its last good file; a new one waits
    for slug, meta, body in rules: OWN['/' + slug] = meta
    RULEROW[:] = library_rules.row(); RULES.clear(); RULES.update({x['org']: library_rules.link(x['org']) for x in load('events.json')['events']})
    adir = os.path.join(LIB, 'assets')
    if os.path.isdir(adir): shutil.copytree(adir, ROOT, dirs_exist_ok=True)
    for slug, meta, body in rules:
        if body: write(slug, 'en', meta, body)
    GUIDE.clear(); GUIDE.update({(m['event'], lang): (('/pt/' if lang == 'pt' else '/') + slug, m.get('teaser', '')) for slug, lang, m in pages if m.get('event')})
    for slug, lang, meta in pages:
        body = open(os.path.join(pdir, '%s.%s.html' % (slug, lang)), encoding='utf-8').read()
        if meta.get('event'): meta = dict(meta, ld=meta.get('ld', []) + event_data(slug, lang, meta))
        if meta.get('faq'): body = body.replace('{{faq}}', faq(meta['faq'])); meta = dict(meta, ld=meta.get('ld', []) + [faq_data(meta['faq'], lang)])
        write(slug, lang, meta, fill(body, lang))
    cdir = os.path.join(ROOT, 'calendar'); os.makedirs(cdir, exist_ok=True); ev = upcoming(); keep = {CAL + '.ics', 'places.json', 'us'} | {e + '.ics' for e, _ in GUIDE}      # a guide links to its calendar file, also after the event
    put(os.path.join(cdir, 'places.json'), json.dumps(PLACES, ensure_ascii=False, separators=(',', ':')) + '\n')
    for x in ev:
        if x['state'] == 'FL' and not spot(x): print('CHECK: LIBRARY %s: the search does not know where %s is, add "zip": the ZIP code of the venue' % (x['id'], x['city']))
    for x in ev: put(os.path.join(cdir, x['id'] + '.ics'), ics([x])); keep.add(x['id'] + '.ics')
    put(os.path.join(cdir, CAL + '.ics'), ics([x for x in ev if x['state'] == 'FL'], 'Florida Jiu-Jitsu Tournaments'))
    for f in os.listdir(cdir):
        if f not in keep: os.remove(os.path.join(cdir, f))
    for lang in ('en', 'pt'): meta, main = calendar(lang); write(CAL, lang, meta, main)
    link_pages(); forwards(); llms()
    import look, pictures, modern                                     # the resource pages get the site's typeface and photos like all others
    for n in look.site(ROOT) + pictures.site(ROOT) + modern.site(ROOT): print('CHECK: ' + n)
    sitemap()
    for s in sorted(MISSING): print('CHECK: LIBRARY no Portuguese for:', s)
    print('library:', len(OWN), 'pages,', len(ev), 'upcoming events,', sum(x['state'] == 'FL' for x in ev), 'in Florida, last full check', load('events.json')['checked'])


LIBCSS = '''<style>
.lib{max-width:1000px;padding-top:70px;padding-bottom:70px}
.lib h2{margin-bottom:20px;font-size:clamp(32px,4.4vw,48px)}.lib h3{margin:30px 0 12px;font-size:28px;color:var(--green)}
.lib .body-text{margin-bottom:16px;max-width:760px}.lib .body-text a,.lib-l a,.lib-ev a,.lib-t a{text-decoration:underline;text-underline-offset:3px}
.lib-l,.lib-ev{margin:0 0 20px 22px;color:var(--grey);font-size:18px;max-width:760px}.lib-l li,.lib-ev li{margin-bottom:10px;padding-left:4px}.lib-l strong,.lib-ev strong{color:#fff}
.lib-2{display:grid;grid-template-columns:1fr minmax(0,360px);gap:48px;align-items:start}
.lib-fig{margin:8px 0 0;max-width:360px}.lib-fig img{width:100%;height:auto;border:1px solid rgba(255,255,255,.2)}.lib-fig figcaption{margin-top:10px;font-size:16px;color:#b5b5b5}
.lib .results-table-wrap{margin:8px 0 24px}.lib-t{width:100%;border-collapse:collapse;font-size:17px;min-width:720px}.lib-t th,.lib-t td{padding:14px 12px;text-align:left;vertical-align:top;border-top:1px solid rgba(255,255,255,.16)}.lib-t th[scope=row]{color:#fff}.lib-t td{color:var(--grey)}.lib-s{font-size:15px;font-weight:400;color:#b5b5b5}
@media(max-width:820px){.lib-2{grid-template-columns:1fr;gap:28px}.lib-t{min-width:0}.lib-t thead{display:none}.lib-t tr{display:block;padding:14px 0;border-top:1px solid rgba(255,255,255,.2)}.lib-t th,.lib-t td{display:block;border:0;padding:3px 0}.lib-t th[scope=row]{font-size:20px}.lib-t tr{padding:14px 16px}.lib-t td[data-l]:before{content:attr(data-l) ': ';color:#fff;font-weight:700}}
</style>'''


def saturdays(lang, n=4):
    """The next first Saturdays of the month (owner's standing rule, November 21, 2026). skip.json can hold dates without a class."""
    skip = load('skip.json') if os.path.exists(os.path.join(LIB, 'skip.json')) else []; out, y, m = [], NOW.year, NOW.month
    while len(out) < n:
        d = datetime.date(y, m, 1); d += datetime.timedelta(days=(5 - d.weekday()) % 7)
        if d >= NOW.date() and d.isoformat() not in skip: out.append(d.isoformat())
        y, m = (y + 1, 1) if m == 12 else (y, m + 1)
    return '<ul class="lib-l">' + ''.join('<li>%s</li>' % esc(day(d, lang)) for d in out) + '</ul>'


# ---------- pages about one event ----------
DAYCSS = '''<style>
.dg-w{max-width:760px;margin:8px 0 18px}
.dg{width:100%;border-collapse:collapse;table-layout:fixed;font-size:17px}
.dg col.dg-n{width:34%}
.dg thead th{position:sticky;top:70px;z-index:1;padding:8px 2px;text-align:center;font-weight:700;line-height:1.2;color:#fff;background:#0A0A0A}
.dg thead th span{display:block;font-size:15px;font-weight:400;color:#b5b5b5}
.dg .dg-b th{padding:18px 0 6px;text-align:left;font-size:20px;color:var(--green)}
.dg tbody th[scope=row]{padding:9px 8px 9px 0;text-align:left;font-weight:400;color:var(--grey);line-height:1.2;border-top:1px solid rgba(255,255,255,.16)}
.dg td{padding:3px;border-top:1px solid rgba(255,255,255,.16)}
.dg td.on i{display:block;height:30px;background:var(--green)}
.dg td.may i{background:repeating-linear-gradient(135deg,var(--green) 0 5px,transparent 5px 10px);border:1px solid var(--green)}
@media(min-width:1280px){.dg thead th{top:100px}.lib h2{scroll-margin-top:40px}}
@media(max-width:480px){.dg{font-size:16px}.dg col.dg-n{width:36%}.dg thead th{font-size:16px}}
</style>'''
LONG = {'en': 'Monday Tuesday Wednesday Thursday Friday Saturday Sunday'.split(), 'pt': 'segunda terça quarta quinta sexta sábado domingo'.split()}


def days(name, lang):
    """{{days:NAME}} is the grid of who fights on which day, from sync/library/parts/NAME.json. The day is also written out in each cell, for screen readers and search engines."""
    d = load(os.path.join('parts', name + '.json')); cols = [(s, iso(s), s in d.get('maybe', [])) for s in d['days']]; pt = lang == 'pt'
    head = ''.join('<th scope="col">%s<span>%d%s</span></th>' % (esc(D[lang][a.weekday()]), a.day, '*' if m else '') for _, a, m in cols)
    out = ''
    for b in d['belts']:
        out += '<tr class="dg-b"><th colspan="%d" scope="colgroup">%s</th></tr>' % (len(cols) + 1, esc(b[lang]))
        for r in b['rows']:
            if set(r['on']) - {a.day for _, a, _ in cols}: print('CHECK: LIBRARY %s: %s, %s has a day that is not in the event' % (name, b['en'], r['en']))
            out += '<tr><th scope="row"><span class="sr-only">%s, </span>%s</th>%s</tr>' % (esc(b[lang]), esc(r[lang]), ''.join('<td class="on%s"><i></i><span class="sr-only">%s </span></td>' % (' may' if m else '', esc(LONG[lang][a.weekday()] + ((' se precisar' if pt else ' if needed') if m else ''))) if a.day in r['on'] else '<td></td>' for _, a, m in cols))
    return DAYCSS + '<div class="dg-w"><table class="dg"><caption class="sr-only">%s</caption><colgroup><col class="dg-n">%s</colgroup><thead><tr><th scope="col" style="text-align:left;">%s</th>%s</tr></thead><tbody>%s</tbody></table></div>' % (
        'Dias de luta por faixa e categoria' if pt else 'Fight days by belt and division', '<col>' * len(cols), M[lang][cols[0][1].month - 1].capitalize(), head, out)


def faq(pairs):
    return '\n'.join('    <div class="faq-item">\n      <button class="faq-question" type="button" id="faq-q-%d" aria-expanded="false" aria-controls="faq-a-%d">%s</button>\n      <div class="faq-answer" id="faq-a-%d" role="region" aria-labelledby="faq-q-%d" hidden><div class="faq-answer-inner">%s</div></div>\n    </div>' % (i, i, esc(q), i, i, a if '<a ' in a else esc(a)) for i, (q, a) in enumerate(pairs, 1))


def faq_data(pairs, lang):
    return {'@context': 'https://schema.org', '@type': 'FAQPage', 'inLanguage': 'pt-BR' if lang == 'pt' else 'en', 'mainEntity': [{'@type': 'Question', 'name': q, 'acceptedAnswer': {'@type': 'Answer', 'text': html.unescape(re.sub(r'<[^>]+>', '', a)) if '<a ' in a else a}} for q, a in pairs]}


def event_data(slug, lang, meta):
    """The event itself for search engines, from events.json, and a NOTE line when the page no longer fits the event it is about. Not a CHECK line: that would hold back the Monday refresh of the whole calendar."""
    x = next((y for y in upcoming() if y['id'] == meta['event']), None)
    if not x: print('NOTE: LIBRARY %s.%s: %s is over or no longer confirmed. Write the page for the next one and keep its address' % (slug, lang, meta['event'])); return []
    if meta.get('facts') != [x['start'], x['end'], x['deadline']]: print('NOTE: LIBRARY %s.%s: the page was written for %s, the calendar says %s. Correct the page, then "facts"' % (slug, lang, meta.get('facts'), [x['start'], x['end'], x['deadline']]))
    street = x['venue'].split(', ', 1)
    return [{'@context': 'https://schema.org', '@type': 'SportsEvent', 'name': x['title'] + ' ' + x['start'][:4], 'description': meta['desc'], 'startDate': x['start'], 'endDate': x['end'], 'eventStatus': 'https://schema.org/EventScheduled', 'eventAttendanceMode': 'https://schema.org/OfflineEventAttendanceMode',
             'sport': 'Brazilian Jiu-Jitsu', 'url': SITE + ('/pt/' if lang == 'pt' else '/') + slug, 'sameAs': x['url'], 'inLanguage': 'pt-BR' if lang == 'pt' else 'en',
             'location': {'@type': 'Place', 'name': street[0], 'address': {'@type': 'PostalAddress', 'streetAddress': street[-1], 'addressLocality': x['city'], 'addressRegion': x['state'], 'postalCode': x.get('zip', ''), 'addressCountry': x['country']}},
             'organizer': {'@type': 'SportsOrganization', 'name': meta.get('organizer', x['org']), 'url': meta.get('organizer_url', x['url'])}}]


def fill(body, lang):
    """{{events:youth}} and {{events:next}} on a page become a short list from the same data, so a date is written once."""
    def one(m):
        ev = [x for x in upcoming() if x['state'] == 'FL']
        if m[1] == 'youth': ev = [x for x in ev if re.search(r'(?i)kids|youth|teens|juvenile|girls', x['who'])]
        else: ev = ev[:int(m[2] or 6)]
        return '<ul class="lib-ev">' + ''.join('<li><strong>%s</strong> <a href="%s">%s</a>, %s%s</li>' % (esc(span(x, lang)), guide(x, lang)[0] if guide(x, lang) else '/%s#%s' % (CAL, x['id']), esc(x['title']), esc(place(x)), esc('. ' + x['who'] if m[1] == 'youth' else '')) for x in ev) + '</ul>'
    body = re.sub(r'\{\{include:([\w.-]+)\}\}', lambda m: open(os.path.join(LIB, 'parts', m[1]), encoding='utf-8').read().strip(), body)
    body = body.replace('{{css}}', LIBCSS).replace('{{saturdays}}', saturdays(lang))
    if '{{pic:' in body:
        import pictures
        body = re.sub(r'\{\{pic:([\w-]+)\}\}', lambda m: pictures.pic(m[1], lang, '', '(max-width: 960px) 92vw, 560px').replace('<picture class="pic">', '<picture>'), body)
    body = re.sub(r'\{\{days:([\w-]+)\}\}', lambda m: days(m[1], lang), body)
    return re.sub(r'\{\{events:(youth|next)(?::(\d+))?\}\}', one, body)


if __name__ == '__main__':
    if sys.argv[1:2] == ['check']:
        bad = problems(load('events.json'), load('watchlist.json')); print('\n'.join(bad) or 'the data is good'); sys.exit(bool(bad))
    if sys.argv[1:2] == ['refresh']:
        sys.path.insert(0, HERE); sys.dont_write_bytecode = True
        from library_refresh import refresh
        refresh(sys.argv[2])
    if sys.argv[1:2] == ['refresh-us']:
        sys.path.insert(0, HERE); sys.dont_write_bytecode = True
        import library_us; library_us.refresh(sys.argv[2])
    build()
