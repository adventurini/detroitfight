"""The legal moves finder on the page that compares the tournament rules (owner, January 1, 2027: "someone puts their sex, gi vs no gi, rank,
competition age category ... Then it gives a chart of which submissions are legal for that person across all competitions").

The charts stay in sync/library/rules/<address>.json. rules/finder.json only says which column of which chart a person belongs to, and the build
works out every mix of age, belt and style here. The page gets the finished answers and looks them up. A move that an organizer does not name
counts as legal (owner, January 1, 2027: "If unnamed it would be legal"), except in a division without any submissions. The page says which ones.
"""
import json, os, re
import library as L

AGES = [str(i) for i in range(4, 18)] + ['A', 'M']; STYLES = ('gi', 'nogi'); SEX = ('m', 'f')
KIDS, TEENS, GROWN = ('white', 'grey', 'yellow', 'orange', 'green'), ('white', 'blue', 'purple'), ('white', 'blue', 'purple', 'brown', 'black')
e = L.esc


class Bad(Exception): pass


def load(): return json.load(open(os.path.join(L.LIB, 'rules', 'finder.json'), encoding='utf-8'))
def belts(a): return GROWN if a in 'AM' else TEENS if int(a) > 15 else KIDS


def ages(s):
    out = []
    for x in s.split():
        a, _, b = x.partition('-'); out += [a] if a in 'AM' else [str(i) for i in range(int(a), int(b or a) + 1)]
    return out


def match(lines, a, g=None, b=None):
    """The lines that hold for this person. A line is [ages, style, belts, ...]; a level has no style, a division neither style nor belts."""
    return [x for x in lines if a in ages(x[0]) and (g is None or x[1] in (g, 'both')) and (b is None or b in x[1 if g is None else 2].split())]


def answer(r, w, F, a, g, b):
    """One organizer, one person: the cells of the main rows, their notes, and the other moves the organizer names."""
    line = match(w['place'], a, g, b); none = match(w.get('none', []), a, g); who = '%s, %s, %s belt, %s' % (r['slug'], a, b, g)
    if len(line) + len(none) != 1: raise Bad('finder: %d places for %s' % (len(line) + len(none), who))
    if none: return none[0][2]
    _, _, _, group, title, cols = line[0]; c = r['charts'][group]
    if (a == 'M') != (group == 'masters') and a == 'M' and not r['charts']['masters'].get('same'): raise Bad('finder: %s has its own Masters chart now' % r['slug'])
    lst = next((l for l in c.get('lists', []) if l['title'] == title), None)
    if not lst or set(cols) - set(lst['cols']): raise Bad('finder: %s has no chart "%s" with the column %s' % (r['slug'], title, ', '.join(cols)))
    rows = {x[0]: x for x in lst['rows']}; only = {(t, k): v for t, k, v in w.get('only', [])}; over = {(t, k, m): (v, n) for t, k, m, v, n in w.get('over', [])}
    white_no = [k for x in match(w.get('white_no', []), a) for k in x[1]]

    def value(k, col):
        if (title, col, k) in over: return over[title, col, k]
        if k not in rows: return None
        row = rows[k]; v = row[1][lst['cols'].index(col)]; note = row[2].split(' See the note')[0] if len(row) > 2 else ''
        if k in white_no and v == 'S': return ('N' if b == 'white' else 'Y', '')
        if k in w.get('quiet', []) or col not in only.get((title, k), [col]): note = ''
        elif (title, k) not in only and v != 'S' and ('S' in row[1] or len(set(row[1])) > 1 and v == 'N'): note = ''
        if v == 'G': v = 'Y' if g == 'nogi' else 'N'
        if v == 'g': v = 'Y' if g == 'gi' else 'N'
        return v, note

    def first(keys, col):
        for i, k in enumerate(keys):
            if isinstance(k, list):
                x, y = value(k[0], col), value(k[1], col)
                if x and y: return x if x[0] == y[0] else ('S', k[2])
                continue
            v = value(k, col)
            if v and i and k == 'trianglehead' and v[0] == 'N' and value('armbar', col)[0] != 'N': v = None      # the variation is illegal, that says nothing about the triangle
            if v: return v

    def merge(vs, k):
        if None in vs:
            if any(vs): raise Bad('finder: %s: %s is in one column and not in the other' % (who, k))
            return None
        return vs[0] if len({v[0] for v in vs}) == 1 else ('S', '')

    cells, notes, used, free = '', {}, set(), []
    for _, ks in F['rows']:
        for keys in ks:
            used |= {x for k in keys for x in (k[:2] if isinstance(k, list) else [k])}
            if g == 'nogi' and keys[0] in F['gi_only']: cells += '-'; continue
            vs = [first(keys, col) for col in cols]
            if None in vs:
                if any(vs) or keys[0] not in w.get('unnamed', {}): raise Bad('finder: %s does not name %s and finder.json does not say so' % (who, keys[0]))
                vs = [('N' if value('armbar', col)[0] == 'N' else 'Y', '') for col in cols]      # no armbar means a division without submissions
                if {x[0] for x in vs} != {'N'}: free.append(len(cells))
            v = merge(vs, keys[0])
            if v[1]: notes[len(cells)] = v[1]
            cells += v[0]
    more = []
    for k in rows:
        if k in used: continue
        v = merge([value(k, col) for col in cols], k); more.append([k, v[0], v[1]])
    return cells, notes, more, free


