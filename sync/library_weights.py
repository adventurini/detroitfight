"""The weight class page (owner, January 1, 2027: "We already have the weight classes, can we just make sure it's searchable? Add the search tool").

/jiu-jitsu-weight-classes: a visitor types a weight and gets the class at every organizer, and every chart is on the page for a search engine.
The charts stay in sync/library/rules/<address>.json. rules/finder.json says which table, row and column a person belongs to ("weight").
Nothing here says how to make a lighter class: the owner's rule is no advice on cutting weight.
"""
import json, re
import library as L
import library_finder as FI

SLUG = 'jiu-jitsu-weight-classes'
e = L.esc
Bad = FI.Bad


def cell(v):
    """One cell of a weight table: (highest weight in pounds or None for no limit, the name the cell gives the class, then the lowest weight when the organizer prints a range), or None when the class is not offered."""
    v = v.strip()
    if v == 'Not offered': return None
    m = re.match(r'[\d.]+ and up, called (.+)$', v)
    if m: return (None, m[1])
    if re.match(r'(?i)(no limit|over [\d.]+|[\d.]+ and (over|up))$', v): return (None, '')
    m = re.match(r'(?:([\d.]+) to )?([\d.]+)(?: and under)?$', v)
    if m: return (float(m[2]), '', float(m[1]) if m[1] else None)
    raise Bad('weights: a weight that cannot be read: %s' % v)


def classes(r, w, a, g, s):
    """The classes of one person at one organizer, lightest first: [[name or '', highest weight or None]], or a sentence when the organizer prints no chart."""
    x = [x for x in w['weight'] if a in FI.ages(x[0]) and x[1] in (g, 'both') and x[2] in (s, '*')]
    if len(x) != 1: raise Bad('weights: %s: %d weight lists for %s, %s, %s' % (r['slug'], len(x), a, g, s))
    title, row, col = x[0][3:6]; top = x[0][6] if len(x[0]) > 6 else ''
    if title == 'text': return row
    row, col = row.replace('{age}', a), col.replace('{age}', a); t = [t for t in r['weights'] if t['title'].startswith(title)]
    if len(t) != 1: raise Bad('weights: %s: %d weight tables start with "%s"' % (r['slug'], len(t), title))
    t = t[0]; out = []
    if row:
        rows = [y for y in t['rows'] if y[0].startswith(row)]
        if len(rows) != 1: raise Bad('weights: %s: no single row "%s"' % (r['slug'], row))
        if t.get('text'): out = [[c[1], c[0]] + ([c[2]] if len(c) > 2 and c[2] is not None else []) for c in (cell(p) for p in rows[0][t['cols'].index(col) + 1 if col else 1].split(','))]
        else: out = [[n, float(v)] for n, v in zip(t['cols'], rows[0][1:])] + ([[top, None]] if top else [])
    else:
        i = t['cols'].index(col) + 1
        for y in t['rows']:
            c = None if y[0].startswith('Challenger') else cell(y[i])
            if c: out.append([c[1] or y[0], c[0]] + ([c[2]] if len(c) > 2 and c[2] is not None else []))
    lim = [x[1] for x in out]
    if len(out) < 2 or None in lim[:-1] or [m for m in lim if m is not None] != sorted(set(m for m in lim if m is not None)): raise Bad('weights: %s: the classes of %s, %s, %s do not go up: %s' % (r['slug'], a, g, s, lim))
    return out


def data(every, F=None):
    """Everything the page looks up. w[organizer][style][sex][age] points into c (a list of classes or a sentence), or is -1 minus a place in s when there is no such division."""
    F = F or FI.load(); C, S = [], []; W, V = [], []
    def at(box, x):
        if x not in box: box.append(x)
        return box.index(x)
    for r in every:
        w = F['who'][r['slug']]; W.append([]); V.append([])
        for a in FI.AGES:
            d = [x[1] for x in w['division'] if a in FI.ages(x[0])]; V[-1].append(at(S, d[0]) if len(d) == 1 else -1)
        for g in FI.STYLES:
            W[-1].append([])
            for s in FI.SEX:
                line = []
                for a in FI.AGES:
                    none = FI.match(w.get('none', []), a, g)
                    line.append(-1 - at(S, none[0][2]) if none else at(C, classes(r, w, a, g, s)))
                W[-1][-1].append(line)
    return dict(o=[[r['slug'], r['name'], r['facts'][1], r['facts'][2]] for r in every], c=C, s=S, w=W, v=V)


