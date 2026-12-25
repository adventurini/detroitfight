# Checks every page: dashes, links, titles, FAQ data, copy overlap with detroitfight.com
import re,glob,os,json,html,sys,collections
S='/home/claude/ws/site/'; R='/home/claude/repo/'
def body(t,main=True):
    m=re.search(r'(?s)<main.*?</main>',t); b=m.group(0) if m and main else t
    b=re.sub(r'(?s)<(script|style|svg|noscript)[^>]*>.*?</\1>',' ',b); b=re.sub(r'<br ?/?>|</(p|li|h\d|td|th|tr|summary|div|caption|option|label|blockquote|button)>','\n',b)
    return html.unescape(re.sub(r'<[^>]+>','',b))
pages={}
for f in sorted(glob.glob(S+'**/*.html',recursive=True)):
    if '/build/' in f: continue
    pages['/'+os.path.relpath(f,S)[:-5].replace('index','')]=open(f,encoding='utf-8').read()
bad=0; T=collections.Counter(); DD=collections.Counter()
for p,t in pages.items():
    head=re.search(r'<title>(.*?)</title>',t)[1]; d=html.unescape(re.search(r'name="description" content="(.*?)"',t)[1]); T[head]+=1; DD[d]+=1
    vis=body(t,False)+'\n'+head+'\n'+d+'\n'+'\n'.join(re.findall(r'alt="([^"]*)"',t))
    for l in vis.split('\n'):
        x=re.sub(r'Jiu-Jitsu','',l); x=re.sub(r'\(?\d{3}\)?[- ]\d{3}-\d{4}','',x)
        if re.search(r'[-\u2010-\u2015]',x) and 'window' not in x: print('DASH',p,l.strip()[:110]); bad+=1
    for w in ('open mat','UFC','DFC ','$199','$599','5 to 14','kick boxing'):
        if w.lower() in vis.lower(): print('WORD',p,w); bad+=1
    if len(html.unescape(head))>62: print('title long',len(html.unescape(head)),p,head)
    if not 70<=len(d)<=155 and p!='/404': print('desc',len(d),p); bad+=1
    if len(re.findall(r'<h1',t))!=1: print('h1',p); bad+=1
    for u in re.findall(r'href="(/[^"#?]*)',t)+re.findall(r'src="(/[^"]*)"',t):
        if u.startswith('/images') or '.' in os.path.basename(u): ok=os.path.exists(S+u[1:])
        else: ok=u in pages or u=='/'
        if not ok: print('BROKEN',p,u); bad+=1
    for m in re.findall(r'/images/[\w-]+\.webp',t):
        if not os.path.exists(S+m[1:]): print('IMG',p,m); bad+=1
    for a in re.findall(r'href="(/[^"#?]*)#([\w-]+)"',t):
        if f'id="{a[1]}"' not in pages[a[0]]: print('ANCHOR',p,a); bad+=1
    ld=json.loads(re.search(r'(?s)ld\+json">(.*?)</script>',t)[1]); fq=[g for g in ld['@graph'] if g['@type']=='FAQPage']
    if fq:
        norm=lambda s:re.sub(r'\s+',' ',s).strip()
        vt=norm(body(t))
        for q in fq[0]['mainEntity']:
            if norm(q['name']) not in vt or norm(q['acceptedAnswer']['text']) not in vt: print('FAQ mismatch',p,q['name']); bad+=1
print('dup titles',[k for k,v in T.items() if v>1],'dup desc',[k for k,v in DD.items() if v>1])
# overlap: share of 6 word runs in the main text that also appear anywhere on detroitfight.com
tok=lambda s:re.findall(r"[a-z0-9']+",s.lower().replace('’',"'"))
old=set(); oldp={}
for f in glob.glob(R+'**/*.html',recursive=True):
    if '/pt/' in f: continue
    w=tok(body(open(f,encoding='utf-8').read())); g={tuple(w[i:i+6]) for i in range(len(w)-5)}; old|=g; oldp[os.path.relpath(f,R)]=g
tot=hit=0
for p,t in pages.items():
    if p in('/404',): continue
    b=body(t); b=re.sub(r'(?s)I consent to receive.*?opt out\.','',b)
    w=tok(b); g=[tuple(w[i:i+6]) for i in range(len(w)-5)]; h=sum(x in old for x in g); tot+=len(g); hit+=h
    best=max(((len(set(g)&v)/len(set(g)),k) for k,v in oldp.items()))
    print(f'{p:34} {len(w):5} words  overlap {100*h/len(g):4.1f}%  closest {best[1]} {100*best[0]:.1f}%')
print('ALL',round(100*hit/tot,1),'% | words',sum(len(tok(body(t))) for t in pages.values()),'| problems',bad)
