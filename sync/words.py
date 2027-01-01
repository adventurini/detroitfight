#!/usr/bin/env python3
"""Fourth stage of the build: the site in its own words.

Owner, December 30, 2026: "Rewrite the whole site using similar meaning, but keeping less than 10% of the words".
Stages one to three copy detroitfight.com and change names, numbers and sports, so a search engine still reads
the same sentences on two addresses. This stage swaps each block of copy for wording written for this site.

sync/words/<en or pt>/<page>.json holds one page's wording as pairs: the old text of a block, then the new text.
A block is a run of text as a visitor reads it: a paragraph, a heading, a list item, a table cell, a button, an
FAQ answer. Three kinds carry a prefix on the old text: "desc:" the search description, "alt:" a picture's
description, "data:" a text that only the structured data holds. Inside a block a link or a bold run shows as
{1}...{/1}, a line break as {br}, a picture or icon as {1/}. The new text carries the same marks. A link may not
be left out and none may be added. An entry written for one page is used on every page that holds the same
block, unless that page has an entry of its own. "cell:" in front of the old text keeps an entry to table cells
(the class name in a schedule row), so the same words in a heading or a link stay as they are.

sync/words/keep.json lists what needs no entry. "en" and "pt": how a block starts that stays word for word on
purpose, such as the text message consent lines (the wording registered with the phone carriers). "already": per
language, blocks that stages one to three wrote for this site and that share no wording with detroitfight.com.
"names": names of services and pages that the structured data holds as they are.
"own": pages this stage leaves alone. A Google review (a block inside a blockquote) and a table cell under nine
words (a class time, an event, a place) need no entry either: a quote is never reworded and a fact has one name.

CHECK lines (the build is clean when it prints none):
  NO OWN WORDING       a block of five words or more has no entry and is not kept. It is new or changed on
                       detroitfight.com. Write its entry.
  WORDING NEVER USED   an entry whose old text is on no page any more. Delete it or write it again.
  WORDING <problem>    an entry that breaks a rule: marks that do not match, a dash or a hyphen, a banned word,
                       a search description over 155 characters.

python3 sync/words.py <folder> [page ...] prints the blocks that still need an entry. <folder> is a copy of the
pages as they reach this stage: run the build with WORDS_DUMP=<folder> to get it.
"""
import html, json, os, re, sys
from html.parser import HTMLParser

HERE = os.path.dirname(os.path.abspath(__file__))
DIR = os.path.join(HERE, 'words')
VOID = {'br', 'img', 'input', 'meta', 'link', 'hr', 'source', 'wbr', 'area', 'base', 'col', 'embed', 'track', 'param'}
SKIP = {'script', 'style', 'noscript', 'template', 'iframe', 'textarea', 'head', 'title'}
ATOM = {'br', 'wbr', 'img', 'svg', 'input'}
INLINE = {'a', 'strong', 'em', 'b', 'i', 'span', 'small', 'sup', 'sub', 'abbr', 'u', 'mark', 'time', 'cite', 'code', 's', 'q'}
IMPLIED = {'p': {'p'}, 'li': {'li'}, 'option': {'option'}, 'td': {'td', 'th'}, 'th': {'td', 'th'}, 'tr': {'tr', 'td', 'th'},
           'dt': {'dt', 'dd'}, 'dd': {'dt', 'dd'}}
NOWRAP = re.compile(r'<span style="white-space: ?nowrap;?">$')
MARK = re.compile(r'\{(/?)(\d+)(/?)\}|\{br\}')
PHONE = re.compile(r'\(?\b\d{3}\)?[ -]\d{3}-\d{4}\b')
BANNED = re.compile(r'(?i)\bUFC\b|\bDFC\b(?! Orlando)|Detroit Fight Co\b|open mat|open gym|drop ?in\b|enrollment kit|tatame aberto|treino livre'
                    r'|kit de matr|luta agarrada|vice campe'
                    # Owner, January 1, 2027: "No one says jiu jitsu without the gi". The styles are named Gi and No Gi
                    r'|with(?:out| no)(?: the| a)? (?:gi|kimono)\b|gi and without|minus the kimono|kimono comes off|jiu-jitsu with the gi\b')
NOTES, USED = [], set()
PLAIN = {}                                         # page: the old plain text of each block it swapped, and the new
ALLOWED = {'en': set(), 'pt': set()}               # new texts whose old text was on stage three's allow list
_cache = {}


