#!/usr/bin/env python3
"""Third stage of the build: Calasans Brazilian Jiu Jitsu teaches Jiu-Jitsu and nothing else, so the site says so.

Owner, December 30, 2026: "We need to put a schedule on the site that's just the jiu jitsu schedule", after he saw
boxing and Muay Thai class times and the heading "Inside Detroit Fight Company" on the preview.

calasans.py calls pre() on a page as stage one wrote it and clean() when its own work is done. Everything this
stage says comes from sync/jiujitsu.json, so wording is changed there and not in code:

  "en" and "pt"   rules for every page in that language
     "raw"        pairs, old then new, replaced in the page before anything else. "re:" in front makes old a pattern.
     "phrases"    pairs, pattern then new, run over the text, the attributes and the data blocks at the end.
     "blocks"     pairs, key then action, for one element: a paragraph, list item, heading, table cell, button,
                  option, caption or FAQ answer. The key is how its text starts as a visitor reads it, or "=" and
                  the whole text. The action is the new content, or null to take the element out (a table cell
                  takes its row, a question or an answer takes its FAQ entry), or "CARD" to take out the card it
                  sits in, or "QUOTE" to take out the review it sits in, or a list of pairs, old then new, to
                  change part of it and keep its links.
  "pages"         the same three lists for one page, read before the language lists, and "head": the title, the
                  search description, the main heading and, if they differ, the share title and description.
  "allow"         how a text starts that may still name another sport or the gym: coach biographies, the guides
                  that compare martial arts, the Step Up For Students listing, the text message consent lines.

The data blocks follow the page: the FAQPage block is written again from the FAQ entries a visitor sees, and every
other string goes through the same rules. Whatever still names boxing, Muay Thai, kickboxing, MMA or Detroit Fight
Company and is not on the allow list is printed by leftovers() as a CHECK line, so a sentence that arrives with a
later sync is seen and not published by accident.
"""
import html, json, os, re
import words

HERE = os.path.dirname(os.path.abspath(__file__))
D = json.load(open(os.path.join(HERE, 'jiujitsu.json'), encoding='utf-8'))
SPORT = re.compile(r'(?i)\bbox(?:ing|e|er|ers|eador\w*)\b|muay|kickbox|\bMMA\b|mixed martial|artes marciais mistas|Detroit Fight')
TAGS = ('p', 'h1', 'h2', 'h3', 'h4', 'th', 'td', 'button', 'option', 'figcaption', 'summary', 'dt', 'dd', 'li')
DROP, ROW, CARD, QUOTE = '\x00drop\x00', '\x00row\x00', '\x00card\x00', '\x00quote\x00'
CODE = re.compile(r'(?s)(<script\b[^>]*>.*?</script>|<style\b[^>]*>.*?</style>)')
LD = re.compile(r'(?s)^(<script type="application/ld\+json">)(.*)(</script>)$')
FAQ = re.compile(r'(?s)([ \t]*)<div class="faq-item">(\s*<button class="faq-question"[^>]*>)(.*?)(</button>\s*<div class="faq-answer"[^>]*>\s*'
                 r'<div class="faq-answer-inner">)(.*?)(</div>\s*</div>\s*</div>)(\n?)')
# class rows that are not Jiu-Jitsu, by the cell that names the class
OUT_ROW = re.compile(r'(?i)^(?:(?:youth|kids|adult) )?(?:box(?:ing|e)|muay thai|mma|kickboxing)\b(?!.*jiu)')
NOTES, USED = [], set()
# the source keeps the word on one line here and there; rules and phrases read it with or without that wrapper
NOWRAP = re.compile(r'<span style="white-space: ?nowrap;?">(Jiu-Jitsu)</span>')
JJ = r'(?:<span style="white-space: ?nowrap;?">)?Jiu-Jitsu(?:</span>)?'


def norm(t):
    """Text as a visitor reads it: no tags, single spaces, no space in front of a comma or a full stop."""
    t = html.unescape(re.sub(r'<[^>]+>', ' ', t)).replace('\xa0', ' ')
    return re.sub(r'\s+([,.;:!?])', r'\1', re.sub(r'\s+', ' ', t)).strip()


def rules(name, lang, kind):
    return D.get('pages', {}).get(name, {}).get(kind, []) if kind == 'head' else D.get('pages', {}).get(name, {}).get(kind, []) + D[lang].get(kind, [])


def find(table, text):
    for key, act in table:
        if (text == key[1:]) if key.startswith('=') else text.startswith(key):
            USED.add(key); return True, act
    return False, None


