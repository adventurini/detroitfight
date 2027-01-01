"""The national tournament search (owner, January 1, 2027: "Might as well go National on tournament search. Can't hurt.").

/jiu-jitsu-tournaments-near-me: a visitor types a town or a ZIP code anywhere in the United States and gets the tournaments within any distance they set, or types a state, or USA for the whole country.
Its list is the Florida calendar's own events (sync/library/events.json) plus sync/library/events_us.json, the other states. The Florida calendar, its page and its tests do not read the second file.

  events_us.json   {"checked": day, "sources": {name: {name, page, ok, last_ok, note}}, "events": [...]}
                   an event: id, source, org, title, start, end, city, state, url, evidence, verified, missed, format ("gi", "nogi"), and if known venue and zip.
                   "place" names the town the search should use when the organizer prints a short name ("Bossier" is Bossier City).
                   "at" is the venue itself, latitude and longitude, when the list gives it. "also" holds the ids the same event has on another list.
                   "city" is the town the venue is in, not the big city in the event's name (owner, January 1, 2027: the addresses were not right). See smoothcomp_us.json, "towns" and "rough".
  refresh(file)    takes a harvest of the national lists: {"sources": {"naga": {"ok": true, "note": ""}}, "events": [...]}. A source that failed or gave nothing changes nothing.
                   An event that is gone from its organizer's list stays until its day has passed, with "missed" counted up. Florida events are left to the Florida calendar.
                   Smoothcomp carries most organizers (library_smoothcomp.py makes its harvest). An event that the organizer's own list already gave us is not listed a second time: same organizer, same days, within 60 miles.

Where a town or a ZIP code is: sync/library/assets/calendar/us, written by sync/tools/places_us.py. The build copies the folder to /calendar/us and the page loads one small file of it per search.
"""
import copy, json, os, re, unicodedata
import library as L
import library_finder as FI
import library_weights as LW

SLUG = 'jiu-jitsu-tournaments-near-me'
e = L.esc
US = os.path.join(L.LIB, 'assets', 'calendar', 'us')
RADII = (30, 50, 100, 250, 500)      # the buttons. Any other number goes in the box beside them (owner, January 1, 2027)
NEED = ('id', 'source', 'org', 'title', 'start', 'end', 'city', 'state', 'url', 'evidence')
FIELDS = ('title', 'city', 'state', 'venue', 'zip', 'place', 'at', 'format', 'url', 'evidence')
FIRST = 40          # so many tournaments show at once, the button under the list shows more
STATES = dict(AL='Alabama', AK='Alaska', AZ='Arizona', AR='Arkansas', CA='California', CO='Colorado', CT='Connecticut', DE='Delaware', DC='District of Columbia', FL='Florida', GA='Georgia', HI='Hawaii', ID='Idaho', IL='Illinois',
              IN='Indiana', IA='Iowa', KS='Kansas', KY='Kentucky', LA='Louisiana', ME='Maine', MD='Maryland', MA='Massachusetts', MI='Michigan', MN='Minnesota', MS='Mississippi', MO='Missouri', MT='Montana', NE='Nebraska', NV='Nevada',
              NH='New Hampshire', NJ='New Jersey', NM='New Mexico', NY='New York', NC='North Carolina', ND='North Dakota', OH='Ohio', OK='Oklahoma', OR='Oregon', PA='Pennsylvania', RI='Rhode Island', SC='South Carolina', SD='South Dakota',
              TN='Tennessee', TX='Texas', UT='Utah', VT='Vermont', VA='Virginia', WA='Washington', WV='West Virginia', WI='Wisconsin', WY='Wyoming')
FILES = {}


def plain(n):
    """The plain name of a town. The page does the same to what a visitor types, and sync/tools/places_us.py to the lists."""
    n = unicodedata.normalize('NFKD', n).encode('ascii', 'ignore').decode().lower().replace('-', ' ')
    n = re.sub(r'[^a-z ]', '', n); n = re.sub(r'\bsaint\b', 'st', n); n = re.sub(r'\bfort\b', 'ft', n); n = re.sub(r'\bmount\b', 'mt', n)
    return re.sub(r' +', ' ', n).strip()


def part(name):
    if name not in FILES:
        p = os.path.join(US, name + '.json'); FILES[name] = json.load(open(p, encoding='utf-8')) if os.path.exists(p) else {}
    return FILES[name]


def where(x):
    """Latitude and longitude of an event: the venue if the list gives it, else its ZIP code, else its town."""
    if x.get('at'): return x['at']
    return middle(x)


def middle(x):
    z = x.get('zip') or ''
    if re.fullmatch(r'\d{5}', z) and z in part('z' + z[0]): return part('z' + z[0])[z]
    k = plain(x.get('place') or x['city'])
    hit = [p for p in part('c-' + k[0]).get(k, []) if p[0] == x['state']] if k else []
    return hit[0][1:] if hit else None


def load(): return L.load('events_us.json')