def label(r, w, a, g, b):
    d = [x[1] for x in w['division'] if a in ages(x[0])]; v = [x[2] for x in match(w['level'], a, None, b)] if g == 'nogi' else []
    if len(d) != 1 or len(v) > 1: raise Bad('finder: %s: %d divisions and %d levels for %s, %s belt' % (r['slug'], len(d), len(v), a, b))
    return ', '.join(d + v)


def limits(r, w, a, g, s):
    """The weight classes of this person in one line, read from the tables of the organizer's page."""
    x = [x for x in w['weight'] if a in ages(x[0]) and x[1] in (g, 'both') and x[2] in (s, '*')]
    if len(x) != 1: raise Bad('finder: %s: %d weight lists for %s, %s, %s' % (r['slug'], len(x), a, g, s))
    title, row, col = x[0][3:6]
    if title == 'text': return row
    row, col = row.replace('{age}', a), col.replace('{age}', a); t = [t for t in r['weights'] if t['title'].startswith(title)]
    if len(t) != 1: raise Bad('finder: %s: %d weight tables start with "%s"' % (r['slug'], len(t), title))
    t = t[0]; rows = [y for y in t['rows'] if y[0].startswith(row)] if row else [y for y in t['rows'] if not y[0].startswith('Challenger')]
    if not rows or row and len(rows) != 1 or col and col not in t['cols']: raise Bad('finder: %s: no weight row "%s" or column "%s"' % (r['slug'], row, col))
    i = t['cols'].index(col) + 1 if col else 1
    if row: return rows[0][i] if t.get('text') else ', '.join(rows[0][1:]) + ', over ' + rows[0][-1]
    out = []
    for y in rows:
        v = y[i]
        if v == 'Not offered': continue
        m = re.match(r'([\d.]+) and under$|[\d.]+ to ([\d.]+)$|([\d.]+ and (?:up|over))|(Over [\d.]+|No limit)$|([\d.]+)$', v)
        if not m: raise Bad('finder: %s: a weight that cannot be read: %s' % (r['slug'], v))
        v = next(z for z in m.groups() if z); out.append(v[0].lower() + v[1:])
    return ', '.join(out)


