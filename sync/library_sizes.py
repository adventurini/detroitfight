"""The gi size chart page (owner, January 1, 2027: "Create the same gi and rash guard size charts as a page").

/bjj-gi-size-chart: a visitor types a height and a weight and reads the size at every brand, and every chart is on the page for a search engine.
The charts are in sync/library/sizes.json, each read from the brand's own site. A chart that is only a picture there is named as missing, never guessed.
Our own words only: no hyphens, ranges are written "5'7" to 5'10"" and "170 to 190".
"""
import json, re
import library as L
import library_finder as FI
import library_weights as LW

SLUG = 'bjj-gi-size-chart'
e = L.esc
Bad = FI.Bad
CUTS = [('men', 'Men or unisex'), ('women', 'Women'), ('kids', 'Kids')]
OLD = 120     # days before the build asks for the charts to be read again


def load(): return L.load('sizes.json')


def inches(t):
    m = re.fullmatch(r"(\d)'(?:(\d{1,2})\")?", t.strip())
    if not m or int(m[2] or 0) > 11: raise Bad('sizes: a height that cannot be read: %s' % t)
    return int(m[1]) * 12 + int(m[2] or 0)


def span(t, one):
    """A printed range as (lowest, highest), None for no limit. one() reads a single value."""
    t = t.strip()
    m = re.fullmatch(r'Under (.+)', t)
    if m: return (None, one(m[1]) - 1)
    m = re.fullmatch(r'Up to (.+)', t) or re.fullmatch(r'(.+) and under', t)
    if m: return (None, one(m[1]))
    m = re.fullmatch(r'(.+?)(?: to .+)? and (?:up|over)', t)
    if m: return (one(m[1]), None)
    m = re.fullmatch(r'(.+) to (.+)', t)
    if m: a, b = one(m[1]), one(m[2])
    else: a = b = one(t)
    if a > b: raise Bad('sizes: a range that runs backwards: %s' % t)
    return (a, b)


def pounds(t):
    if not re.fullmatch(r'\d+(\.\d)?', t.strip()): raise Bad('sizes: a weight that cannot be read: %s' % t)
    return float(t)


def data(d=None):
    """What the size finder looks up: per brand and cut, [size, lowest height, highest height, lowest weight, highest weight, height as printed, weight as printed, age as printed]. Heights in inches, weights in pounds."""
    d = d or load(); out = []
    for b in d['brands']:
        cuts = {}
        for c in b['charts']:
            if c['cut'] not in dict(CUTS): raise Bad('sizes: %s: no such cut: %s' % (b['id'], c['cut']))
            if c['cut'] in cuts: raise Bad('sizes: %s: two charts for %s' % (b['id'], c['cut']))
            if c['cols'][0] != 'Size' or 'Height' not in c['cols']: raise Bad('sizes: %s: a gi chart needs a Size and a Height column' % b['id'])
            h = c['cols'].index('Height'); w = c['cols'].index('Weight in lb') if 'Weight in lb' in c['cols'] else None; a = c['cols'].index('Age') if 'Age' in c['cols'] else None; rows = []
            for r in c['rows']:
                if len(r) != len(c['cols']): raise Bad('sizes: %s: the row of %s does not fit its columns' % (b['id'], r[0]))
                lo, hi = span(r[h], inches); wl, wh = span(r[w], pounds) if w is not None else (None, None)
                rows.append([r[0], lo, hi, wl, wh, r[h], r[w] if w is not None else '', r[a] if a is not None else ''])
            if len({r[0] for r in rows}) != len(rows): raise Bad('sizes: %s: a size is listed twice' % b['id'])
            cuts[c['cut']] = dict(t=c['title'], nw=int(w is None), r=rows)
        out.append(dict(i=b['id'], n=b['name'], u=b.get('rule', ''), c=cuts))
    return out