def decided(): return L.load('smoothcomp_us.json')


def rough(x, own=None): return x['id'].removeprefix('smoothcomp-') in (own or decided()).get('rough', {})          # its pin is only the middle of the town


def maplink(x, own=None):
    """The organizer's pin, else the hall by its name. Nothing when all we know is the town."""
    return L.maplink({k: v for k, v in x.items() if k != 'at'} if rough(x, own) else x)


def problems(doc=None):
    doc = doc or load(); bad = []; seen = set()
    if not part('z3') or not part('c-a'): return ['us: the place files are missing, run sync/tools/places_us.py']
    for x in doc.get('events', []):
        i = x.get('id') or '?'; miss = [k for k in NEED if not x.get(k)]
        if miss: bad.append('us: %s: no %s' % (i, ', '.join(miss))); continue
        if i in seen: bad.append('us: %s is listed twice' % i)
        seen.add(i)
        if not all(re.fullmatch(r'\d{4}-\d\d-\d\d', x[k]) for k in ('start', 'end')) or x['start'] > x['end']: bad.append('us: %s: the dates are not right' % i)
        if x['state'] not in STATES: bad.append('us: %s: %s is not a state' % (i, x['state']))
        elif not where(x): bad.append('us: %s: the search does not know where %s, %s is. Add "zip", or "place" with the name of the town' % (i, x['city'], x['state']))
        if x.get('at'):
            a = x['at']; m = middle(x)
            if not (18 < a[0] < 72 and -180 < a[1] < -64): bad.append('us: %s: "at" is not in the United States' % i)
            elif m and L.miles(a, m) > 100: bad.append('us: %s: "at" is %d miles from %s, %s' % (i, L.miles(a, m), x['city'], x['state']))
        if x['source'] not in doc.get('sources', {}): bad.append('us: %s: no source called %s' % (i, x['source']))
        host = re.sub(r'^https://([^/]+).*', r'\1', x['url'])
        if not x['url'].startswith('https://') or not any(host == h or host.endswith('.' + h) for h in L.HOSTS): bad.append('us: %s: the address is not an organizer we know: %s' % (i, x['url']))
        if re.search(r'[\u2013\u2014]|(?<!Jiu)-', x['title'] + x.get('venue', '')): bad.append('us: %s: a hyphen or dash in the name or the venue' % i)
        if set(x.get('format', [])) - {'gi', 'nogi'}: bad.append('us: %s: format is "gi", "nogi" or both' % i)
    return bad


def events():
    """Every coming tournament in the United States, soonest first: the Florida calendar's list, then the national one without what the first already has."""
    fl = [x for x in L.upcoming() if x['state'] in STATES]
    have = {x['id'] for x in fl} | {(x['org'], x['start'], plain(x['city'])) for x in fl if x['org'] != 'IBJJF'}
    us = [x for x in load()['events'] if x['end'] >= L.TODAY and x['id'] not in have and (x['org'], x['start'], plain(x['city'])) not in have]
    return sorted(fl + us, key=lambda x: (x['start'], x['title']))


def twin(x, source, events):
    """The same tournament on another list: same organizer, the days meet or touch, and not more than 60 miles apart. Two entries of one list are never the same."""
    import datetime
    day = lambda s, n: (L.iso(s) + datetime.timedelta(days=n)).isoformat(); a = where(x)
    for y in events:
        if y['source'] != source and y['org'] == x.get('org') and day(y['start'], -1) <= x['start'] <= day(y['end'], 1):
            b = where(y)
            if a and b and L.miles(a, b) <= 60: return y


def settle(x, towns):
    """A town that a person corrected stays corrected, whatever the list prints."""
    t = towns.get((x.get('id') or '').removeprefix('smoothcomp-'))
    if t: return dict(x, city=t[0], state=t[1])
    return x