def data(every, T, F=None):
    """Everything the page needs, each answer once. p: the person in u, or one number when the organizer has no such division. u: answer in e, division in s, remarks in s. q: weight classes in s."""
    F = F or load(); U, S, K, E = [], [], [], []; P, Q = [], []
    def at(box, x):
        if x not in box: box.append(x)
        return box.index(x)
    for r in every:
        w = F['who'].get(r['slug'])
        if not w: raise Bad('finder: nothing about ' + r['slug'])
        p = []; q = []
        for g in STYLES:
            p.append([]); q.append([[], []])
            for a in AGES:
                line = []
                for b in belts(a):
                    x = answer(r, w, F, a, g, b)
                    if isinstance(x, str): line.append(at(U, [at(S, x)])); continue
                    line.append(at(U, [at(E, [x[0], {str(i): at(S, n) for i, n in x[1].items()}, [[at(K, k), v, at(S, n) if n else -1] for k, v, n in x[2]], x[3]]), at(S, label(r, w, a, g, b)), [at(S, n[3]) for n in match(w.get('notes', []), a, g, b)]]))
                p[-1].append(line)
                for i, s in enumerate(SEX): q[-1][i].append(-1 if match(w.get('none', []), a, g) else at(S, limits(r, w, a, g, s)))
        P.append(p); Q.append(q)
    name = lambda k: [T['names'][k][0], T['names'][k][1]] + ([F['short'][k]] if k in F.get('short', {}) else [])
    return dict(t=L.day(min(r['checked'] for r in every), 'en'), o=[[r['slug'], r['name'], r['name'].removesuffix(' Opens')] for r in every], g=[[n, len(ks)] for n, ks in F['rows']], r=[name(keys[0]) for _, ks in F['rows'] for keys in ks], k=[name(k) for k in K], e=E, u=U, s=S, p=P, q=Q)


def problems(every, T):
    try: data(every, T); return []
    except Bad as x: return [str(x)]
    except (KeyError, IndexError, ValueError, TypeError) as x: return ['finder: %s: %s' % (type(x).__name__, x)]