def problems(every):
    try: data(every); return []
    except Bad as x: return [str(x)]
    except (KeyError, IndexError, ValueError, TypeError) as x: return ['weights: %s: %s' % (type(x).__name__, x)]


CSS = '''<style>
.lw-w{display:flex;gap:8px;align-items:stretch;max-width:420px}.lw-w input{flex:1;min-width:0;min-height:56px;padding:0 14px;font:600 26px/1 var(--font-body)}
.lw-w .lf-c{flex:none;flex-wrap:nowrap}.lw-w .lf-c label{min-height:56px;padding:0 14px}
.lw-t th b,.lw-t td b{display:block;font-size:20px;line-height:1.2}.lw-t td b{font-family:var(--font-heading);font-weight:800;font-size:28px;letter-spacing:-.03em;line-height:1}
.lw-t td span{display:block;margin-top:6px;font-size:15px;line-height:1.35}.lw-t td i{display:inline-block;margin-top:6px;padding:2px 8px;background:var(--tatami);font-style:normal;font-weight:600;font-size:15px}
.lw-j{display:flex;flex-wrap:wrap;gap:8px;margin:18px 0 0}.lw-j a{display:inline-flex;align-items:center;min-height:44px;padding:0 14px;border:2px solid black;background:white;color:black;font-weight:600;font-size:16px;text-decoration:none!important}.lw-j a:hover{background:var(--tatami)}
</style>'''