def refresh(harvest_file, today=None):
    h = json.load(open(harvest_file, encoding='utf-8')); today = today or L.TODAY; doc = load(); before = copy.deepcopy(doc); log = []; by = {x['id']: x for x in doc['events']}; by.update({i: x for x in doc['events'] for i in x.get('also', [])}); good = set(); same = 0; towns = decided()['towns']
    for name, s in h.get('sources', {}).items():
        cur = doc['sources'].get(name)
        if cur is None: log.append('SOURCE NOT KNOWN, left out: ' + name); continue
        got = [x for x in h.get('events', []) if x.get('source') == name and x.get('state') != 'FL']
        if not s.get('ok') or not got:
            why = s.get('note') or ('the page gave no events' if s.get('ok') else 'not readable'); cur.update(ok=False, note=why); log.append('SOURCE FAILED: %s, %s. Its events stay as they are.' % (name, why)); continue
        good.add(name); cur.update(ok=True, last_ok=today, note=s.get('note', '')); seen = set()
        for x in got:
            x = settle(x, towns); i = x.get('id')
            if not i or i in seen: continue
            seen.add(i); old = by.get(i)
            if old is None and x.get('start'):
                old = twin(dict(x, end=x.get('end') or x['start']), name, doc['events'])
                if old is not None: old.setdefault('also', []).append(i); by[i] = old
            if old is not None and old['source'] != name:            # another list has it too: keep the organizer's own entry, add where the venue is
                same += 1; old['verified'] = today; old['missed'] = 0
                if x.get('at') and not old.get('at'): old['at'] = x['at']
                if x.get('start') and not old['start'] <= x['start'] <= old['end']: log.append('THE LISTS DIFFER, open both: %s is %s to %s, %s says %s' % (old['title'], old['start'], old['end'], name, x['start']))
                continue
            if old is None:
                new = dict(id=i, source=name, org=x.get('org'), title=x.get('title'), start=x.get('start'), end=x.get('end') or x.get('start'), city=x.get('city'), state=x.get('state'), venue=x.get('venue', ''), format=x.get('format', []),
                           url=x.get('url'), evidence=x.get('evidence') or cur.get('page'), verified=today, missed=0)
                for k in ('zip', 'place', 'at'):
                    if x.get(k): new[k] = x[k]
                doc['events'].append(new); by[i] = new; log.append('ADDED: %s, %s, %s, %s' % (new['title'], new['start'], new['city'], new['state'])); continue
            a, b = x.get('start') or old['start'], x.get('end') or x.get('start') or old['end']
            if (a, b) != (old['start'], old['end']): log.append('NEW DATE: %s, %s to %s (was %s to %s)' % (old['title'], a, b, old['start'], old['end'])); old['start'], old['end'] = a, b
            if x.get('at') and old.get('at') and L.miles(x['at'], old['at']) > 1:
                log.append('THE PIN MOVED %d miles, check the town and the venue: %s, %s' % (L.miles(x['at'], old['at']), i, old['title']))
                if old.get('venue') and not x.get('venue'): old['venue'] = ''; old.pop('zip', None)
            if x.get('venue') and (old.get('venue') or '').startswith(x['venue'] + ', '): x = dict(x, venue=old['venue'])          # the list prints the hall, we already have its street too
            for k in FIELDS:
                if x.get(k) not in (None, '') and x[k] != old.get(k):
                    if k in ('city', 'state', 'venue', 'url'): log.append('%s: %s is now %s' % (old['title'], k, x[k]))
                    old[k] = x[k]
            old['verified'] = today; old['missed'] = 0
        for y in doc['events']:
            if y['source'] == name and y['end'] >= today and y['id'] not in seen: y['missed'] = y.get('missed', 0) + 1; log.append('NOT ON THE ORGANIZER LIST (%d in a row): %s. It stays, open its page.' % (y['missed'], y['title']))
    for name in doc['sources']:
        if name not in h.get('sources', {}): log.append('SOURCE NOT READ: ' + name)
    if same: log.append('%d tournaments are on two lists and stay one entry' % same)
    past = [x for x in doc['events'] if x['end'] < today]; doc['events'] = sorted((x for x in doc['events'] if x['end'] >= today), key=lambda x: (x['start'], x['title']))
    if past: log.append('%d past events taken off' % len(past))
    if good and good == set(doc['sources']): doc['checked'] = today               # only a run that read every list moves the date on the page
    bad = problems(doc)
    if len(before['events']) - len(past) > len(doc['events']): bad.append('us: events would disappear')
    if bad: print('REFUSED, nothing was changed:\n' + '\n'.join(bad)); raise SystemExit(2)
    put = lambda f, x: L.put(os.path.join(L.LIB, f), json.dumps(x, indent=1, ensure_ascii=False) + '\n')
    if json.dumps(before, sort_keys=True) != json.dumps(doc, sort_keys=True): put('events_us.last-good.json', before)
    put('events_us.json', doc); print('\n'.join(log) or 'no change'); print('national lists read: %d of %d' % (len(good), len(doc['sources'])))
    return log