CSS = '''<style>
.lf fieldset{border:0;margin:0 0 22px;padding:0;min-width:0}.lf legend{padding:0;margin:0 0 8px;font-weight:600;font-size:18px;color:black}
.lf-c{display:flex;flex-wrap:wrap;gap:6px}.lf-c.a{display:grid;grid-template-columns:repeat(7,1fr)}.lf-c.a label:nth-last-of-type(-n+2){grid-column:span 7}
.lf-c label{position:relative;display:flex;align-items:center;justify-content:center;gap:9px;min-height:48px;padding:0 16px;border:2px solid black;background:white;color:black;font-size:17px;font-weight:600;cursor:pointer;-webkit-tap-highlight-color:transparent}
.lf-c.a label{padding:0 4px}.lf-c label[hidden]{display:none}.lf-c input{position:absolute;opacity:0;inset:0;width:100%;height:100%;margin:0;cursor:pointer}
.lf-c label:has(input:checked){background:black;color:white}.lf-c label:has(input:focus-visible){outline:4px solid var(--tatami);outline-offset:2px}
@media(hover:hover){.lf-c label:hover:not(:has(input:checked)){background:var(--tatami)}}
.lf-b{display:block;width:30px;height:10px;border:1px solid black;background:linear-gradient(90deg,var(--b) 0 62%,black 62% 88%,var(--b) 88%)}.lf-c label:has(input:checked) .lf-b{border-color:white;outline:1px solid white}
.lf-h{margin:8px 0 0;font-size:16px;line-height:1.4;color:black;max-width:720px}
.lf-r{border-top:2px solid black;margin-top:34px;padding-top:28px;scroll-margin-top:calc(var(--top) + 8px)}.lf-r:empty{display:none}.lf-r h3:focus{outline:0}.lf-r h3{margin:0 0 16px!important;font-size:clamp(40px,11vw,76px)!important}
.lf-s{display:grid;gap:10px;margin:0 0 30px}.lf-s div{padding:16px 18px 18px;border:2px solid black}.lf-s .y{background:var(--tatami)}.lf-s .n{background:black;color:white}.lf-s b{display:block;margin-bottom:4px;font-size:18px}.lf-s p{margin:0;font-size:17px;line-height:1.4;color:inherit}
.lf-k{display:flex;flex-wrap:wrap;gap:8px 18px;margin:0 0 14px;font-size:16px}.lf-k i{display:inline-block;min-width:44px;margin-right:7px;padding:3px 6px;text-align:center;font-style:normal;font-weight:600;font-size:14px;border:2px solid black}.lf-k .y{background:var(--tatami)}.lf-k .n{background:black;color:white}
.lf-w{margin:0 calc(-1*var(--side))}.lf-t{width:100%;border-collapse:separate;border-spacing:0;table-layout:fixed;font-size:16px;color:black}
.lf-t col:first-child{width:30%}.lf-t thead th{position:sticky;top:var(--top);z-index:2;height:86px;padding:6px 0;background:white;border-bottom:2px solid black;vertical-align:bottom;font-size:13px;font-weight:600;line-height:1.05}
.lf-t thead a{display:inline-block;writing-mode:vertical-rl;transform:rotate(180deg);color:black;text-decoration:none;max-height:76px;text-align:left}.lf-t thead a:hover{text-decoration:underline}
.lf-t .g th{padding:22px 6px 7px var(--side);text-align:left;font-family:var(--font-heading);font-weight:800;font-size:27px;letter-spacing:-.04em;line-height:.9;border-bottom:2px solid black}
.lf-t tbody th[scope=row]{padding:9px 6px 9px var(--side);text-align:left;font-weight:600;line-height:1.15;border-bottom:1px solid black;hyphens:manual;overflow-wrap:break-word}
.lf-t small{display:none;margin-top:2px;font-size:14px;font-weight:400}
.lf-t td.c{padding:0;text-align:center;font-size:13px;font-weight:600;border-bottom:1px solid white;border-left:1px solid white}.lf-t td.y{background:var(--tatami)}.lf-t td.n{background:black;color:white}.lf-t td.s{background:white;box-shadow:inset 0 0 0 2px black;letter-spacing:-.03em}
.lf-t .e td{padding:8px var(--side) 12px;font-size:15px;line-height:1.35;border-bottom:1px solid black}.lf-t .x th{border-bottom:0}.lf-t .x td.c{border-bottom:1px solid black}
.lf-n{margin:26px 0 0;padding:0 0 0 20px;font-size:17px;line-height:1.45;max-width:760px}.lf-n li{margin-bottom:8px}
.lf-m{width:100%;border-collapse:collapse;font-size:16px;color:black}.lf-m th,.lf-m td{padding:12px 12px 12px 0;text-align:left;vertical-align:top;border-top:1px solid black;line-height:1.35;overflow-wrap:anywhere}.lf-m th{width:36%;font-weight:600}.lf-m span{display:block;font-weight:400}
.lf .lf-q{margin:44px 0 14px!important;font-size:clamp(30px,8vw,46px)!important}.lf details{margin:28px 0 0!important}.lf details .lf-m{margin-bottom:8px}
.lf-a{display:flex;flex-wrap:wrap;gap:10px;margin:0 0 26px}.lf-a button,.lf-a a{display:inline-flex;align-items:center;min-height:48px;padding:0 18px;border:2px solid black;background:white;color:black;font:600 17px/1 var(--font-body);text-decoration:none!important;cursor:pointer}.lf-a a{background:var(--tatami)}.lf-a button:hover{background:var(--tatami)}.lf-a a:hover{background:black;color:white}
@media(min-width:760px){.lf-c.a{grid-template-columns:repeat(14,1fr)}.lf-c.a label:nth-last-of-type(-n+2){grid-column:span 7}.lf-s{grid-template-columns:repeat(3,1fr)}.lf-t col:first-child{width:28%}.lf-t thead th{height:58px;font-size:15px}.lf-t thead a{writing-mode:horizontal-tb;transform:none;max-height:none;text-align:center}.lf-t td.c{font-size:16px}.lf-t tbody th[scope=row]{font-size:18px}.lf-t small{display:block}.lf-t .g th{font-size:36px;padding-top:34px}.lf-m th{width:26%}.lf-f{display:grid;grid-template-columns:1fr 1fr;gap:0 40px}.lf-f .w{grid-column:1/-1}}
@media print{.nav,nav,footer,.lf form,.lf-a,.sticky-book{display:none!important}.lf-t thead th{position:static}}
</style>'''

BELT = dict(white='white', grey='#9b9b9b', yellow='#f2c94c', orange='#e8842c', green='#3f8f4f', blue='#2f5fc4', purple='#6b3fa0', brown='#6f4527', black='black')