def dashes(d):
    """Our own rule: no hyphen in a text we write. Addresses are not text."""
    def walk(x, at):
        if isinstance(x, dict):
            for k, v in x.items():
                if k not in ('id', 'site', 'source', 'checked'): yield from walk(v, at + '.' + k)
        elif isinstance(x, list):
            for i, v in enumerate(x): yield from walk(v, at)
        elif isinstance(x, str) and not x.startswith('http') and re.search(r'[-\u2013\u2014]', x): yield '%s: %s' % (at, x)
    return list(walk(d, 'sizes'))


def problems():
    try:
        d = load(); data(d); bad = ['sizes: a hyphen or dash in ' + x for x in dashes(d)]
        for c in d['rash'] + d['belts']:
            bad += ['sizes: %s: the row of %s does not fit its columns' % (c['brand'], r[0]) for r in c['rows'] if len(r) != len(c['cols'])]
        return bad
    except Bad as x: return [str(x)]
    except (KeyError, IndexError, ValueError, TypeError) as x: return ['sizes: %s: %s' % (type(x).__name__, x)]


CSS = '''<style>
.ls-h{display:flex;gap:8px;max-width:420px}.ls-h label{position:relative;flex:1;display:block}
.ls-h select{width:100%;min-height:56px;padding:0 34px 0 14px;border:2px solid black;border-radius:0;background:white;color:black;font:600 22px/1 var(--font-body);-webkit-appearance:none;appearance:none}
.ls-h label::after{content:"";position:absolute;right:14px;top:24px;border:7px solid transparent;border-top-color:black;pointer-events:none}
.ls-h select:focus-visible,.lw-w input:focus-visible{outline:4px solid var(--tatami);outline-offset:2px}
.ls-t td b{font-size:26px}.ls-t td b+b{margin-top:10px}.ls-t td span+b{margin-top:14px}.ls-t td em{display:block;margin-top:8px;font-style:normal;font-size:15px;line-height:1.35}
.ls-n{margin:10px 0 18px;font-size:15px;color:var(--grey)}.ls-n a{text-decoration:underline;text-underline-offset:3px}
.ls-g{display:grid;gap:0 40px}@media(min-width:860px){.ls-g{grid-template-columns:1fr 1fr}}
</style>'''