CSS = '''<style>
.tu-f{display:grid;grid-template-columns:minmax(0,1fr);gap:20px;max-width:760px}.tu-f legend,.tu-f .tu-lb{display:block;margin:0 0 8px;padding:0;font-size:16px;font-weight:600;color:black}.tu-f fieldset{margin:0;padding:0;border:0;min-width:0}
.tu-q{display:flex;gap:8px}.tu-q input{flex:1;min-width:0;min-height:56px;padding:0 14px;border:2px solid black;border-radius:0;background:white;color:black;font:600 20px/1 var(--font-body)}
.tu-q button{min-height:56px;padding:0 22px;border:2px solid black;border-radius:0;background:black;color:white;font:600 18px/1 var(--font-body);cursor:pointer}
.tu-q input:focus-visible,.tu-q button:focus-visible,.tu-o select:focus-visible,.tu-c button:focus-visible{outline:4px solid var(--tatami);outline-offset:2px}
.tu-o{position:relative;max-width:min(360px,100%)}.tu-o select{width:100%;min-height:52px;padding:0 38px 0 14px;border:2px solid black;border-radius:0;background:white;color:black;font:600 18px/1 var(--font-body);-webkit-appearance:none;appearance:none}
.tu-o::after{content:"";position:absolute;right:16px;bottom:19px;border:7px solid transparent;border-top-color:black;pointer-events:none}
.tu-h{margin:8px 0 0;font-size:16px;line-height:1.4;color:black}
.tu-r{display:flex;align-items:center;gap:10px;margin:10px 0 0;font-size:17px;font-weight:600;color:black}.tu-r input{width:96px;min-height:48px;padding:0 12px;border:2px solid black;border-radius:0;background:white;color:black;font:600 18px/1 var(--font-body)}.tu-r input:focus-visible{outline:4px solid var(--tatami);outline-offset:2px}.tu-r:has(input:not(:placeholder-shown)) input{background:black;color:white}
.tu-s{margin:26px 0 0;padding-top:22px;border-top:2px solid black;font-size:19px;line-height:1.35;font-weight:600;color:black;scroll-margin-top:calc(var(--top) + 8px)}.tu-s:empty{display:none}
.tu-c{display:flex;flex-wrap:wrap;gap:8px;margin:12px 0 0;font-size:16px;font-weight:400;align-items:center}.tu-c:empty{display:none}
.tu-c button{min-height:44px;padding:0 14px;border:2px solid black;border-radius:0;background:white;color:black;font:600 16px/1 var(--font-body);cursor:pointer}@media(hover:hover){.tu-c button:hover{background:var(--tatami)}}
.tu-g h3{margin:40px 0 4px!important;color:black!important}
.tu-l{list-style:none;margin:0;padding:0}.tu-e{display:grid;grid-template-columns:170px 1fr;gap:4px 24px;padding:16px 0;border-top:1px solid black}
.tu-e time{font-size:17px;font-weight:600;color:black}.tu-e p{margin:4px 0 0;font-size:16px;line-height:1.4;color:black}.tu-e p a{text-decoration:underline;text-underline-offset:3px}
.tu-t{font-family:var(--font-heading);font-weight:800;font-size:23px;line-height:1.15;color:black;text-decoration:none}@media(hover:hover){.tu-t:hover{text-decoration:underline;text-underline-offset:4px}}
.tu-m{display:inline-block;margin:6px 0 0;padding:2px 9px;background:var(--tatami);font-size:15px;font-weight:600;color:black}
.tu-more{display:block;width:100%;max-width:420px;min-height:56px;margin:34px 0 0;border:2px solid black;border-radius:0;background:white;color:black;font:600 18px/1 var(--font-body);cursor:pointer}.tu-more:focus-visible{outline:4px solid var(--tatami);outline-offset:2px}@media(hover:hover){.tu-more:hover{background:var(--tatami)}}
.tu-e[hidden],.tu-g[hidden],.tu-m[hidden],.tu-more[hidden]{display:none}
@media(max-width:640px){.tu-e{grid-template-columns:1fr}.tu-q button{padding:0 16px}}
</style>'''