class Doc(HTMLParser):
    """The page as a tree with the place of every tag in the source, so a block is swapped and nothing else moves."""
    def __init__(self, src):
        super().__init__(convert_charrefs=False)
        self.src = src; self.lines = [0] + [m.end() for m in re.finditer('\n', src)]
        self.root = dict(tag='#root', attrs={}, raw='', start=0, open_end=0, close=len(src), end=len(src), kids=[])
        self.stack = [self.root]; self.last = 0
        self.feed(src); self.close()
        self.text(len(src))
        for n in self.stack[1:]: n['close'] = n['end'] = len(src)

    def off(self):
        line, col = self.getpos(); return self.lines[line - 1] + col

    def text(self, upto):
        if upto > self.last: self.stack[-1]['kids'].append(dict(start=self.last, end=upto))
        self.last = max(self.last, upto)

    def shut(self, n, at, end):
        n['close'], n['end'] = at, end

    def handle_starttag(self, tag, attrs, void=False):
        o = self.off(); raw = self.get_starttag_text(); self.text(o)
        while len(self.stack) > 1 and self.stack[-1]['tag'] in IMPLIED.get(tag, ()): self.shut(self.stack.pop(), o, o)
        n = dict(tag=tag, attrs=dict((k, v or '') for k, v in attrs), raw=raw, start=o, open_end=o + len(raw), kids=[])
        self.stack[-1]['kids'].append(n); self.last = n['open_end']
        if void or tag in VOID: self.shut(n, n['open_end'], n['open_end'])
        else: self.stack.append(n)

    def handle_startendtag(self, tag, attrs):
        self.handle_starttag(tag, attrs, void=True)

    def handle_endtag(self, tag):
        o = self.off(); e = self.src.index('>', o) + 1; self.text(o); self.last = e
        for k in range(len(self.stack) - 1, 0, -1):
            if self.stack[k]['tag'] == tag:
                for n in self.stack[k + 1:]: self.shut(n, o, o)
                self.shut(self.stack[k], o, e); del self.stack[k:]
                return

    def other(self, close):
        o = self.off(); self.text(o); self.last = self.src.index(close, o) + len(close)

    def handle_comment(self, data): self.other('-->')
    def handle_decl(self, decl): self.other('>')
    def handle_pi(self, data): self.other('>')
    def unknown_decl(self, data): self.other('>')


def is_text(n): return 'tag' not in n


def raw_text(n, src):
    if is_text(n): return html.unescape(src[n['start']:n['end']]).replace('\xa0', ' ')
    return '' if n['tag'] in ATOM or n['tag'] in SKIP else ''.join(raw_text(k, src) for k in n['kids'])


def pure(n):
    """A node that sits inside a sentence: text, a line break, an icon, or a link or bold run holding only such."""
    return is_text(n) or n['tag'] in ATOM or (n['tag'] in INLINE and all(pure(k) for k in n['kids']))


def lettered(n, src): return bool(re.search(r'[^\W\d_]', raw_text(n, src)))


def chrome(n):
    c = n['attrs'].get('class', '').split()
    return n['tag'] in ('nav', 'footer') or (n['tag'] == 'header' and 'site-header' in c) or 'sticky-book' in c \
        or 'mobile-nav' in c or n['attrs'].get('id') == 'sticky-book'


def tokens(nodes, src, tags, flags):
    out = []
    for n in nodes:
        if is_text(n): out.append(raw_text(n, src))
        elif n['tag'] == 'br': out.append('{br}')
        elif n['tag'] in ATOM: tags.append((src[n['start']:n['end']], None)); out.append('{%d/}' % len(tags))
        elif n['tag'] == 'span' and NOWRAP.match(n['raw']) and raw_text(n, src).strip() == 'Jiu-Jitsu':
            flags['nowrap'] = True; out.append('Jiu-Jitsu')
        else:
            tags.append((n['raw'], src[n['close']:n['end']])); k = len(tags)
            out.append('{%d}%s{/%d}' % (k, tokens(n['kids'], src, tags, flags), k))
    return ''.join(out)


def tidy(t):
    t = re.sub(r'\s+', ' ', t).strip()
    return re.sub(r' ?\{br\} ?', '{br}', t)


def plain(key):
    """A block as plain text, the way stage three reads a page: no marks, no space in front of a comma or a stop."""
    t = re.sub(r'\s+', ' ', MARK.sub(' ', key)).strip()
    return re.sub(r'\s+([,.;:!?])', r'\1', t)