JS = r'''(function(){
var D=JSON.parse(document.getElementById('lf-d').textContent),f=document.getElementById('lf-f'),R=document.getElementById('lf-r'),seen=false;
var A=['4','5','6','7','8','9','10','11','12','13','14','15','16','17','A','M'],K=['white','grey','yellow','orange','green'],J=['white','blue','purple'],G=['white','blue','purple','brown','black'];
var W={Y:['y','Yes'],N:['n','No'],S:['s','Limit']};
function h(s){return String(s).replace(/[&<>"]/g,function(c){return {'&':'&amp;','<':'&lt;','>':'&gt;','"':'&quot;'}[c];});}
function val(n){var x=f.querySelector('input[name='+n+']:checked');return x?x.value:'';}
function belts(a){return a==='A'||a==='M'?G:+a>15?J:K;}
function cap(s){return s.charAt(0).toUpperCase()+s.slice(1);}
function show(){
  var a=val('age'),l=f.querySelectorAll('[data-b]'),i,on;
  for(i=0;i<l.length;i++){on=!!a&&belts(a).indexOf(l[i].getAttribute('data-b'))>-1;l[i].hidden=!on;if(!on)l[i].querySelector('input').checked=false;}
  document.getElementById('lf-p').hidden=!!a;
}
function draw(jump){
  show();
  var x=val('sex'),g=val('style'),a=val('age'),b=val('belt');
  if(!x||!g||!a||!b){R.innerHTML='';seen=false;return;}
  var gi=g==='gi'?0:1,ai=A.indexOf(a),bi=belts(a).indexOf(b),P=[],out=[],i,j,c,u;
  for(i=0;i<D.o.length;i++){u=D.u[D.p[i][gi][ai][bi]];if(u.length===1)out.push([D.o[i][1],D.s[u[0]]]);else P.push({o:D.o[i],u:D.e[u[0]],d:u[1],r:u[2],w:D.q[i][gi][x==='m'?0:1][ai]});}
  var who=(a==='A'?'Adult':a==='M'?'Masters':'Age '+a)+', '+cap(b)+' Belt, '+(gi?'No Gi':'Gi'),all=[],no=[],dep=[],free=[],t='',r=0,n,cells,notes,miss,y,z;
  for(i=0;i<D.g.length;i++){
    t+='<tbody><tr class="g"><th scope="rowgroup" colspan="'+(P.length+1)+'">'+h(D.g[i][0])+'</th></tr>';
    for(n=0;n<D.g[i][1];n++,r++){
      if(P[0].u[0].charAt(r)==='-')continue;
      cells='';notes=[];miss=[];y=0;z=0;
      for(j=0;j<P.length;j++){
        c=P[j].u[0].charAt(r);cells+='<td class="c '+W[c][0]+'">'+W[c][1]+'</td>';
        if(P[j].u[3].indexOf(r)>-1)miss.push(h(P[j].o[2]));if(c==='Y')y++;else if(c==='N')z++;
        if(P[j].u[1][r]!==undefined)notes.push('<b>'+h(P[j].o[2])+':</b> '+h(D.s[P[j].u[1][r]]));
      }
      var short=h(D.r[r][2]||D.r[r][0]);if(miss.length)free.push(short.charAt(0).toLowerCase()+short.slice(1)+' at '+miss.join(' and '));
      if(y===P.length)all.push(short);else if(z===P.length)no.push(short);else dep.push(short);
      t+='<tr'+(notes.length?' class="x"':'')+'><th scope="row">'+h(D.r[r][0])+(D.r[r][1]?'<small>'+h(D.r[r][1])+'</small>':'')+'</th>'+cells+'</tr>';
      if(notes.length)t+='<tr class="e"><td colspan="'+(P.length+1)+'">'+notes.join('<br>')+'</td></tr>';
    }
    t+='</tbody>';
  }
  var head='<colgroup><col>'+P.map(function(){return '<col>';}).join('')+'</colgroup><thead><tr><th scope="col"><span class="sr-only">Move</span></th>'+P.map(function(p){return '<th scope="col"><a href="/'+p.o[0]+'">'+h(p.o[2])+'</a></th>';}).join('')+'</tr></thead>';
  var box=function(k,title,l){return l.length?'<div class="'+k+'"><b>'+title+'</b><p>'+l.join(', ')+'.</p></div>':'';};
  var H='<h3 tabindex="-1" id="lf-t">'+h(who)+'</h3><div class="lf-a"><button type="button" id="lf-sh">Share this chart</button><a href="/free-trial">Learn these in a free class</a></div><div class="lf-s">'+box('y','Legal everywhere',all)+box('n','Illegal everywhere',no)+box('s','Depends on the tournament',dep)+'</div>';
  H+='<p class="lf-h" style="margin-bottom:18px">Our summary of the rules, read on '+h(D.t)+'. The referee at the event has the last word.</p><p class="lf-k"><span><i class="y">Yes</i>legal</span><span><i class="n">No</i>illegal</span><span><i>Limit</i>legal with a limit, named below it</span></p>'+(free.length?'<p class="lf-h" style="margin-bottom:18px">A move that the rules do not name counts as legal here: '+free.join(', ')+'.</p>':'');
  H+='<div class="lf-w"><table class="lf-t"><caption class="sr-only">Legal moves for '+h(who)+' at '+P.length+' tournaments</caption>'+head+t+'</table></div>';
  var N=out.map(function(q){return '<b>'+h(q[0])+':</b> '+h(q[1]);});
  P.forEach(function(p){p.r.forEach(function(q){N.push('<b>'+h(p.o[1])+':</b> '+h(D.s[q]));});});
  if(N.length)H+='<h3 class="lf-q">Read This Too</h3><ul class="lf-n"><li>'+N.join('</li><li>')+'</li></ul>';
  var M={};P.forEach(function(p){p.u[2].forEach(function(m){var k=m[0];M[k]=M[k]||{Y:[],N:[],S:[]};M[k][m[1]].push(h(p.o[2])+(m[2]>-1?' ('+h(D.s[m[2]].replace(/\.$/,''))+')':''));});});
  var ks=Object.keys(M).map(Number).sort(function(p,q){return D.k[p][0]<D.k[q][0]?-1:1;});
  if(ks.length)H+='<details><summary>'+ks.length+' more moves that only some organizers name</summary><div><table class="lf-m"><caption class="sr-only">Moves that only some organizers name</caption><tbody>'+ks.map(function(k){var m=M[k];return '<tr><th scope="row">'+h(D.k[k][0])+(D.k[k][1]?'<span>'+h(D.k[k][1])+'</span>':'')+'</th><td>'+(m.Y.length?'<b>Legal:</b> '+m.Y.join(', ')+'. ':'')+(m.S.length?'<b>Limit:</b> '+m.S.join(', ')+'. ':'')+(m.N.length?'<b>Illegal:</b> '+m.N.join(', ')+'.':'')+'</td></tr>';}).join('')+'</tbody></table></div></details>';
  H+='<h3 class="lf-q">Your Division and Weight Classes</h3><p class="lf-h" style="margin-bottom:16px">For '+(+a<18?(x==='m'?'boys':'girls'):(x==='m'?'men':'women'))+', in pounds. Each number is the most you can weigh in that class. <a href="/jiu-jitsu-weight-classes#w='+x+'.'+g+'.'+a.toLowerCase()+'.0">Type your weight to find your class</a>.</p><table class="lf-m"><caption class="sr-only">Division and weight classes</caption><tbody>'+P.map(function(p){return '<tr><th scope="row"><a href="/'+p.o[0]+'#weights">'+h(p.o[1])+'</a><span>'+h(D.s[p.d])+'</span></th><td>'+h(D.s[p.w])+'</td></tr>';}).join('')+'</tbody></table>';
  R.innerHTML=H;
  var key=[x,g,a,b].join('.').toLowerCase();
  try{history.replaceState(null,'','#chart='+key);}catch(q){}
  document.getElementById('lf-sh').onclick=function(){
    var me=this,url=location.origin+location.pathname+'#chart='+key,done=function(){me.textContent='Link copied';setTimeout(function(){me.textContent='Share this chart';},2500);};
    if(navigator.share&&matchMedia('(pointer:coarse)').matches)navigator.share({title:'Legal moves: '+who,url:url}).catch(function(){});
    else if(navigator.clipboard)navigator.clipboard.writeText(url).then(done,function(){prompt('Copy this link',url);});
    else prompt('Copy this link',url);
  };
  if(!seen&&jump){var top=document.getElementById('lf-t');R.scrollIntoView({behavior:matchMedia('(prefers-reduced-motion: reduce)').matches?'auto':'smooth',block:'start'});top.focus({preventScroll:true});if(typeof gtag==='function')gtag('event','rules_chart',{style:g,group:a==='A'?'adult':a==='M'?'masters':'kids'});}
  seen=true;
}
function read(){
  var m=/^#chart=([mf])\.(gi|nogi)\.(\d+|a|m)\.([a-z]+)$/.exec(location.hash);if(!m)return false;
  var v={sex:m[1],style:m[2],age:m[3].toUpperCase(),belt:m[4]},k,x;
  for(k in v){if(k==='belt')show();x=f.querySelector('input[name='+k+'][value="'+v[k]+'"]');if(!x||x.parentNode.hidden)return false;x.checked=true;}
  return true;
}
f.addEventListener('change',function(){draw(true);ME.set({sex:val('sex'),style:val('style'),age:val('age'),belt:val('belt')});});f.addEventListener('submit',function(q){q.preventDefault();});
addEventListener('hashchange',function(){if(read()){seen=false;draw(true);}});
if(read()){draw(false);setTimeout(function(){R.scrollIntoView();},60);}else{ME.pick(f,['sex','style','age','belt'],show);draw(false);}
})();'''.replace('(function(){\n', '(function(){\n' + L.ME, 1)