JS = r'''(function(){
var D=JSON.parse(document.getElementById('ls-d').textContent),f=document.getElementById('ls-f'),R=document.getElementById('ls-r'),seen=false;
var CUT={men:'Men or unisex',women:'Women',kids:'Kids'};
function h(s){return String(s).replace(/[&<>"]/g,function(c){return {'&':'&amp;','<':'&lt;','>':'&gt;','"':'&quot;'}[c];});}
function val(n){var x=f.querySelector('input[name='+n+']:checked');return x?x.value:'';}
function n1(v){return String(Math.round(v*10)/10);}
function inR(v,lo,hi){return (lo===null||v>=lo-1e-9)&&(hi===null||v<=hi+1e-9);}
function ft(i){return Math.floor(i/12)+"'"+(i%12)+'"';}
function lb1(t,low){t=String(t).replace(/^(.*\d)( and (?:under|up|over))?$/,'$1 lb$2');return low?t.charAt(0).toLowerCase()+t.slice(1):t;}
function line(r,nw){return h(r[5])+(nw?'':', '+h(lb1(r[6],1)))+(r[7]?', age '+h(r[7]):'');}
function draw(jump){
  var c=val('cut'),u=val('unit')||'lb',a=f.elements.ft.value,b=f.elements.inch.value,w=parseFloat(String(f.elements.w.value).replace(',','.'));
  if(!c||a===''||b===''||!(w>0)){R.innerHTML='';seen=false;return;}
  var H=+a*12+ +b,lb=u==='kg'?w*2.2046226:w;
  if(lb<20||lb>700){R.innerHTML='<p class="lf-h">Enter a weight between 20 and 700 pounds.</p>';return;}
  var rows='',none=[];
  D.b.forEach(function(B){
    var k=B.c[c];if(!k){none.push(B.n);return;}
    var hs=k.r.filter(function(r){return inR(H,r[1],r[2]);}),ws=k.nw?[]:k.r.filter(function(r){return inR(lb,r[3],r[4]);}),both=k.nw?hs:hs.filter(function(r){return ws.indexOf(r)>-1;}),out;
    if(both.length)out=both.map(function(r){return '<b>'+h(r[0])+'</b><span>'+line(r,k.nw)+'</span>';}).join('')+(k.nw?'<em>'+h(B.n)+' sizes kids by age and height.</em>':'');
    else{
      out='<span>No size lists both your height and your weight.</span>';
      out+=ws.length?'<b>'+ws.map(function(r){return h(r[0]);}).join(', ')+'</b><span>by weight. '+ws.map(function(r){return h(r[0])+' is for '+h(r[5].charAt(0).toLowerCase()+r[5].slice(1));}).join('. ')+'.</span>':'<em>No size lists '+n1(lb)+' lb.</em>';
      out+=hs.length?'<b>'+hs.map(function(r){return h(r[0]);}).join(', ')+'</b><span>by height. '+hs.map(function(r){return h(r[0])+' is for '+h(lb1(r[6],1));}).join('. ')+'.</span>':'<em>No size lists '+ft(H)+'.</em>';
      if(B.u&&ws.length&&hs.length)out+='<em>'+h(B.u)+'</em>';
    }
    rows+='<tr><th scope="row"><b><a href="#'+B.i+'">'+h(B.n)+'</a></b><span>'+h(k.t)+'</span></th><td>'+out+'</td></tr>';
  });
  var who=ft(H)+', '+n1(lb)+' lb, '+CUT[c],key=[c,H,n1(lb)].join('.');
  R.innerHTML='<h3 tabindex="-1" id="ls-t">'+h(who)+'</h3>'+(u==='kg'?'<p class="lf-h" style="margin-bottom:14px">'+h(n1(w))+' kg is '+n1(lb)+' lb.</p>':'')+
    '<div class="lf-a"><button type="button" id="ls-sh">Share this result</button><a href="#charts">See every chart</a></div>'+
    '<table class="lf-m lw-t ls-t"><caption class="sr-only">Gi size for '+h(who)+' at each brand</caption><tbody>'+rows+'</tbody></table>'+
    (none.length?'<p class="lf-h" style="margin-top:18px">No chart for this cut on this page: '+h(none.join(', '))+'.</p>':'')+
    '<p class="lf-h" style="margin-top:18px">This reads each brand\'s chart as printed, last read on '+h(D.t)+'. It is not a fitting. Check the chart on the brand\'s own page before you order.</p>';
  try{history.replaceState(null,'','#size='+key);}catch(q){}
  document.getElementById('ls-sh').onclick=function(){
    var me=this,url=location.origin+location.pathname+'#size='+key,done=function(){me.textContent='Link copied';setTimeout(function(){me.textContent='Share this result';},2500);};
    if(navigator.share&&matchMedia('(pointer:coarse)').matches)navigator.share({title:'Gi size: '+who,url:url}).catch(function(){});
    else if(navigator.clipboard)navigator.clipboard.writeText(url).then(done,function(){prompt('Copy this link',url);});
    else prompt('Copy this link',url);
  };
  if(!seen&&jump==='pick'){R.scrollIntoView({behavior:matchMedia('(prefers-reduced-motion: reduce)').matches?'auto':'smooth',block:'nearest'});if(typeof gtag==='function')gtag('event','gi_size',{cut:c});}
  seen=true;
}
function read(){
  var m=/^#size=(men|women|kids)\.(\d{2})\.(\d+(?:\.\d)?)$/.exec(location.hash);if(!m)return false;
  var x=f.querySelector('input[name=cut][value="'+m[1]+'"]'),i=+m[2];if(!x||i<36||i>95)return false;
  x.checked=true;f.querySelector('input[name=unit][value=lb]').checked=true;f.elements.ft.value=String(Math.floor(i/12));f.elements.inch.value=String(i%12);f.elements.w.value=m[3];return true;
}
f.addEventListener('change',function(q){draw(q.target.name==='w'||q.target.name==='inch'?'pick':'');});f.addEventListener('input',function(q){if(q.target.name==='w')draw('');});f.addEventListener('submit',function(q){q.preventDefault();draw('pick');f.elements.w.blur();});
addEventListener('hashchange',function(){if(read())draw('');});
if(read())draw('');
})();'''