def subs(pairs, s, where, quiet=False):
    for old, new in zip(pairs[::2], pairs[1::2]):
        if old.startswith('re:'): s, n = re.subn(old[3:], new, s)
        else: n = s.count(old); s = s.replace(old, new)
        if not n and not quiet: NOTES.append('NO MATCH in %s: %s' % (where, old[:110]))
    return s


def act_on(act, inner, where):
    """The new content of one element, or one of the marks that take more than the element away."""
    if act is None: return DROP
    if act in ('CARD', 'QUOTE'): return CARD if act == 'CARD' else QUOTE
    if isinstance(act, list): return subs(act, NOWRAP.sub(r'\1', inner), where)
    m = re.match(r'(?s)^(\s*<a\b[^>]*>)(.*?)(</a>\s*)$', inner)
    if m and '<a ' not in act and '<a' not in m[2]: return m[1] + act + m[3]      # a link that fills the element stays a link
    return act


def elements(s, table, name):
    for tag in TAGS:
        def one(m):
            text = norm(m[3])
            if not text: return m[0]
            hit, act = find(table, text)
            if not hit: return m[0]
            new = act_on(act, m[3], name)
            if new is DROP:
                if tag in ('th', 'td'): return m[1] + ROW + m[4]
                if tag == 'button': return '%s<%s%s>%s</%s>%s' % (m[1], tag, m[2], DROP, tag, m[4])
                return ''
            return '%s<%s%s>%s</%s>%s' % (m[1], tag, m[2], new, tag, m[4])
        s = re.sub(r'(?s)([ \t]*)<%s\b([^>]*)>(.*?)</%s>(\n?)' % (tag, tag), one, s)
    return s


def rows(s):
    """Class tables: a row for another sport goes. Week tables then show each day's name on its first row again."""
    def tr(m):
        cells = [norm(c) for c in re.findall(r'(?s)<t[hd]\b[^>]*>(.*?)</t[hd]>', m[0])]
        cls = re.search(r'(?s)<td class="cls">(.*?)</td>', m[0])
        name = norm(cls[1]) if cls else (cells[0] if cells else '')
        return '' if ROW in m[0] or OUT_ROW.match(name) else m[0]
    s = re.sub(r'(?s)[ \t]*<tr\b[^>]*>(?:(?!</tr>).)*</tr>\n?', tr, s)
    row = re.compile(r'(?s)(<tr(?: class="[^"]*")?><th scope="row">)(?:<span class="sr-only">)?([^<]+?)(?:</span>)?(</th>)')
    def body(m):
        if 'class="cls"' not in m[0]: return m[0]
        seen = set()
        def day(r):
            first = r[2] not in seen; seen.add(r[2])
            return r[1] + (r[2] if first else '<span class="sr-only">' + r[2] + '</span>') + r[3]
        return row.sub(day, m[0])
    return re.sub(r'(?s)<tbody>.*?</tbody>', body, s)


def faq(s, table, name):
    """FAQ entries: the answer rules and the entries that go."""
    def one(m):
        q, a = m[3], m[5]
        if DROP in q: return ''
        hit, act = find(table, norm(a))
        if hit:
            a = act_on(act, a, name)
            if a is DROP: return ''
        return m[1] + '<div class="faq-item">' + m[2] + q + m[4] + a + m[6] + m[7]
    return FAQ.sub(one, s)


def phrases(s, lang):
    for pat, new in D[lang].get('phrases', []): s = re.sub(pat.replace('Jiu-Jitsu', JJ), new, s)
    return s


# Page data that is an address, a date or a code. It is never reworded: "Saturday" once became "Saturdays" on three
# pages and Google could no longer read the Saturday hours (found December 31, 2026).
FACTS = {'url', 'item', '@id', '@type', '@context', 'contentUrl', 'thumbnailUrl', 'hasMap', 'sameAs', 'image', 'logo', 'email', 'telephone',
         'dayOfWeek', 'opens', 'closes', 'startDate', 'endDate', 'uploadDate', 'datePublished', 'dateModified', 'foundingDate', 'duration', 'streetAddress',
         'addressLocality', 'addressRegion', 'postalCode', 'addressCountry', 'inLanguage', 'price', 'priceCurrency', 'priceRange', 'eventStatus', 'eventAttendanceMode'}