JS = r'''(function(){
var D=JSON.parse(document.getElementById('lw-d').textContent),f=document.getElementById('lw-f'),R=document.getElementById('lw-r'),seen=false;
var A=['4','5','6','7','8','9','10','11','12','13','14','15','16','17','A','M'];
function h(s){return String(s).replace(/[&<>"]/g,function(c){return {'&':'&amp;','<':'&lt;','>':'&gt;','"':'&quot;'}[c];});}
function val(n){var x=f.querySelector('input[name='+n+']:checked');return x?x.value:'';}
function n1(v){return String(Math.round(v*10)/10);}
function low(s){return /^No Gi/.test(s)?s:s.charAt(0).toLowerCase()+s.slice(1);}
function draw(jump){
  var x=val('sex'),g=val('style'),a=val('age'),u=val('unit')||'lb',w=parseFloat(String(f.elements.w.value).replace(',','.'));
  if(!x||!g||!a||!(w>0)){R.innerHTML='';seen=false;return;}
  var lb=u==='kg'?w*2.2046226:w;
  if(lb<20||lb>700){R.innerHTML='<p class="lf-h">Enter a weight between 20 and 700 pounds.</p>';return;}
  var gi=g==='gi'?0:1,si=x==='m'?0:1,ai=A.indexOf(a),kid=+a<18,rows='';
  D.o.forEach(function(o,i){
    var k=D.w[i][gi][si][ai],c=k<0?null:D.c[k],out,j,lo,extra='';
    if(k<0)out='<span>'+h(D.s[-1-k])+'</span>';
    else if(typeof c==='string')out='<span>'+h(c)+'</span>';
    else{
      for(j=0;j<c.length;j++)if(c[j][1]===null||lb<=c[j][1]+1e-9)break;
      if(j===c.length)out='<b>Over the heaviest class</b><span>The heaviest class here ends at '+c[j-1][1]+' lb.</span>';
      else{
        lo=j?c[j-1][1]:null;
        out='<b>'+h(c[j][0]||(c[j][1]===null?'Over '+lo+' lb':c[j][1]+' lb class'))+'</b><span>'+(c[j][1]===null?'Over '+lo+' lb, no upper limit':(c[j].length>2&&j?c[j][2]+' to ':lo===null?'Up to ':'Over '+lo+' and up to ')+c[j][1]+' lb')+'</span>'+(c[j][1]===null?'':'<i>'+(c[j][1]-lb<0.05?'Right at the limit':n1(c[j][1]-lb)+' lb under the limit')+'</i>');
      }
      extra='<span>On the scale: '+h(low(o[2]))+'. Allowance: '+h(low(o[3]))+'.</span>';
    }
    rows+='<tr><th scope="row"><b><a href="/'+o[0]+'#weights">'+h(o[1])+'</a></b>'+(D.v[i][ai]>-1&&k>=0?'<span>'+h(D.s[D.v[i][ai]])+'</span>':'')+'</th><td>'+out+extra+'</td></tr>';
  });
  var who=n1(lb)+' lb, '+(a==='A'?'Adult':a==='M'?'Masters':'Age '+a)+', '+(kid?(x==='m'?'Boys':'Girls'):(x==='m'?'Men':'Women'))+', '+(gi?'No Gi':'Gi');
  var key=[x,g,a.toLowerCase(),n1(lb)].join('.');
  R.innerHTML='<h3 tabindex="-1" id="lw-t">'+h(who)+'</h3>'+(u==='kg'?'<p class="lf-h" style="margin-bottom:14px">'+h(n1(w))+' kg is '+n1(lb)+' lb. These are the pound charts the organizers use in the United States.</p>':'')+
    '<div class="lf-a"><button type="button" id="lw-sh">Share this result</button><a href="/jiu-jitsu-tournament-rules#finder">See your legal moves</a></div>'+
    '<table class="lf-m lw-t"><caption class="sr-only">Weight class for '+h(who)+' at '+D.o.length+' organizers</caption><tbody>'+rows+'</tbody></table>'+
    '<p class="lf-h" style="margin-top:18px">Read on '+h(D.t)+' from each organizer. Check the event page before you register: an event can offer fewer classes.</p>';
  try{history.replaceState(null,'','#w='+key);}catch(q){}
  document.getElementById('lw-sh').onclick=function(){
    var me=this,url=location.origin+location.pathname+'#w='+key,done=function(){me.textContent='Link copied';setTimeout(function(){me.textContent='Share this result';},2500);};
    if(navigator.share&&matchMedia('(pointer:coarse)').matches)navigator.share({title:'Weight class: '+who,url:url}).catch(function(){});
    else if(navigator.clipboard)navigator.clipboard.writeText(url).then(done,function(){prompt('Copy this link',url);});
    else prompt('Copy this link',url);
  };
  if(!seen&&jump==='pick'){R.scrollIntoView({behavior:matchMedia('(prefers-reduced-motion: reduce)').matches?'auto':'smooth',block:'nearest'});if(typeof gtag==='function')gtag('event','weight_class',{style:g,group:a==='A'?'adult':a==='M'?'masters':'kids'});}
  seen=true;
}
function read(){
  var m=/^#w=([mf])\.(gi|nogi)\.(\d+|a|m)\.(\d+(?:\.\d)?)$/.exec(location.hash);if(!m)return false;
  var v={sex:m[1],style:m[2],age:m[3].toUpperCase(),unit:'lb'},k,x;
  for(k in v){x=f.querySelector('input[name='+k+'][value="'+v[k]+'"]');if(!x)return false;x.checked=true;}
  f.elements.w.value=m[4]==='0'?'':m[4];if(m[4]==='0')setTimeout(function(){f.elements.w.focus();},60);return true;
}
f.addEventListener('change',function(q){draw(q.target.name==='w'?'pick':'');ME.set({sex:val('sex'),style:val('style'),age:val('age'),unit:val('unit'),w:f.elements.w.value});});f.addEventListener('input',function(q){if(q.target.name==='w')draw('');});f.addEventListener('submit',function(q){q.preventDefault();draw('pick');f.elements.w.blur();});
addEventListener('hashchange',function(){if(read())draw('');});
if(read())draw('');else{var me=ME.pick(f,['sex','style','age','unit']);if(/^\d{1,3}([.,]\d{1,2})?$/.test(me.w||''))f.elements.w.value=me.w;draw('');}
})();'''.replace('(function(){\n', '(function(){\n' + L.ME, 1)