def blocks(src):
    """Every block of a page in reading order: where it sits in the source, its text with marks, what it sits in."""
    doc = Doc(src); out = []

    def block(run, ctx):
        tags, flags = [], {}
        key = tidy(tokens(run, src, tags, flags))
        if not re.search(r'[^\W\d_]', plain(key)): return
        out.append(dict(start=run[0]['start'], end=run[-1]['end'], key=key, tags=tags, nowrap=flags.get('nowrap', False),
                        words=len(plain(key).split()), inside=[a['tag'] for a in ctx], chrome=any(chrome(a) for a in ctx),
                        faq=any('faq-answer' in a['attrs'].get('class', '') for a in ctx),
                        quote=any(a['tag'] == 'blockquote' for a in ctx), form=any(a['tag'] == 'form' for a in ctx)))

    def flush(run, ctx):
        while run and not lettered(run[0], src): run = run[1:]
        while run and not lettered(run[-1], src): run = run[:-1]
        if not run: return
        if len(run) == 1 and not is_text(run[0]):
            n = run[0]
            if not (n['tag'] == 'span' and NOWRAP.match(n['raw'])): return walk(n, ctx)     # a link that fills its place
        if len(run) > 1 and not any(is_text(n) and lettered(n, src) for n in run):        # buttons side by side
            for n in run:
                if not is_text(n) and lettered(n, src): flush([n], ctx)
            return
        block(run, ctx)

    def walk(node, ctx):
        ctx = ctx + [node]; run = []
        for k in node['kids']:
            if not is_text(k) and k['tag'] in SKIP: flush(run, ctx); run = []
            elif pure(k): run.append(k)
            else: flush(run, ctx); run = []; walk(k, ctx)
        flush(run, ctx)

    walk(doc.root, [])
    out.sort(key=lambda b: b['start'])
    return out


def rebuild(new, b):
    out = []; pos = 0
    # The word Jiu-Jitsu never splits across two lines in a heading or on a button
    keep = b['nowrap'] or any(t in b['inside'] for t in ('h1', 'h2', 'h3', 'h4', 'button'))
    def text(t):
        t = html.escape(t, quote=False)
        return t.replace('Jiu-Jitsu', '<span style="white-space: nowrap;">Jiu-Jitsu</span>') if keep else t
    for m in MARK.finditer(new):
        out.append(text(new[pos:m.start()])); pos = m.end()
        if m[0] == '{br}': out.append('<br>')
        else:
            tag = b['tags'][int(m[2]) - 1]
            out.append(tag[1] if m[1] else tag[0])
    out.append(text(new[pos:]))
    return ''.join(out)


def problems(old, new, tags, lang, kind=''):
    """What is wrong with one entry, as a list of short notes."""
    bad = []
    seen = MARK.findall(new); opened = []
    for close, num, atom in seen:
        if not num: continue
        k = int(num)
        if k > len(tags): bad.append('mark {%s} is not in the old text' % num); continue
        if atom or tags[k - 1][1] is None:
            if not atom or tags[k - 1][1] is not None: bad.append('mark %s is the wrong kind' % num)
        elif close:
            if not opened or opened[-1] != k: bad.append('mark {/%s} closes out of turn' % num)
            else: opened.pop()
        else: opened.append(k)
    if opened: bad.append('mark {%d} is never closed' % opened[0])
    for k, tag in enumerate(tags, 1):
        want = tag[1] is None or tag[0].startswith('<a')
        n = len(re.findall(r'\{%d/?\}' % k, new))
        if n > 1 or (want and n != 1): bad.append('mark %d must be there once (%s)' % (k, 'a link' if tag[0].startswith('<a') else 'an icon or a run'))
    bare = PHONE.sub('', MARK.sub('', new)).replace('Jiu-Jitsu', '')
    if re.search(r'[-‐‑‒–—―]', bare): bad.append('a dash or hyphen')
    m = BANNED.search(new)
    if m: bad.append('banned: ' + m[0])
    if lang == 'pt' and re.search(r'\b\d{1,2}(?::\d\d)? ?(?:AM|PM)\b', new): bad.append('AM or PM on a Portuguese page')
    if kind == 'desc' and len(new) > 155: bad.append('description is %d characters' % len(new))
    if '  ' in new or new != new.strip(): bad.append('stray spaces')
    return bad