def data(block, table, lang, pairs, name=''):
    """One data block: the FAQ is written from the page, other strings follow the block rules and the phrases."""
    m = LD.match(block)
    if not m: return block
    try: d = json.loads(m[2])
    except ValueError: return block
    drop = set(D.get('data_drop', []))
    def text(x):
        hit, act = find(table, norm(x))
        if hit:
            if act is None: return None
            if isinstance(act, str) and act not in ('CARD', 'QUOTE'): x = norm(act)
            elif isinstance(act, list):      # the same pairs on plain text: a literal pair loses its tags first
                plain = [q if q.startswith('re:') else re.sub(r'<[^>]+>', '', q) for q in act]
                x = re.sub(r'\s+([,.;:!?])', r'\1', re.sub(r'  +', ' ', subs(plain, x, '', quiet=True))).strip()
        return words.data(name, lang, norm(phrases(x, lang)), D.get('allow', {}).get(lang, []))   # a phrase may add a link; data holds plain text
    def walk(x):
        if isinstance(x, list):
            out = [walk(y) for y in x if not (isinstance(y, str) and y in drop)]
            return [y for y in out if y is not None]
        if isinstance(x, dict):
            if x.get('@type') == 'FAQPage' and pairs:
                x['mainEntity'] = [{'@type': 'Question', 'name': q, 'acceptedAnswer': {'@type': 'Answer', 'text': a}} for q, a in pairs]
                return x
            if x.get('@type') == 'Question':
                q = text(x.get('name', '')); a = x.get('acceptedAnswer', {})
                t = text(a.get('text', '')) if isinstance(a, dict) else ''
                if q is None or t is None: return None
                x['name'] = q
                if isinstance(a, dict): a['text'] = t
                return x
            if x.get('@type') == 'Review' and SPORT.search(json.dumps(x, ensure_ascii=False)): return None
            for k in list(x):
                v = x[k]
                if isinstance(v, str):
                    if v in drop: del x[k]; continue
                    if k in FACTS: continue
                    t = text(v)
                    if t is None: del x[k]
                    else: x[k] = t
                else:
                    r = walk(v)
                    if r is None or r == []: del x[k]
                    else: x[k] = r
            return x
        return x
    d = walk(d)
    return '' if d is None else m[1] + json.dumps(d, ensure_ascii=False, separators=(',', ':')) + m[3]


def head(s, h):
    if not h: return s
    if 'title' in h:
        s = re.sub(r'(?s)<title>.*?</title>', lambda m: '<title>' + h['title'] + '</title>', s, count=1)
    if 'title' in h or 'og_title' in h:
        t = h.get('og_title', h.get('title'))
        s = re.sub(r'(<meta (?:property="og:title"|name="twitter:title") content=")[^"]*"', lambda m: m[1] + t + '"', s)
    if 'desc' in h:
        s = re.sub(r'(<meta name="description" content=")[^"]*"', lambda m: m[1] + h['desc'] + '"', s, count=1)
    if 'desc' in h or 'og_desc' in h:
        t = h.get('og_desc', h.get('desc'))
        s = re.sub(r'(<meta (?:property="og:description"|name="twitter:description") content=")[^"]*"', lambda m: m[1] + t + '"', s)
    if 'h1' in h:
        s = re.sub(r'(?s)(<h1\b[^>]*>).*?(</h1>)', lambda m: m[1] + h['h1'] + m[2], s, count=1)
    return s


def pre(name, s, lang):
    """On the page as stage one wrote it: the menu, the footer links and whatever needs a link that is still there."""
    page = D.get('pages', {}).get(name, {})
    if 'raw' not in page and lang == 'pt': page = D.get('pages', {}).get(name[3:], {})   # markup only changes are shared with the English twin
    s = subs(page.get('raw', []), s, name)
    return subs(D[lang].get('raw', []), s, name, quiet=True)             # the menu and footer are not on every page