def tables(r):
    """The weight tables of one organizer, as on its rules page."""
    w = ''
    for x in r['weights']:
        cap = e(r['name'] + ' weight classes, ' + x['title'])
        w += '<h3>%s</h3>%s%s<div class="results-table-wrap" tabindex="0" role="region" aria-label="%s"><table class="rl-k%s"><caption class="sr-only">%s</caption><thead><tr><th scope="col">%s</th>%s</tr></thead><tbody>%s</tbody></table></div>' % (
            e(x['title']), '<p class="body-text">%s</p>' % e(x['note']), '<p class="rl-hint">Swipe the table sideways to see every class.</p>' if x.get('wide') or len(x['cols']) > 4 else '', cap, ' t' if x.get('text') else ' f' if len(x['cols']) < 5 else '', cap,
            'Age' if x.get('wide') else 'Group' if x.get('text') else 'Class', ''.join('<th scope="col">%s</th>' % e(c) for c in x['cols']), ''.join('<tr><th scope="row">%s</th>%s</tr>' % (e(row[0]), ''.join('<td>%s</td>' % e(c) for c in row[1:])) for row in x['rows']))
    return w


def page(every, css, sec, sources):
    d = data(every); day = L.day(min(r['checked'] for r in every), 'en'); d['t'] = day; n = FI.number(every)
    blob = json.dumps(d, ensure_ascii=False, separators=(',', ':')).replace('</', '<\\/')
    old = [(a, a) for a in FI.AGES[:-2]] + [('A', 'Adult, 18 to 29'), ('M', 'Masters, 30 and up')]
    c = FI.choice
    names = ', '.join(r['name'] for r in every[:-1]) + ' and ' + every[-1]['name']
    low = lambda s: s if s.startswith('No Gi') else s[0].lower() + s[1:]
    qa = [('Do I weigh in with my gi on?', 'It depends on the organizer. ' + ' '.join('%s: %s.' % (r['name'], low(r['facts'][1])) for r in every)),
          ('Is there a weight allowance?', ' '.join('%s: %s.' % (r['name'], low(r['facts'][2])) for r in every)),
          ('Which age counts for my division?', 'The IBJJF counts the age you turn in the year of the event, so your birthday does not matter. AGF and Grappling Industries count your age on the day of the event. For every other organizer, check the event page.'),
          ('Are the weight classes the same at every tournament?', 'No. Each of the %s organizers on this page prints its own chart, and the numbers differ for Gi and No Gi, for men and women, and for every age group of kids. The search at the top of this page reads all of them for you.' % n)]
    out = L.LIBCSS + css + FI.CSS + CSS + '''<section class="sub-hero">
  <p class="hero-eyebrow">Checked %s</p>
  <h1>Jiu-Jitsu Weight Classes</h1>
  <p class="body-text">Type your weight once and see your class at %s. Every chart is below: men, women, juveniles and kids, in the Gi and No Gi.</p>
  <p class="body-text" style="font-size:17px;margin-bottom:0;">This is our summary of the organizers' charts, in pounds. Each one links to the organizer's own page.</p>
  <nav class="rl-j" aria-label="On this page"><a href="#find">Find my class</a>%s</nav>
</section>
<section class="section lib rl-w lf" id="find" aria-labelledby="lw-h">
  <h2 id="lw-h">What Is Your Weight Class?</h2>
  <p class="body-text">Four picks and your weight. You get your class at all %s organizers.</p>
  <form id="lw-f" autocomplete="off"><div class="lf-f">
    <fieldset><legend>Sex</legend><div class="lf-c">%s</div></fieldset>
    <fieldset><legend>Gi or No Gi</legend><div class="lf-c">%s</div></fieldset>
    <fieldset class="w"><legend>Competition age</legend><div class="lf-c a">%s</div><p class="lf-h">The IBJJF counts the age you turn in the year of the event. AGF and Grappling Industries count your age on the day.</p></fieldset>
    <fieldset class="w"><legend><label for="lw-w">Your weight</label></legend><div class="lw-w"><input id="lw-w" name="w" type="text" inputmode="decimal" enterkeyhint="done" maxlength="6" aria-describedby="lw-n" placeholder="165"><div class="lf-c">%s</div></div><p class="lf-h" id="lw-n">For a Gi division of the IBJJF or JJWL, weigh yourself with your gi on.</p></fieldset>
  </div></form>
  <noscript><p class="body-text">The search needs JavaScript. Every chart is on this page below.</p></noscript>
  <div class="lf-r" id="lw-r"></div>
</section>
<div class="page-divider"></div>
<script type="application/json" id="lw-d">%s</script>
<script>%s</script>
''' % (e(day), e(names), ''.join('<a href="#%s">%s</a>' % (r['slug'].removesuffix('-rules'), e(r['name'].removesuffix(' Opens'))) for r in every), n, c('sex', 'm', 'Male') + c('sex', 'f', 'Female'), c('style', 'gi', 'Gi') + c('style', 'nogi', 'No Gi'),
       ''.join(c('age', a, t) for a, t in old), c('unit', 'lb', 'lb').replace('<input', '<input checked') + c('unit', 'kg', 'kg'), blob, JS)
    for r in every:
        i = r['slug'].removesuffix('-rules')
        out += sec(i, r['name'] + ' Weight Classes', '<p class="body-text">On the scale: %s. Weight allowance: %s. <a href="/%s">%s rules and legal moves</a>.</p>' % (e(low(r['facts'][1])), e(low(r['facts'][2])), r['slug'], e(r['name'])) + tables(r))
    out += sec('faq', 'Questions About Weight Classes', L.faq(qa))
    out += sec('next', 'Find Your Next Event', '<p class="body-text">See every date on the <a href="/%s">Florida Jiu-Jitsu tournament calendar</a> or <a href="/jiu-jitsu-tournaments-near-me">search the tournaments near you</a> in any state, and what is legal for your age and belt in the <a href="/%s#finder">rules of all %s</a>. Buying a gi for a Gi division? The <a href="/bjj-gi-size-chart">gi size chart</a> has your size at each brand. Want to prepare with us? Look at the <a href="/schedule">class schedule</a>.</p>' % (L.CAL, L.HUB, n))
    out += sources([x for r in every for x in r['sources'] if re.search(r'(?i)weight|division|chart', x['label'] + x['mark'])] or [r['sources'][0] for r in every], day)
    t, desc = 'Jiu-Jitsu Weight Classes 2027: IBJJF, ADCC, NAGA and More', 'Type your weight and see your class at IBJJF, ADCC, NAGA, JJWL, FUJI BJJ, Grappling Industries, AGF and UFC BJJ. Every chart for men, women and kids.'
    url = L.SITE + '/' + SLUG
    ld = [{'@context': 'https://schema.org', '@type': 'WebPage', 'url': url, 'name': t, 'description': desc, 'inLanguage': 'en', 'dateModified': max(r['checked'] for r in every), 'isPartOf': {'@id': L.SITE + '/#website'}, 'publisher': {'@id': L.SITE + '/#business'}}, L.faq_data(qa, 'en')]
    return dict(title=t, desc=desc, crumb='Weight Classes', ld=ld, llms='Jiu-Jitsu weight classes of %s organizers, with a search: type a weight, sex, age and Gi or No Gi and get the class at each. Checked %s' % (n, max(r['checked'] for r in every))), out