def load(lang):
    """All of one language's entries: by page, and together for the blocks that pages share."""
    if lang in _cache: return _cache[lang]
    pages, shared = {}, {}
    root = os.path.join(DIR, lang)
    for d, _, files in sorted(os.walk(root)):
        for f in sorted(files):
            if not f.endswith('.json'): continue
            name = os.path.relpath(os.path.join(d, f), root).replace(os.sep, '/')[:-5] + '.html'
            pages[name] = json.load(open(os.path.join(d, f), encoding='utf-8'))
            for k, v in pages[name].items(): shared.setdefault(k, v)
    _cache[lang] = (pages, shared)
    return _cache[lang]


def keep():
    if 'keep' not in _cache:
        f = os.path.join(DIR, 'keep.json')
        _cache['keep'] = json.load(open(f, encoding='utf-8')) if os.path.exists(f) else {}
    return _cache['keep']


def kept(text, lang):
    k = keep()
    return any(text.startswith(x) for x in k.get(lang, [])) or text in k.get('already', {}).get(lang, []) or text in k.get('names', {}).get(lang, [])


def fixed(b, lang):
    """A block that needs no entry: a review, a kept text, a short table cell (a class time, a name, a place)."""
    return b['quote'] or kept(plain(b['key']), lang) or (b['words'] < 9 and in_cell(b))


def entry(name, lang, key, cell=False):
    pages, shared = load(lang)
    own = pages.get(name[3:] if lang == 'pt' else name, {})
    for k in (['cell:' + key] if cell else []) + [key]:
        if k in own: USED.add((lang, k)); return own[k]
        if k in shared: USED.add((lang, k)); return shared[k]
    return None


def in_cell(b): return any(t in ('td', 'th') for t in b['inside'])


def attr(s, pattern, kind, name, lang, reps, need=False, allow=()):
    for m in re.finditer(pattern, s):
        old = html.unescape(m[2]).strip()
        if not old: continue
        new = entry(name, lang, kind + ':' + old)
        if new is None:
            if need and len(old.split()) >= 5 and not kept(old, lang): NOTES.append('NO OWN WORDING %s [%s]: %s' % (name, kind, old[:150]))
            continue
        for p in problems(old, new, [], lang, kind): NOTES.append('WORDING %s in %s [%s]: %s' % (p, name, kind, new[:90]))
        PLAIN.setdefault(name, {})[old] = new
        if any(old.startswith(a) for a in allow): ALLOWED[lang].add(new)
        reps.append((m.start(2), m.end(2), html.escape(new, quote=True)))


def apply(name, s, lang, allow=()):
    """One page with every block that has an entry swapped for its new wording."""
    if name in keep().get('own', []): return s
    reps = []; mine = PLAIN.setdefault(name, {})
    for b in blocks(s):
        if b['chrome']: continue                                   # the menu and the footer are the same on every page
        new = entry(name, lang, b['key'], in_cell(b)); old = plain(b['key'])
        if new is None:
            if b['words'] >= 5:
                if fixed(b, lang): mine[old] = old
                else: NOTES.append('NO OWN WORDING %s: %s' % (name, b['key'][:150]))
            continue
        for p in problems(b['key'], new, b['tags'], lang): NOTES.append('WORDING %s in %s: %s' % (p, name, new[:90]))
        if new[-1:] in '.!?,;:' and s[b['end']:b['end'] + 1] in ('.', '!', '?', ',', ';', ':'): new = new[:-1]   # the page closes the sentence itself
        mine[old] = plain(new)
        if any(old.startswith(a) for a in allow): ALLOWED[lang].add(plain(new))
        seg = s[b['start']:b['end']]                               # the space next to a link or a span stays where it was
        reps.append((b['start'], b['end'], seg[:len(seg) - len(seg.lstrip())] + rebuild(new, b) + seg[len(seg.rstrip()):]))
    attr(s, r'(<meta name="description" content=")([^"]*)(")', 'desc', name, lang, reps, need=True, allow=allow)
    attr(s, r'(<meta (?:property="og:description"|name="twitter:description") content=")([^"]*)(")', 'desc', name, lang, reps, allow=allow)
    attr(s, r'(<img\b[^>]*?\balt=")([^"]*)(")', 'alt', name, lang, reps, allow=allow)
    for a, z, new in sorted(reps, reverse=True): s = s[:a] + new + s[z:]
    return more(name, s, lang)