JS = r'''(function(){
var f=document.getElementById('tu-f'),q=f.elements.q,S=document.getElementById('tu-s'),E=[].slice.call(document.querySelectorAll('.tu-e')),G=[].slice.call(document.querySelectorAll('.tu-g')),C={},at=null,area='',name='',others=[],lim=__FIRST__,M=document.getElementById('tu-more'),ST=__STATES__,LAND=['usa','us','united states','united states of america','america'];   // area: a state's two letters, or USA
function h(s){return String(s).replace(/[&<>"]/g,function(c){return {'&':'&amp;','<':'&lt;','>':'&gt;','"':'&quot;'}[c];});}
function plain(s){return s.normalize('NFKD').replace(/[\u0300-\u036f]/g,'').toLowerCase().replace(/-/g,' ').replace(/[^a-z ]/g,'').replace(/\bsaint\b/g,'st').replace(/\bfort\b/g,'ft').replace(/\bmount\b/g,'mt').replace(/ +/g,' ').trim();}
function title(k){return k.replace(/\b[a-z]/g,function(c){return c.toUpperCase();});}
function code(t){var k;if(t.length===2&&ST[t.toUpperCase()])return t.toUpperCase();for(k in ST)if(ST[k]===t)return k;return '';}
function get(file){return C[file]||(C[file]=fetch('/calendar/us/'+file+'.json').then(function(r){if(!r.ok)throw 0;return r.json();}));}
function miles(a,b){var p=a[0]*Math.PI/180,r=b[0]*Math.PI/180,d=(b[1]-a[1])*Math.PI/180;return 3958.8*2*Math.asin(Math.sqrt(Math.pow(Math.sin((r-p)/2),2)+Math.cos(p)*Math.cos(r)*Math.pow(Math.sin(d/2),2)));}
function rad(){var x=f.querySelector('input[name=r]:checked'),n=+f.elements.d.value.replace(/[.,]\d{1,2}$/,'').replace(/\D/g,'');return n?Math.min(n,9999):x?+x.value:100;}
function setRad(n){var x=f.querySelector('input[name=r][value="'+n+'"]');[].forEach.call(f.querySelectorAll('input[name=r]'),function(y){y.checked=y===x;});f.elements.d.value=x?'':n;}
function big(s){return s.replace(/\b[a-z]/g,function(c){return c.toUpperCase();}).replace(' Of ',' of ');}
function mi(n){return n+(n===1?' mile':' miles');}
function say(text,list){at=null;area='';name='';others=list||[];show();S.innerHTML='<span>'+h(text)+'</span>'+pick('');}
function pick(lead){return others.length?'<div class="tu-c">'+(lead?'<span>'+lead+'</span>':'')+others.map(function(o){return o[2]?'<button type="button" data-st="'+o[2]+'">'+h(o[0])+'</button>':'<button type="button" data-n="'+h(o[0])+'" data-ll="'+o[1].join(',')+'">'+h(o[0])+'</button>';}).join('')+'</div>':'';}
function show(){
  var o=f.elements.o.value,r=rad(),n=0,best=null,whole='<div class="tu-c"><button type="button" id="tu-x">Show the whole country</button></div>',by=o?' by '+h(o):'';
  E.forEach(function(li){
    var ok=!o||li.dataset.org===o,m,ll,tag=li.querySelector('.tu-m');
    if(at){ll=li.dataset.ll.split(',');m=miles(at,[+ll[0],+ll[1]]);if(ok&&(!best||m<best[0]))best=[m,li];ok=ok&&m<=r;tag.textContent=m<3?'Under 3 miles away':'About '+Math.round(m)+' miles away';tag.hidden=false;}else{tag.hidden=true;if(area&&area!=='USA')ok=ok&&li.dataset.city.slice(-2)===area;}
    if(ok)n++;li.hidden=!ok||n>lim;
  });
  G.forEach(function(g){g.hidden=!g.querySelector('.tu-e:not([hidden])');});
  M.hidden=n<=lim;M.textContent='Show '+Math.min(__FIRST__,n-lim)+' more of '+n;
  if(at)S.innerHTML='<span>'+(n?n+(n===1?' tournament':' tournaments')+by+' within '+mi(r)+' of '+h(name)+', soonest first.':'No tournament'+by+' on our list within '+mi(r)+' of '+h(name)+'.'+(best?' The nearest is about '+Math.round(best[0])+' miles away: '+h(best[1].querySelector('.tu-t').textContent)+' in '+h(best[1].dataset.city)+'.':''))+'</span>'+pick('Or did you mean:')+whole;
  else if(area&&area!=='USA')S.innerHTML='<span>'+(n?n+(n===1?' tournament':' tournaments')+by+' in '+h(name)+', soonest first.':'No tournament'+by+' on our list in '+h(name)+' today. Type your town and we show the nearest one.')+'</span>'+whole;
  else if(area)S.innerHTML='<span>'+n+(n===1?' tournament':' tournaments')+by+' in the whole country, soonest first.</span>';
  else S.innerHTML=o?'<span>'+n+(n===1?' tournament':' tournaments')+' by '+h(o)+' in the whole country.</span>':'';
  if(at||area||location.hash)try{history.replaceState(null,'',at?'#near='+encodeURIComponent(name)+'&r='+r+'&at='+at.join(','):area==='USA'?'#usa':area?'#state='+area:location.pathname+location.search);}catch(x){}
}
function jump(what){S.scrollIntoView({behavior:matchMedia('(prefers-reduced-motion: reduce)').matches?'auto':'smooth',block:'start'});if(typeof gtag==='function')gtag('event','tournament_search',what);}
function set(ll,label,list,go){at=ll;area='';name=label;others=list||[];lim=__FIRST__;show();if(go)jump({scope:'distance',radius:rad()});}
function setArea(a,go){at=null;area=a;name=a==='USA'?'':big(ST[a]);others=[];lim=__FIRST__;show();if(go)jump({scope:a==='USA'?'country':'state'});}
function split(s){
  var a=s.split(','),c=null,t='',k,w;
  if(a.length>1){c=plain(a.slice(0,-1).join(' '));t=code(plain(a[a.length-1]));}
  else{w=plain(s).split(' ');for(k=1;k<=3&&k<w.length;k++){t=code(w.slice(-k).join(' '));if(t){c=w.slice(0,-k).join(' ');break;}}}
  return c&&t?[c,t]:null;
}
function find(text){
  var s=text.trim(),whole,sp,st;if(!s)return;
  whole=plain(s);if(LAND.indexOf(whole)>=0)return setArea('USA',1);
  s=s.replace(/[\s,]+(usa|u\.s\.a?\.?|united states)$/i,'');st=code(plain(s).replace(/^state of /,''));
  if(st&&!/^(new york|washington)$/.test(plain(s)))return setArea(st,1);                     // New York and Washington are cities first, with the state one tap away
  var fail=function(){say('The search could not load. Check your connection and try again.');};
  if(/^\d{5}$/.test(s)){get('z'+s.charAt(0)).then(function(z){if(z[s])set(z[s],'ZIP code '+s,[],1);else say('We do not know the ZIP code '+s+'. Try the name of the town.');},fail);return;}
  whole=plain(s);sp=split(s);
  if(/\d/.test(s)||!whole){say('Type a town, such as Dallas, TX, a 5 digit ZIP code, a state, or USA.');return;}
  get('c-'+whole.charAt(0)).then(function(c){
    var hit,all=function(k,skip){return c[k].filter(function(p){return p[0]!==skip;}).slice(0,8).map(function(p){return [title(k)+', '+p[0],[p[1],p[2]]];});};
    if(sp&&c[sp[0]]&&(hit=c[sp[0]].filter(function(p){return p[0]===sp[1];})[0]))return set([hit[1],hit[2]],title(sp[0])+', '+sp[1],[],1);
    if(c[whole]){hit=c[whole][0];return set([hit[1],hit[2]],title(whole)+', '+hit[0],(st?[['All of '+big(ST[st])+' State',null,st]]:[]).concat(all(whole,hit[0])),1);}
    if(sp&&c[sp[0]])return say('We have no '+title(sp[0])+' in '+ST[sp[1]].replace(/\b[a-z]/g,function(x){return x.toUpperCase();})+'. Did you mean one of these?',all(sp[0],''));
    say('We do not know a town or a state called '+s+'. Check the spelling or type a ZIP code.');
  },fail);
}
f.addEventListener('submit',function(x){x.preventDefault();find(q.value);q.blur();});
f.addEventListener('change',function(x){if(x.target.name==='r')f.elements.d.value='';if(x.target.name==='r'||x.target.name==='o')show();});
f.elements.d.addEventListener('input',function(){if(/\d/.test(this.value)){[].forEach.call(f.querySelectorAll('input[name=r]'),function(y){y.checked=false;});}else setRad(100);show();});
M.addEventListener('click',function(){var k=lim,t=S.innerHTML;lim+=__FIRST__;show();S.innerHTML=t;var v=E.filter(function(li){return !li.hidden;})[k];if(v)v.querySelector('a').focus({preventScroll:true});});
S.addEventListener('click',function(x){var b=x.target.closest('button');if(!b)return;if(b.id==='tu-x'){q.value='';setArea('USA',0);return;}if(b.dataset.st){q.value=big(ST[b.dataset.st]);setArea(b.dataset.st,0);return;}var ll=b.dataset.ll.split(',');q.value=b.dataset.n;set([+ll[0],+ll[1]],b.dataset.n,[],0);});
var H=location.hash;show();
(function(){
  var m=/^#state=([A-Z]{2})$/.exec(H);if(H==='#usa'){q.value='USA';return setArea('USA',0);}if(m&&ST[m[1]]){q.value=big(ST[m[1]]);return setArea(m[1],0);}
  m=/^#q=([^&]+)&r=(\d{1,4})$/.exec(H);if(m){setRad(+m[2]||100);try{q.value=decodeURIComponent(m[1]);}catch(y){return;}find(q.value);return;}
  m=/^#near=([^&]+)&r=(\d{1,4})&at=(-?[\d.]+),(-?[\d.]+)$/.exec(H);if(!m)return;setRad(+m[2]||100);
  try{name=decodeURIComponent(m[1]);}catch(y){return;}
  q.value=name.replace(/^ZIP code /,'');set([+m[3],+m[4]],name,[],0);
})();
})();'''