def choice(name, value, text, extra='', attr=''): return '<label%s><input type="radio" name="%s" value="%s">%s%s</label>' % (attr, name, value, extra, e(text))


def section(every, T):
    d = json.dumps(data(every, T), ensure_ascii=False, separators=(',', ':')).replace('</', '<\\/')
    old = [(a, a) for a in AGES[:-2]] + [('A', 'Adult, 18 to 29'), ('M', 'Masters, 30 and up')]
    return CSS + '''<section class="section lib rl-w lf" id="finder" aria-labelledby="lf-h">
  <h2 id="lf-h">What Is Legal for You?</h2>
  <p class="body-text">Pick four things. You get one chart with every move, for you, at all %s tournaments.</p>
  <form id="lf-f" autocomplete="off"><div class="lf-f">
    <fieldset><legend>Sex</legend><div class="lf-c">%s</div></fieldset>
    <fieldset><legend>Gi or No Gi</legend><div class="lf-c">%s</div></fieldset>
    <fieldset class="w"><legend>Competition age</legend><div class="lf-c a">%s</div><p class="lf-h">The IBJJF counts the age you turn in the year of the event. AGF and Grappling Industries count your age on the day.</p></fieldset>
    <fieldset class="w"><legend>Belt</legend><div class="lf-c">%s</div><p class="lf-h" id="lf-p">Pick an age first.</p></fieldset>
  </div></form>
  <noscript><p class="body-text">This chart needs JavaScript. Every organizer's page below has its full charts.</p></noscript>
  <p class="lf-h">Sex does not change the legal moves at any of the %s. It changes your weight classes, which are under the chart.</p>
  <div class="lf-r" id="lf-r"></div>
</section>
<div class="page-divider"></div>
<script type="application/json" id="lf-d">%s</script>
<script>%s</script>
''' % (number(every), choice('sex', 'm', 'Male') + choice('sex', 'f', 'Female'), choice('style', 'gi', 'Gi') + choice('style', 'nogi', 'No Gi'),
       ''.join(choice('age', a, t) for a, t in old), ''.join(choice('belt', b, b.capitalize(), '<span class="lf-b" style="--b:%s"></span>' % c, ' data-b="%s" hidden' % b) for b, c in BELT.items()), number(every), d, JS)


def number(every): return {7: 'seven', 8: 'eight', 9: 'nine'}.get(len(every), str(len(every)))