def data(name, lang, x, allow=()):
    """A text from the structured data in this site's words: the block it repeats, or an entry of its own."""
    if name in keep().get('own', []): return x
    mine = PLAIN.get(name, {})
    if x in mine: return mine[x]
    if x[-1:] == '.' and x[:-1] in mine: return mine[x[:-1]].rstrip('.') + '.'      # the page puts the full stop after a link
    for kind in ('data', 'desc'):
        new = entry(name, lang, kind + ':' + x)
        if new is not None:
            for p in problems(x, new, [], lang): NOTES.append('WORDING %s in %s [data]: %s' % (p, name, new[:90]))
            if any(x.startswith(a) for a in allow): ALLOWED[lang].add(new)
            return new
    if len(x.split()) >= 5 and not kept(x, lang) and x not in mine.values():
        NOTES.append('NO OWN WORDING %s [data]: %s' % (name, x[:150]))
    return x


FOOT = '<a href="%s" style="color:var(--light-grey); font-size:13px; font-weight:300;">%s</a>'
ITEM = re.compile(r'<div class="faq-item">\s*<button class="faq-question"[^>]*\bid="faq-q-(\d+)"[^>]*>.*?</button>\s*<div class="faq-answer"[^>]*>'
                  r'<div class="faq-answer-inner">.*?</div></div>\s*</div>', re.S)
_more = {}


def more(name, s, lang):
    """What this site adds to a page of its own: sections, questions and footer links that detroitfight.com does not have.

    sync/words/add/<en or pt>/<page>.json: "sections" is a list of {"before": the id that labels the section it goes in
    front of, "id", "tag", "h2", "html": [paragraphs and lists as markup], "quotes": [[a Google review word for word, or
    its translation on a Portuguese page, and the line under it]]}; "faq" is a list of [question, answer], added
    to the end of the page's questions (the data for Google is written from the page afterwards, so it follows).
    sync/words/add/footer.json: the town links every page carries in its footer, per language."""
    page = name[3:] if lang == 'pt' else name
    if 'footer' not in _more:
        f = os.path.join(DIR, 'add', 'footer.json'); _more['footer'] = json.load(open(f, encoding='utf-8')) if os.path.exists(f) else {}
    foot = _more['footer'].get(lang)
    if foot:                                                    # after the last town link of the footer row
        m = re.search(r'(<a href="[^"]*jiu-jitsu-winter-park" style="color:var\(--light-grey\)[^>]*>[^<]*</a>)(\s*</p>)', s)
        if m:
            rows = ''.join(('\n<br>\n<span style="color:var(--light-grey); font-size:13px; font-weight:300;">%s</span>\n' % html.escape(r['label'], quote=False) if r.get('label') else '\n&nbsp;·&nbsp;\n')
                           + '\n&nbsp;·&nbsp;\n'.join(FOOT % (h, html.escape(t, quote=False)) for h, t in r['links']) for r in foot)
            s = s[:m.end(1)] + rows + s[m.end(1):]
        elif '<footer' in s: NOTES.append('ADDITION no place for the town links in the footer of %s' % name)
    f = os.path.join(DIR, 'add', lang, page[:-5] + '.json')
    if not os.path.exists(f): return s
    add = json.load(open(f, encoding='utf-8'))
    def check(text, where):
        bare = re.sub(r'\s+', ' ', re.sub(r'<[^>]*>', ' ', text)).strip()
        for x in problems(bare, bare, [], lang): NOTES.append('ADDITION %s in %s (%s): %s' % (x, name, where, bare[:80]))
    nw = lambda t: t.replace('Jiu-Jitsu', '<span style="white-space: nowrap;">Jiu-Jitsu</span>')
    for sec in add.get('sections', []):
        m = re.search(r'<section\b[^>]*aria-labelledby="%s"[^>]*>' % re.escape(sec['before']), s)
        if not m: NOTES.append('ADDITION without a place in %s: no section labelled %s' % (name, sec['before'])); continue
        if 'id="%s"' % sec['id'] in s: NOTES.append('ADDITION id used twice in %s: %s' % (name, sec['id'])); continue
        for t in [sec['tag'], sec['h2']] + sec.get('html', []) + [q[1] for q in sec.get('quotes', [])]: check(t, sec['id'])   # a review is quoted as written, so its own words are not checked
        stack = '.stack' in s                                  # the page has the spacing rules for a stacked section, or it spaces by hand
        body = [x if stack else x.replace('<p class="body-text">', '<p class="body-text" style="margin-bottom: 20px;">', 1) for x in sec.get('html', [])]
        if sec.get('quotes'):
            body.append('<div class="proof-reviews">\n' + ''.join('    <blockquote>\n      <p>%s</p>\n      <footer>%s</footer>\n    </blockquote>\n'
                        % (html.escape(q, quote=False), html.escape(w, quote=False)) for q, w in sec['quotes']) + '  </div>')
        block = ('<section class="section%s fade-in" aria-labelledby="%s">\n  <p class="section-tag">%s</p>\n  <h2 id="%s"%s>%s</h2>\n%s\n</section>\n\n'
                 % (' stack' if stack else '', sec['id'], html.escape(sec['tag'], quote=False), sec['id'], '' if stack else ' style="margin-bottom: 20px;"',
                    nw(html.escape(sec['h2'], quote=False)), '\n'.join('  ' + x for x in body)))
        s = s[:m.start()] + block + s[m.start():]
    if add.get('faq'):
        items = list(ITEM.finditer(s))
        if not items: NOTES.append('ADDITION without a place in %s: the page has no questions' % name)
        else:
            n = max(int(x[1]) for x in items); at = items[-1].end(); out = ''
            for q, a in add['faq']:
                n += 1; check(q, 'question'); check(a, 'answer')
                out += ('\n    <div class="faq-item">\n      <button class="faq-question" type="button" id="faq-q-%d" aria-expanded="false" aria-controls="faq-a-%d">%s</button>\n'
                        '      <div class="faq-answer" id="faq-a-%d" role="region" aria-labelledby="faq-q-%d" hidden><div class="faq-answer-inner">%s</div></div>\n    </div>'
                        % (n, n, nw(html.escape(q, quote=False)), n, n, a))
            s = s[:at] + out + s[at:]
    return s