WD = ('Mon', 'Tue', 'Wed', 'Thu', 'Fri', 'Sat', 'Sun')


def when(x):
    a, b = L.iso(x['start']), L.iso(x['end']); m = L.M['en']
    if a == b: return '%s, %s %d' % (WD[a.weekday()], m[a.month - 1], a.day)
    return '%s %d to %s%d' % (m[a.month - 1], a.day, '' if a.month == b.month else m[b.month - 1] + ' ', b.day)


OWN = {}


def row(x, rules):
    k = x.get('format') or []; fmt = 'Gi and No Gi' if len(k) == 2 else 'Gi' if k == ['gi'] else 'No Gi' if k == ['nogi'] else ''
    spot = where(x); link = maplink(x, OWN or OWN.update(decided()) or OWN); line = e(L.address(x))
    if link: line = '<a href="%s" target="_blank" rel="noopener" data-ev="tournament_map" data-id="%s" aria-label="Map: %s">%s</a>' % (e(link), e(x['id']), line, line)
    line += '. ' + fmt + '.' if fmt else '.'
    more = ['<a href="/%s">%s rules</a>' % (rules[x['org']], e(x['org']))] if rules.get(x['org']) else []
    if x['state'] == 'FL' and 'source' not in x: more.append('<a href="/%s#%s">On the Florida calendar</a>' % (L.CAL, x['id']))
    return ('<li class="tu-e" data-ll="%s,%s" data-org="%s" data-city="%s"><time datetime="%s">%s</time><div><a class="tu-t" href="%s" target="_blank" rel="noopener" data-ev="tournament_registration" data-id="%s">%s</a>'
            '<p>%s</p>%s<p><b class="tu-m" hidden></b></p></div></li>') % (round(spot[0], 4), round(spot[1], 4), e(x['org']), e('%s, %s' % (x['city'], x['state'])), x['start'], e(when(x)), e(x['url']), e(x['id']), e(x['title']), line,
                                                                       '<p>%s</p>' % '. '.join(more) if more else '')