def clean(name, s, lang, body=True):
    table = rules(name, lang, 'blocks')
    parts = CODE.split(s)
    if body:
        for i in range(0, len(parts), 2): parts[i] = elements(parts[i], table, name)
        s = ''.join(parts)
        s = re.sub(r'(?s)[ \t]*<div class="(?:sub-program-card|trial-prop|program-card)">(?:(?!<div\b).)*?' + CARD + r'.*?</div>\n?', '', s)
        s = re.sub(r'(?s)[ \t]*<blockquote\b[^>]*>(?:(?!</blockquote>).)*?' + QUOTE + r'.*?</blockquote>\n?', '', s)
        s = faq(rows(s), table, name)
        for mark in (DROP, ROW, CARD, QUOTE):
            if mark in s: NOTES.append('%s: a removal mark was left in the page (%r)' % (name, mark)); s = s.replace(mark, '')
        s = head(s, D.get('pages', {}).get(name, {}).get('head'))
    parts = CODE.split(s)
    for i in range(0, len(parts), 2): parts[i] = phrases(parts[i], lang)
    if body:                                     # stage four: this site's own wording, see sync/words.py
        s = ''.join(parts)
        if os.environ.get('WORDS_DUMP'):         # a copy of the page as it reaches stage four, to write entries against
            d = os.path.join(os.environ['WORDS_DUMP'], name); os.makedirs(os.path.dirname(d), exist_ok=True); open(d, 'w', encoding='utf-8').write(s)
        parts = CODE.split(words.apply(name, s, lang, D.get('allow', {}).get(lang, [])))
    pairs = [(norm(m[3]), norm(m[5])) for i in range(0, len(parts), 2) for m in FAQ.finditer(parts[i])] if body else []
    for i in range(1, len(parts), 2):
        if parts[i].startswith('<script type="application/ld+json">'): parts[i] = data(parts[i], table, lang, pairs, name)
    return ''.join(parts)


def texts(s):
    """Every text a visitor, a search engine or an assistant reads on a page, with where it sits."""
    parts = CODE.split(s); out = []
    for i, part in enumerate(parts):
        if i % 2:
            m = LD.match(part)
            if m:
                def walk(x, k=''):
                    if isinstance(x, dict):
                        for a, b in x.items(): walk(b, a)
                    elif isinstance(x, list):
                        for b in x: walk(b, k)
                    elif isinstance(x, str) and k not in ('url', 'item', '@id', 'sameAs', 'email', 'legalName', 'knowsAbout'): out.append(('data ' + k, x))
                try: walk(json.loads(m[2]))
                except ValueError: pass
            continue
        for tag in TAGS + ('title',):
            for m in re.finditer(r'(?s)<%s\b[^>]*>(.*?)</%s>' % (tag, tag), part):
                if tag == 'li' and re.search(r'<(?:p|ul|ol)\b', m[1]): continue
                t = norm(m[1])
                if t: out.append((tag, t))
        for m in re.finditer(r'(?s)<div class="(?:faq-answer-inner|header-logo|coach-summary)">(.*?)</div>', part): out.append(('div', norm(m[1])))
        for m in re.finditer(r'(?s)<a\b[^>]*class="[^"]*\bbtn\b[^"]*"[^>]*>(.*?)</a>', part): out.append(('button link', norm(m[1])))
        for m in re.finditer(r'<meta (?:name|property)="(description|og:title|og:description|twitter:title|twitter:description)" content="([^"]*)"', part): out.append(('meta ' + m[1], html.unescape(m[2])))
        for m in re.finditer(r'\b(alt|aria-label|title)="([^"]*)"', part):
            if m[2]: out.append((m[1], html.unescape(m[2])))
    return out


def leftovers(root, skip=()):
    """CHECK lines: text that still names another sport or the gym and is not on the allow list, and rules never used."""
    seen = {}
    for dirpath, dirs, files in os.walk(root):
        dirs[:] = [d for d in dirs if d not in ('.git', 'sync', 'images', 'fonts', 'video', 'favicon', 'api')]
        for f in sorted(files):
            name = os.path.relpath(os.path.join(dirpath, f), root).replace(os.sep, '/')
            if not f.endswith('.html') or f.startswith('google') or name in skip: continue
            lang = 'pt' if name.startswith('pt/') else 'en'; allow = D.get('allow', {}).get(lang, [])
            for where, t in texts(open(os.path.join(dirpath, f), encoding='utf-8').read()):
                if SPORT.search(t) and not any(t.startswith(a) for a in allow) and not any(t.startswith(a) for a in words.ALLOWED[lang]): seen.setdefault((lang, t), [where, []])[1].append(name)
    for (lang, t), (where, pages) in sorted(seen.items(), key=lambda kv: (kv[0][0], kv[1][1][0], kv[0][1])):
        NOTES.append('LEFT %s [%s] %s: %s' % (lang, where, ', '.join(sorted(set(pages))[:3]) + (' and %d more' % (len(set(pages)) - 3) if len(set(pages)) > 3 else ''), t[:210]))
    for lang in ('en', 'pt'):
        for key, _ in D[lang].get('blocks', []):
            if key not in USED: NOTES.append('RULE NEVER USED (%s): %s' % (lang, key[:90]))
    for name, page in D.get('pages', {}).items():
        for key, _ in page.get('blocks', []):
            if key not in USED: NOTES.append('RULE NEVER USED (%s): %s' % (name, key[:90]))
    return NOTES