DAY = re.compile(r'(?:Monday|Tuesday|Wednesday|Thursday|Friday|Saturday|Sunday)s?:')


def plain_file(name, text):
    """A text file (llms.txt) line by line. sync/words/<name>.json holds old line, new line, without the list or
    quote mark in front. An empty new line means the line is this site's own already and stays. Class time lines,
    which the build writes from the schedule page, and short labels in front of an address need no entry."""
    f = os.path.join(DIR, name + '.json'); table = json.load(open(f, encoding='utf-8')) if os.path.exists(f) else {}
    out = []; used = set(); lang = 'en'
    for line in text.split('\n'):
        m = re.match(r'^(\s*(?:[-*>]\s+)?)(.*)$', line); pre, body = m[1], m[2]
        if body.startswith('## Portugu'): lang = 'pt'
        if body in table:
            used.add(body); new = table[body] or body
            bare = lambda t: re.sub(r'https?://[^\s)]+[^\s).,]|\S+@\S+[a-z]', 'address', t)    # addresses are not wording
            for x in problems(bare(body), bare(new), [], lang): NOTES.append('WORDING %s in %s: %s' % (x, name, new[:90]))
            out.append(pre + new)
        else:
            if not body.startswith('#') and not DAY.match(body) and len(re.sub(r'https?://\S+', '', body).split()) >= 8:
                NOTES.append('NO OWN WORDING %s: %s' % (name, body[:150]))
            out.append(line)
    for k in table:
        if k not in used: NOTES.append('WORDING NEVER USED (%s): %s' % (name, k[:90]))
    return '\n'.join(out)


def unused():
    seasonal = tuple(keep().get('seasonal', []))      # texts that come and go upstream, such as a holiday closing line
    for lang in ('en', 'pt'):
        pages, _ = load(lang)
        for name, table in pages.items():
            for k in table:
                if (lang, k) not in USED and not k.startswith(seasonal): NOTES.append('WORDING NEVER USED (%s %s): %s' % (lang, name, k[:90]))
    return NOTES


def main():
    root = sys.argv[1]; only = sys.argv[2:]
    for d, _, files in sorted(os.walk(root)):
        for f in sorted(files):
            name = os.path.relpath(os.path.join(d, f), root).replace(os.sep, '/')
            if not f.endswith('.html') or (only and name not in only) or name in keep().get('own', []): continue
            lang = 'pt' if name.startswith('pt/') else 'en'
            for b in blocks(open(os.path.join(d, f), encoding='utf-8').read()):
                if b['chrome'] or b['words'] < 5 or fixed(b, lang) or entry(name, lang, b['key'], in_cell(b)) is not None: continue
                print('%s\t%d\t%s' % (name, b['words'], b['key']))


if __name__ == '__main__':
    main()