def page():
    import library_rules as R
    doc = load(); ev = [x for x in events() if where(x)]; day = L.day(doc['checked'], 'en'); n = len(ev); states = len({x['state'] for x in ev} - {'DC'}); places = '%d states' % states + (' and Washington, DC' if any(x['state'] == 'DC' for x in ev) else ''); c = FI.choice
    rules = {o: R.link(o) for o in {x['org'] for x in ev}}
    orgs = {}
    for x in ev: orgs[x['org']] = orgs.get(x['org'], 0) + 1
    order = sorted(orgs, key=lambda o: (-orgs[o], o))
    groups = {}
    for x in ev: groups.setdefault(x['start'][:7], []).append(x)
    lst = ''.join('<div class="tu-g"><h3>%s %s</h3><ul class="tu-l">%s</ul></div>' % (L.M['en'][int(m[5:]) - 1], m[:4], ''.join(row(x, rules) for x in v)) for m, v in sorted(groups.items()))
    qa = [('How do I find a Jiu-Jitsu tournament near me?', 'Type your town or your ZIP code in the search on this page and set how far you are willing to drive, 30 miles or 800. You can also type a state, or USA for the whole country. You get every tournament on our list there, soonest first, each with a link to the organizer\'s own page, where you register.'),
          ('Which tournaments are on this list?', '%d tournaments in %s as of %s. We read the public list on Smoothcomp, where most organizers take registrations, among them Grappling Industries, FUJI BJJ, NEWBREED, Grappling X and Tap Cancer Out. The IBJJF, Jiu Jitsu World League, NAGA and AGF we read on their own sites. Florida comes from our own calendar.' % (n, places, day)),
          ('Can a white belt enter a tournament?', 'Yes. Every organizer in our rules tool has divisions for white belts or beginners, and most have kids divisions too. Pick your age and belt in the tool and you see which submissions are legal for you at each organizer before you sign up.'),
          ('Which weight class will I be in?', 'Each organizer prints its own chart, and some weigh you in your gi. Type your weight on our weight classes page and you get your class at eight organizers at once.')]
    out = L.LIBCSS + R.CSS + FI.CSS + CSS + '''<section class="sub-hero">
  <p class="hero-eyebrow">Checked %s</p>
  <h1>Jiu-Jitsu Tournaments Near Me</h1>
  <p class="body-text">Type a town or a ZIP code and set the miles, or type a whole state, and see the Jiu-Jitsu and grappling tournaments there. %d tournaments in %s are on the list today.</p>
  <p class="body-text" style="font-size:17px;margin-bottom:0;">Every name links to the page where you register. Florida is the list we know best: it has <a href="/%s">a calendar of its own</a>, checked every Monday.</p>
</section>
<section class="section lib rl-w lf" id="find" aria-labelledby="tu-h">
  <h2 id="tu-h">Find a Tournament Near You</h2>
  <form id="tu-f" class="tu-f" autocomplete="off">
    <div><label class="tu-lb" for="tu-q">Town, ZIP code or state</label><div class="tu-q"><input id="tu-q" name="q" type="text" enterkeyhint="search" autocapitalize="words" maxlength="60" placeholder="Dallas, TX or 75201" aria-describedby="tu-h1"><button type="submit">Search</button></div><p class="tu-h" id="tu-h1">Type Texas or TX for a whole state. Type USA for the whole country.</p></div>
    <fieldset><legend>How far will you drive?</legend><div class="lf-c">%s</div><label class="tu-r">Or any number <input name="d" type="text" inputmode="numeric" autocomplete="off" enterkeyhint="search" maxlength="5" placeholder=" "> miles</label></fieldset>
    <div><label class="tu-lb" for="tu-o">Organizer</label><div class="tu-o"><select id="tu-o" name="o"><option value="">All organizers</option>%s</select></div></div>
  </form>
  <noscript><p class="body-text">The search needs JavaScript. The whole list is below, soonest first.</p></noscript>
  <div class="tu-s" id="tu-s" role="status" aria-live="polite"></div>
  %s
  <button type="button" class="tu-more" id="tu-more" hidden></button>
</section>
<div class="page-divider"></div>
<script>%s</script>
''' % (e(day), n, places, L.CAL, ''.join(c('r', str(r), '%d miles' % r).replace('<input', '<input checked') if r == 100 else c('r', str(r), '%d miles' % r) for r in RADII),
       ''.join('<option value="%s">%s (%d)</option>' % (e(o), e(o), orgs[o]) for o in order), lst, JS.replace('__FIRST__', str(FIRST)).replace('__STATES__', json.dumps({k: plain(v) for k, v in STATES.items()}, separators=(',', ':'))))
    src = ''.join('<tr><th scope="row">%s</th><td>%d</td><td><a href="%s" target="_blank" rel="noopener">%s</a>. %s.</td></tr>' % (e(s['name']), sum(1 for x in ev if x.get('source') == k), e(s['page']), e(s['page'].split('/')[2].removeprefix('www.')), e(s['note'].rstrip('.'))) for k, s in doc['sources'].items())
    rest = sum(1 for x in ev if 'source' not in x)
    out += R.sec('list', 'What Is on This List', R.para('We only list a tournament when the organizer\'s own page, or the page where it takes registrations, shows its name, its day and its town.') +
                 '<div class="results-table-wrap"><table class="rl-k t"><caption class="sr-only">Where the list comes from</caption><thead><tr><th scope="col">Source</th><th scope="col">On the list</th><th scope="col">What we read</th></tr></thead><tbody>%s<tr><th scope="row">Florida calendar</th><td>%d</td><td><a href="/%s">Our own calendar</a>: Florida and the major championships.</td></tr></tbody></table></div>' % (src, rest, L.CAL) +
                 R.para('<strong>Not on the list:</strong> seminars, private events inside one academy, professional shows, and small tournaments that take registrations somewhere else. The IBJJF adds its later dates during the year.') +
                 R.para('A tournament can move or sell out. Open the organizer\'s page before you book a trip.'))
    out += R.sec('faq', 'Questions About Finding a Tournament', L.faq(qa))
    out += R.sec('next', 'Before You Register', R.ul([
        '<a href="/%s#finder">What is legal for your age and belt</a> at each organizer, in one chart.' % L.HUB,
        '<a href="/%s">Your weight class</a> at eight organizers, from one weight.' % LW.SLUG,
        '<a href="/bjj-gi-size-chart">Your gi size</a> at each brand, if you need a gi for a Gi division.',
        'Competing in or near Orlando? <a href="/visit">Visitors can train with us in Winter Springs</a> before an event.']))
    out += '<section class="section lib rl-w" aria-labelledby="src">\n  <h2 id="src">Where This Comes From</h2>\n  <p class="body-text">Dates and towns: the organizers\' own pages, last read on %s. Where a town or a ZIP code is: GeoNames (CC BY 4.0) and the United States Census Bureau.</p><p class="body-text">Do you run a tournament that is missing, or did you find a mistake? Text us at <a href="sms:+14077804136">407-780-4136</a>.</p>\n</section>' % e(day)
    t = 'Jiu-Jitsu Tournaments Near Me: Search by City or ZIP'
    desc = 'Type a town, a ZIP code or a state and see the Jiu-Jitsu and grappling tournaments there, within any distance: IBJJF, JJWL, NAGA, Grappling Industries and more.'
    url = L.SITE + '/' + SLUG
    ld = [{'@context': 'https://schema.org', '@type': 'WebPage', 'url': url, 'name': t, 'description': desc, 'inLanguage': 'en', 'dateModified': doc['checked'], 'isPartOf': {'@id': L.SITE + '/#website'}, 'publisher': {'@id': L.SITE + '/#business'}}, L.faq_data(qa, 'en')]
    return dict(title=t, desc=desc, crumb='Tournaments Near Me', ld=ld, llms='Jiu-Jitsu tournaments in the United States with a search by town or ZIP code and any distance, by state, or for the whole country: %d tournaments in %s, read on the organizers\' own pages. Checked %s' % (n, places, doc['checked'])), out


def pages():
    bad = problems()
    for b in bad: print('CHECK: US ' + b)
    if bad: return [(SLUG, dict(), None)]
    towns = decided()['towns']
    for x in load()['events']:            # a NOTE, not a CHECK: it must not hold back the Monday refresh
        m = middle(dict(x, zip='')); k = L.miles(x['at'], m) if x.get('at') and m and not x.get('zip') and x['state'] != 'AK' and x['id'].removeprefix('smoothcomp-') not in towns else 0
        if k > 9 and x['end'] >= L.TODAY: print('NOTE: US %s, %s: the venue is %d miles from the middle of %s, %s. Look up the town it is in, and put it in "towns" of smoothcomp_us.json' % (x['id'], x['title'], k, x['city'], x['state']))
    for x in events():
        if not where(x): print('CHECK: US %s: the search does not know where %s, %s is, so the national list leaves it out' % (x['id'], x['city'], x['state']))
    return [(SLUG,) + page()]