def table(c, cap, cls=' f'):
    return '<div class="results-table-wrap" tabindex="0" role="region" aria-label="%s"><table class="rl-k%s"><caption class="sr-only">%s</caption><thead><tr>%s</tr></thead><tbody>%s</tbody></table></div>' % (
        e(cap), cls, e(cap), ''.join('<th scope="col">%s</th>' % e(x) for x in c['cols']), ''.join('<tr><th scope="row">%s</th>%s</tr>' % (e(r[0]), ''.join('<td>%s</td>' % e(x) for x in r[1:])) for r in c['rows']))


def own(url, text): return '<a href="%s" target="_blank" rel="noopener">%s</a>' % (e(url), e(text))


def words(xs):
    xs = list(xs); return xs[0] if len(xs) == 1 else ', '.join(xs[:-1]) + ' and ' + xs[-1]


def page():
    import library_rules as R
    d = load(); F = data(d); day = L.day(d['checked'], 'en'); n = len(d['brands']); c = FI.choice
    blob = json.dumps(dict(t=day, b=F), ensure_ascii=False, separators=(',', ':')).replace('</', '<\\/')
    names = words(b['name'] for b in d['brands'])
    adult = [b for b in F if 'men' in b['c']]
    a2 = [(b['n'], next((r for r in b['c']['men']['r'] if r[0] == 'A2'), None)) for b in adult]
    belt = [(x['brand'], next((r[1] for r in x['rows'] if r[0] == 'A2'), None)) for x in d['belts']]
    qa = [('What size gi do I need?', 'Find your height and your weight on the chart of the brand you are buying. Gi sizes are not the same from brand to brand, so your size at one brand tells you little about the next. The size finder at the top of this page reads the charts of %d brands at once.' % n),
          ('Is an A2 the same size at every brand?', 'No. On the charts we read, an A2 is for ' + words('%s lb at %s' % (r[6], b) for b, r in a2 if r) + '.'),
          ('What do the letters L and H mean in a gi size?', 'An L is a long size: more length in the sleeves and pants at the same width. An H is a husky or heavy size: more width at the same length. Kingz, Gameness and 93 Brand describe them this way. At Gameness and 93 Brand an F after the size, as in A1F, is a fitted cut. An F or W before the number, as in F2 or W2, is a women\'s size.'),
          ('My height and my weight point to different sizes. Which one do I pick?', 'The brands do not agree. Fuji says to pick the larger of the two sizes. Kingz says weight comes first and height then decides the sleeve and pant length. Gold BJJ and Elite Sports say to go smaller for a closer fit and larger for more room.'),
          ('Should I buy a size up because a gi shrinks?', 'It depends on the brand. Fuji says its gis are preshrunk and shrink up to about one inch with a cold wash and a hang dry. Kingz says about 3 to 5 percent with heat for most of its gis and about 1 to 2 percent for its Ultralight and Balistico. Gold BJJ says its fabric is preshrunk but still shrinks some. Sanabul says its gis run larger than most brands.'),
          ('What size belt do I need?', 'Belts use the same size names as gis, so most people buy the belt in their gi size. An A2 belt is ' + words('%s inches at %s' % (v.lower() if v.startswith('About') else v, b) for b, v in belt if v) + '.'),
          ('How do I pick a rash guard size?', 'Most brands size a rash guard by chest or by weight, not by height. Fuji and Gameness print chest measurements. Gold BJJ and Kingz print weight ranges. Gold BJJ says its rash guards are made to fit tight and to go a size up if you are not sure.')]
    jump = [('find', 'Find my size')] + [(b['id'], b['name']) for b in d['brands']] + [('rash', 'Rash guards'), ('belts', 'Belts'), ('letters', 'The letters')]
    out = L.LIBCSS + R.CSS + FI.CSS + LW.CSS + CSS + '''<section class="sub-hero">
  <p class="hero-eyebrow">Checked %s</p>
  <h1>BJJ Gi Size Chart</h1>
  <p class="body-text">Type your height and weight once and see your gi size at %s. Every chart is below, with rash guard and belt size charts.</p>
  <p class="body-text" style="font-size:17px;margin-bottom:0;">We read each chart on the brand's own site and link to it. A brand can change its chart at any time, so check its page before you order.</p>
  <nav class="rl-j" aria-label="On this page">%s</nav>
</section>
<section class="section lib rl-w lf" id="find" aria-labelledby="ls-hd">
  <h2 id="ls-hd">What Is Your Gi Size?</h2>
  <p class="body-text">Pick a cut, then enter your height and weight. You get your size on the chart of every brand that prints one.</p>
  <form id="ls-f" autocomplete="off"><div class="lf-f">
    <fieldset class="w"><legend>Cut</legend><div class="lf-c">%s</div></fieldset>
    <fieldset><legend>Your height</legend><div class="ls-h"><label><span class="sr-only">Feet</span><select name="ft"><option value="">ft</option>%s</select></label><label><span class="sr-only">Inches</span><select name="inch"><option value="">in</option>%s</select></label></div></fieldset>
    <fieldset><legend><label for="ls-w">Your weight</label></legend><div class="lw-w"><input id="ls-w" name="w" type="text" inputmode="decimal" enterkeyhint="done" maxlength="6" placeholder="175"><div class="lf-c">%s</div></div></fieldset>
  </div></form>
  <noscript><p class="body-text">The size finder needs JavaScript. Every chart is on this page below.</p></noscript>
  <div class="lf-r" id="ls-r"></div>
</section>
<div class="page-divider"></div>
<script type="application/json" id="ls-d">%s</script>
<script>%s</script>
''' % (e(day), e(names), ''.join('<a href="#%s">%s</a>' % (a, e(t)) for a, t in jump), ''.join(c('cut', k, t) for k, t in CUTS),
       ''.join('<option value="%d">%d ft</option>' % (i, i) for i in range(3, 8)), ''.join('<option value="%d">%d in</option>' % (i, i) for i in range(12)),
       c('unit', 'lb', 'lb').replace('<input', '<input checked') + c('unit', 'kg', 'kg'), blob, JS)
    out += '<div id="charts"></div>\n'
    for b in d['brands']:
        inner = ''
        for x in b['charts']:
            inner += '<h3>%s</h3>%s%s<p class="ls-n">Read on %s.</p>' % (e(x['title']), R.para(e(x['note'])) if x.get('note') else '', table(x, '%s gi size chart, %s' % (b['name'], x['title'])), own(x['source'], x['source'].split('/')[2].removeprefix('www.')))
        inner += R.ul(e(t) for t in b['notes'])
        out += R.sec(b['id'], b['name'] + ' Gi Size Chart', inner)
    rash = ''.join('<div><h3>%s, %s</h3>%s%s<p class="ls-n">Read on %s.</p></div>' % (e(x['brand']), e(x['title']), R.para(e(x['note'])) if x.get('note') else '', table(x, '%s rash guard size chart, %s' % (x['brand'], x['title'])), own(x['source'], x['source'].split('/')[2].removeprefix('www.'))) for x in d['rash'])
    out += R.sec('rash', 'Rash Guard Size Charts', R.para('A rash guard is sized by chest or by weight. Chest, waist and hip are in inches.') + '<div class="ls-g">%s</div>' % rash)
    belts = ''.join('<div><h3>%s</h3>%s%s<p class="ls-n">Read on %s.</p></div>' % (e(x['brand']), R.para(e(x['note'])) if x.get('note') else '', table(x, '%s belt size chart' % x['brand']), own(x['source'], x['source'].split('/')[2].removeprefix('www.'))) for x in d['belts'])
    out += R.sec('belts', 'BJJ Belt Size Chart', R.para('Belts carry the same size names as gis. These brands print how long each size is.') + '<div class="ls-g">%s</div>' % belts)
    out += R.sec('letters', 'What the Letters in a Gi Size Mean', R.ul([
        '<strong>A</strong> is an adult size. Most brands run from A0 to A5 or A6, and the number goes up with your height and weight.',
        '<strong>F or W</strong> before the number is a women\'s size, as in F2 at Gold BJJ or W2 at Fuji.',
        '<strong>C, K, M or Y</strong> is a kids size. Some brands use only numbers for kids, such as 000 or 0.',
        '<strong>L</strong> after the size is long: longer sleeves and pants at the same width.',
        '<strong>H</strong> after the size is husky or heavy: more width at the same length.',
        '<strong>F</strong> after the size is a fitted cut at Gameness and 93 Brand, as in A1F.',
        '<strong>Half sizes</strong> such as A1.5 and A2.5 are Venum\'s steps between two sizes.']))
    out += R.sec('missing', 'Brands Not on This Page Yet', R.para('We only print a chart we could read as text on the brand\'s own site. These brands are missing for now. Each link opens the brand\'s own size page.') + R.ul('<strong>%s.</strong> %s %s' % (e(a), e(t), own(u, 'Open its size page')) for a, u, t in d['missing']))
    out += R.sec('faq', 'Questions About Gi Sizes', L.faq(qa))
    out += R.sec('next', 'Getting Ready to Compete or to Start', R.para('The IBJJF and JJWL weigh you in your gi for a Gi division, so the gi counts on the scale. See your class on the <a href="/%s">weight classes page</a> and what is legal for your belt in the <a href="/%s#finder">rules of every organizer</a>.' % (LW.SLUG, L.HUB)) +
                 R.para('New to Jiu-Jitsu near Winter Springs? You do not need a gi to start with us. No gear is required for a first class. Look at the <a href="/schedule">class schedule</a> or <a href="/free-trial">book a free trial class</a>.'))
    src = []
    for b in d['brands']:
        for x in b['charts']:
            if x['source'] not in [s[0] for s in src]: src.append((x['source'], '%s: %s' % (b['name'], words(y['title'].lower() for y in b['charts'] if y['source'] == x['source']))))
    for x in d['rash'] + d['belts']:
        if x['source'] not in [s[0] for s in src]: src.append((x['source'], '%s: %s' % (x['brand'], 'belts' if x in d['belts'] else 'rash guards')))
    out += '<section class="section lib rl-w" aria-labelledby="src">\n  <h2 id="src">Where This Comes From</h2>\n  <p class="body-text">We read the brands themselves, not other blogs. Last read on %s. We are not paid by any brand and no link here earns us money.</p>%s<p class="body-text">Found a mistake or a newer chart? Text us at <a href="sms:+14077804136">407-780-4136</a>.</p>\n</section>' % (e(day), R.ul(own(u, t) for u, t in src))
    t = 'BJJ Gi Size Chart and Size Finder: %d Brands' % n
    desc = 'Type your height and weight and see your gi size at %s and more. Plus rash guard and belt size charts.' % ', '.join(b['name'] for b in d['brands'][:7])
    url = L.SITE + '/' + SLUG
    ld = [{'@context': 'https://schema.org', '@type': 'WebPage', 'url': url, 'name': t, 'description': desc, 'inLanguage': 'en', 'dateModified': d['checked'], 'isPartOf': {'@id': L.SITE + '/#website'}, 'publisher': {'@id': L.SITE + '/#business'}}, L.faq_data(qa, 'en')]
    return dict(title=t, desc=desc, crumb='Gi Size Chart', ld=ld, llms='BJJ gi size charts of %d brands read on the brands\' own sites, with a size finder by height and weight, rash guard size charts and belt lengths. Checked %s' % (n, d['checked'])), out


def pages():
    bad = problems()
    for b in bad: print('CHECK: SIZES ' + b)
    if bad: return [(SLUG, dict(), None)]
    if (L.NOW.date() - L.iso(load()['checked'])).days > OLD: print('CHECK: SIZES last read on %s, read the brand charts again' % load()['checked'])
    return [(SLUG,) + page()]
