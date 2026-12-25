# Shared parts of every page: address, class times, head, header, footer, styles.
import json, html, re, os
HERE=os.path.dirname(os.path.abspath(__file__)); REF=HERE+'/ref/'
SITE='https://winterspringsjiujitsu.com'
MAIN='https://detroitfight.com'
NAME='Detroit Fight Company'
IMG=json.load(open(HERE+'/images.json'))
MAPS='https://www.google.com/maps/dir/?api=1&destination=Detroit+Fight+Company&destination_place_id=ChIJ-QiCsMdu54gRm_zyZoDN1Pg'
REVIEWS='https://www.google.com/maps/search/?api=1&query=Detroit+Fight+Company&query_place_id=ChIJ-QiCsMdu54gRm_zyZoDN1Pg'

# One list of class times. The home board, the schedule page and the program pages all read it.
WK=['Monday','Tuesday','Wednesday','Thursday','Friday']
T=[]
def add(days,time,name,kind): 
    for d in days: T.append((d,time,name,kind))
add(WK,'6:00 AM to 7:00 AM','Jiu-Jitsu','adult')
add(['Monday','Wednesday','Friday'],'11:30 AM to 12:30 PM','Jiu-Jitsu','adult')
add(['Tuesday','Thursday'],'4:30 PM to 5:15 PM','Youth Muay Thai','youthmt')
add(WK,'5:15 PM to 6:15 PM','Kids Jiu-Jitsu','kids')
add(WK,'6:30 PM to 8:00 PM','Jiu-Jitsu','adult')
add(WK,'6:45 PM to 7:45 PM','Muay Thai Fit','mt')
add(['Monday','Tuesday','Wednesday'],'8:00 PM to 9:00 PM','Muay Thai','mt')
add(['Saturday'],'10:00 AM to 11:00 AM','Kids Jiu-Jitsu','kids')
add(['Saturday'],'11:00 AM to 12:30 PM','Jiu-Jitsu','adult')
DAYS=WK+['Saturday']
def mins(t):
    h,m,ap=re.match(r'(\d+):(\d+) (AM|PM)',t).groups(); return (int(h)%12+(12 if ap=='PM' else 0))*60+int(m)
def day(d,kinds=None): return sorted([x for x in T if x[0]==d and (not kinds or x[3] in kinds)],key=lambda x:mins(x[1]))

ADULT=[('Early morning','Monday to Friday','6:00 AM to 7:00 AM'),('Midday','Monday, Wednesday and Friday','11:30 AM to 12:30 PM'),('Evening','Monday to Friday','6:30 PM to 8:00 PM'),('Weekend','Saturday','11:00 AM to 12:30 PM')]
KIDS=[('After school','Monday to Friday','5:15 PM to 6:15 PM'),('Weekend','Saturday','10:00 AM to 11:00 AM')]
MT=[('Muay Thai','Monday, Tuesday and Wednesday','8:00 PM to 9:00 PM'),('Muay Thai Fit','Monday to Friday','6:45 PM to 7:45 PM'),('Youth Muay Thai','Tuesday and Thursday','4:30 PM to 5:15 PM')]
def times(rows,cap):
    return f'<table class="times"><caption>{cap}</caption><thead class="vh"><tr><th scope="col">Class</th><th scope="col">Days</th><th scope="col">Time</th></tr></thead><tbody>'+''.join(f'<tr><th scope="row">{a}</th><td>{b}</td><td class="t">{c}</td></tr>' for a,b,c in rows)+'</tbody></table>'

def pic(n,alt,sizes='(min-width: 900px) 50vw, 100vw',cls='',eager=False):
    w,h,ws=IMG[n]; s=', '.join(f'/images/{n}-{x}.webp {x}w' for x in ws)
    mid=ws[min(1,len(ws)-1)]
    return f'<img class="{cls}" src="/images/{n}-{mid}.webp" srcset="{s}" sizes="{sizes}" width="{w}" height="{h}" alt="{html.escape(alt)}" '+('fetchpriority="high"' if eager else 'loading="lazy" decoding="async"')+'>'

CSS='''
@font-face{font-family:'Bebas Neue';font-style:normal;font-weight:400;font-display:swap;src:url('/fonts/bebas-neue-400.woff2') format('woff2')}
@font-face{font-family:'Barlow Condensed';font-style:normal;font-weight:400;font-display:swap;src:url('/fonts/barlow-condensed-400.woff2') format('woff2')}
@font-face{font-family:'Barlow Condensed';font-style:normal;font-weight:700;font-display:swap;src:url('/fonts/barlow-condensed-700.woff2') format('woff2')}
@font-face{font-family:'Bebas Fallback';src:local('Arial'),local('Liberation Sans'),local('Roboto');size-adjust:58.6%;ascent-override:153.6%;descent-override:51.2%;line-gap-override:0%}
@font-face{font-family:'Barlow Fallback';font-weight:400;src:local('Arial'),local('Liberation Sans'),local('Roboto');size-adjust:76.1%;ascent-override:131.4%;descent-override:26.3%;line-gap-override:0%}
@font-face{font-family:'Barlow Fallback';font-weight:700;src:local('Arial Bold'),local('Liberation Sans Bold'),local('Roboto Bold');size-adjust:75.7%;ascent-override:132.1%;descent-override:26.4%;line-gap-override:0%}
:root{--ink:#1A1A1A;--mat:#7D9B76;--matlight:#E6ECE4;--moss:#3E5939;--paper:#FFFFFF;--line:#D8D8D8;--head:'Bebas Neue','Bebas Fallback',sans-serif;--body:'Barlow Condensed','Barlow Fallback',sans-serif;--gut:clamp(18px,4vw,48px);--rim:clamp(12px,2.6vw,34px)}
*{box-sizing:border-box}
html{color-scheme:light;-webkit-text-size-adjust:100%;scroll-padding-top:90px}
body{margin:0;background:var(--paper);color:var(--ink);font:400 21px/1.5 var(--body)}
img{max-width:100%;height:auto;display:block}
h1,h2,h3{font-family:var(--head);font-weight:400;text-transform:uppercase;line-height:1;margin:0;text-wrap:balance}
h1{font-size:clamp(50px,8.2vw,104px);line-height:.94}
h2{font-size:clamp(36px,4.4vw,54px)}
h3{font-size:30px;margin:0 0 8px}
p{margin:0 0 18px;max-width:66ch}
a{color:var(--moss);text-decoration:underline;text-underline-offset:3px;text-decoration-thickness:1px}
a:hover{text-decoration-thickness:2px}
.nb{white-space:nowrap}
a:focus-visible,button:focus-visible,summary:focus-visible,input:focus-visible,select:focus-visible,textarea:focus-visible{outline:3px solid var(--mat);outline-offset:3px}
.vh{position:absolute;width:1px;height:1px;overflow:hidden;clip-path:inset(50%);white-space:nowrap}
.skip{position:absolute;left:-999px;top:0;background:#fff;padding:12px 18px;z-index:9}.skip:focus{left:8px;top:8px}
.btn{display:inline-block;background:var(--mat);color:var(--ink);font:700 21px/1 var(--body);padding:17px 26px;text-decoration:none;border:0;cursor:pointer}
.btn:hover{background:#8FAD88}
.btn.dark{background:var(--ink);color:#fff}.btn.dark:hover{background:#000}
.top{background:var(--ink);color:#fff;position:sticky;top:0;z-index:5}
.top .in{max-width:1320px;margin:0 auto;padding:10px var(--gut);display:flex;align-items:center;gap:26px;min-height:68px}
.logo{flex:none;display:block}.logo img{width:178px;height:auto}
.menu{display:flex;gap:24px;margin-left:auto;align-items:center;list-style:none;padding:0;margin-block:0}
.menu a{color:#fff;text-decoration:none;font-weight:700;font-size:19px;padding:8px 0}
.menu a:hover,.menu a[aria-current]{box-shadow:0 2px 0 var(--mat)}
.top .btn{padding:13px 18px;font-size:19px;white-space:nowrap}
.tog{display:none;background:none;border:1px solid #777;color:#fff;font:700 18px/1 var(--body);padding:13px 14px;cursor:pointer}
/* The hero is drawn like the mat it is taught on: a green edge around a black middle. */
.mat{background:var(--mat);padding:var(--rim)}
.mat .mid{background:var(--ink);color:#fff;display:grid;grid-template-columns:minmax(0,1fr);max-width:1320px;margin:0 auto}
.mat .say{padding:clamp(28px,5vw,72px) clamp(20px,4.6vw,68px)}
.mat .say p{font-size:clamp(21px,2vw,25px);line-height:1.42;color:#EDEDED;margin:22px 0 28px;max-width:46ch}
.mat .say a:not(.btn){color:#fff}
.mat .act{display:flex;flex-wrap:wrap;gap:14px 24px;align-items:center}
.mat .ph img{width:100%;height:100%;object-fit:cover;min-height:260px;max-height:640px}
.crumb{font-size:18px;color:#BDBDBD;margin:0 0 14px!important}.crumb a{color:#DDD!important}
@media(min-width:900px){.mat .mid.two{grid-template-columns:minmax(0,1.12fr) minmax(0,1fr)}.mat .say{align-self:center}.mat .two .ph{position:relative}.mat .two .ph img{position:absolute;inset:0;max-height:none}}
/* Class board, sitting on the green edge */
.board{max-width:1320px;margin:clamp(16px,2.4vw,30px) auto 0;color:var(--ink)}
.board .hd{display:flex;flex-wrap:wrap;gap:10px 22px;align-items:baseline;justify-content:space-between}
.board h2{font-size:34px}
.board .tabs{display:flex;flex-wrap:wrap;gap:6px}
.board .tabs button{background:none;border:2px solid var(--ink);color:var(--ink);font:700 18px/1 var(--body);padding:10px 13px;cursor:pointer;min-height:44px}
.board .tabs button[aria-pressed=true]{background:var(--ink);color:#fff}
.board .day h3{font-size:24px;margin:16px 0 4px}
.board.on .day{display:none}.board.on .day.show{display:block}.board.on .day h3{position:absolute;clip-path:inset(50%);width:1px;height:1px;overflow:hidden}
.board ol{list-style:none;margin:12px 0 0;padding:0;display:grid;grid-template-columns:repeat(auto-fit,minmax(190px,1fr));gap:0 26px}
.board li{border-top:2px solid var(--ink);padding:10px 0 12px;font-size:20px;line-height:1.25}
.board li b{display:block;font:400 30px/1 var(--head);margin-bottom:3px}
.board .note{font-size:18px;margin:8px 0 0;max-width:none}.board a{color:var(--ink)}
.sec{max-width:1320px;margin:0 auto;padding:clamp(44px,6vw,84px) var(--gut);display:grid;gap:20px}
.sec+.sec{padding-top:0}
.sec>.bd>:last-child{margin-bottom:0}
@media(min-width:900px){.sec{grid-template-columns:minmax(0,4fr) minmax(0,7fr);gap:56px}.sec>h2{position:sticky;top:100px;align-self:start}}
.tint{background:var(--matlight)}.tint+.sec{padding-top:clamp(44px,6vw,84px)}.sec+.tint{margin-top:0}
.duo{display:grid;gap:26px 44px}@media(min-width:720px){.duo{grid-template-columns:1fr 1fr}}
.duo p:last-child{margin:0}
ul.plain,ol.steps{margin:0 0 18px;padding:0;list-style:none}
ul.plain li{padding:11px 0;border-bottom:1px solid var(--line)}ul.plain li:first-child{border-top:1px solid var(--line)}
.tint ul.plain li{border-color:#C3CFBF}
ol.steps{counter-reset:s}ol.steps li{counter-increment:s;display:grid;grid-template-columns:52px 1fr;padding:14px 0;border-bottom:1px solid var(--line)}
ol.steps li::before{content:counter(s);font:400 44px/.9 var(--head);color:var(--moss)}
.times{width:100%;border-collapse:collapse;margin:0 0 20px}
.times caption{text-align:left;font-weight:700;padding:0 0 8px}
.times th,.times td{text-align:left;padding:12px 14px 12px 0;border-top:1px solid #B9C5B5;vertical-align:baseline;font-weight:400}
.times th{font-weight:700}.times .t{white-space:nowrap;font-variant-numeric:tabular-nums}
.sched th,.sched td{padding:9px 14px 9px 0}@media(max-width:560px){.sched{font-size:19px}.sched th,.sched td{padding-right:9px}}
@media(max-width:560px){.times:not(.sched) tr{display:grid;grid-template-columns:1fr auto;border-top:1px solid #B9C5B5;padding:10px 0}.times:not(.sched) th,.times:not(.sched) td{border:0;padding:0}.times:not(.sched) td:nth-child(2){grid-row:2;grid-column:1/3;font-size:19px}.times:not(.sched) .t{grid-row:1;grid-column:2}}
blockquote{margin:0;padding:18px 0;border-bottom:1px solid var(--line);font-size:25px;line-height:1.36;max-width:52ch}
blockquote:first-of-type{border-top:1px solid var(--line)}
.rv{margin:16px 0 0}
details{border-bottom:1px solid var(--line)}details:first-of-type{border-top:1px solid var(--line)}
summary{cursor:pointer;font-weight:700;font-size:23px;line-height:1.3;padding:16px 44px 16px 0;list-style:none;position:relative}
summary::-webkit-details-marker{display:none}
summary::after{content:'';position:absolute;right:8px;top:50%;width:16px;height:16px;transform:translateY(-50%);background:linear-gradient(var(--ink),var(--ink)) center/16px 2px no-repeat,linear-gradient(var(--ink),var(--ink)) center/2px 16px no-repeat}
details[open] summary::after{background:linear-gradient(var(--ink),var(--ink)) center/16px 2px no-repeat}
details p{padding:0 0 4px}
.who{display:grid;gap:18px 34px;padding:30px 0;border-top:1px solid var(--line)}.who:first-child{padding-top:0;border:0}.staff{grid-template-columns:minmax(0,1fr)!important}.staff .bd{max-width:920px}
@media(min-width:640px){.who{grid-template-columns:210px 1fr}}
.who img{width:210px;aspect-ratio:4/5;object-fit:cover}
.who .rl{font-weight:700;color:var(--moss);margin:0 0 10px}
.shot{margin:0}.shot img{width:100%}.shot figcaption{font-size:18px;color:#555;padding-top:8px}
.res{width:100%;border-collapse:collapse}.res caption{text-align:left;padding-bottom:10px}.res th,.res td{text-align:left;padding:10px 14px 10px 0;border-top:1px solid var(--line);vertical-align:top}.res thead th{border:0}
.res .Gold{font-weight:700}
.wrap{overflow-x:auto}
.close{background:var(--ink);color:#fff}.close .in{max-width:1320px;margin:0 auto;padding:clamp(40px,5vw,68px) var(--gut);display:flex;flex-wrap:wrap;gap:22px 40px;align-items:center;justify-content:space-between}
.close h2{max-width:17ch}.close p{margin:10px 0 0;color:#DDD}.close a:not(.btn){color:#fff}
footer{background:var(--ink);color:#DDD;border-top:1px solid #3A3A3A;font-size:19px}
footer .in{max-width:1320px;margin:0 auto;padding:44px var(--gut) 96px;display:grid;gap:30px;grid-template-columns:repeat(auto-fit,minmax(210px,1fr))}
footer a{color:#fff}footer h2{font-size:26px;color:#fff;margin-bottom:10px}footer ul{list-style:none;margin:0;padding:0}footer li{padding:3px 0}footer li a{display:inline-block;padding:3px 0}footer p{margin:0 0 10px}
.bar{display:none}
@media(max-width:1080px){.tog{display:block;margin-left:auto}.top .in{gap:12px}.menu{display:none;position:absolute;left:0;right:0;top:100%;background:var(--ink);flex-direction:column;align-items:stretch;gap:0;padding:6px var(--gut) 20px;border-top:1px solid #3A3A3A}.menu.open{display:flex}.menu a{display:block;padding:13px 0;border-bottom:1px solid #333;font-size:22px}.menu a:hover,.menu a[aria-current]{box-shadow:none;color:#B9D0B3}.top .btn{display:none}
.bar{display:block;position:fixed;left:0;right:0;bottom:0;z-index:4;padding:10px 12px calc(10px + env(safe-area-inset-bottom));background:var(--ink);border-top:1px solid #3A3A3A}.bar .btn{display:block;text-align:center}}
@media(prefers-reduced-motion:no-preference){html{scroll-behavior:smooth}}
'''
NAV=[('/adult-jiu-jitsu','Adults'),('/kids-jiu-jitsu','Kids'),('/muay-thai','Muay Thai'),('/coaches','Coaches'),('/schedule','Schedule'),('/find-us','Find us')]
FOOT=[('Jiu-Jitsu',[('/adult-jiu-jitsu','Adult Jiu-Jitsu'),('/gi-jiu-jitsu','Gi Jiu-Jitsu'),('/no-gi-jiu-jitsu','No Gi Jiu-Jitsu'),('/kids-jiu-jitsu','Kids Jiu-Jitsu'),('/first-class','Your first class'),('/self-defense','Self defense'),('/private-lessons','Private lessons')]),
('The academy',[('/coaches','Coaches'),('/competition-results','Competition results'),('/the-academy','Inside the academy'),('/muay-thai','Muay Thai'),('/schedule','Class schedule'),('/membership','Membership'),('/find-us','Find us')]),
('Good to know',[('/gi-or-no-gi','Gi or No Gi?'),('/jiu-jitsu-or-karate-for-kids','Jiu-Jitsu or karate for kids?'),('/step-up-scholarship','Step Up For Students'),(REVIEWS,'Google reviews'),(MAIN+'/','Boxing and MMA at detroitfight.com'),(MAIN+'/privacy-policy','Privacy policy'),(MAIN+'/terms','Terms')])]

BIZ={"@type":"SportsActivityLocation","@id":SITE+"/#business","name":NAME,"alternateName":"Detroit Fight Company Calasans Brazilian Jiu-Jitsu","legalName":"Detroit Fight LLC","url":SITE+"/","logo":SITE+"/images/DFC_Logo.png","image":[SITE+"/images/jiu-jitsu-class-winter-springs-1600.webp",SITE+"/images/jiu-jitsu-mat-room-1440.webp"],
"description":"Brazilian Jiu-Jitsu academy in Winter Springs, Florida. Gi and No Gi Jiu-Jitsu for adults, Kids Jiu-Jitsu for ages 5 and up, and Muay Thai. Head Coach and owner Sean Goolsby is an IBJJF Black Belt.",
"knowsAbout":["Brazilian Jiu-Jitsu","BJJ","Gi Jiu-Jitsu","No Gi Jiu-Jitsu","Kids Jiu-Jitsu","Muay Thai","Self defense"],
"telephone":"+14076966969","email":"sean@detroitfight.com","priceRange":"$$","address":{"@type":"PostalAddress","streetAddress":"1425 Tuskawilla Rd #209","addressLocality":"Winter Springs","addressRegion":"FL","postalCode":"32708","addressCountry":"US"},
"geo":{"@type":"GeoCoordinates","latitude":28.6453588,"longitude":-81.2648724},"hasMap":REVIEWS,
"openingHoursSpecification":[{"@type":"OpeningHoursSpecification","dayOfWeek":WK,"opens":"06:00","closes":"21:00"},{"@type":"OpeningHoursSpecification","dayOfWeek":"Saturday","opens":"10:00","closes":"12:30"}],
"areaServed":[{"@type":"City","name":c} for c in ["Winter Springs","Oviedo","Casselberry","Winter Park","Goldenrod","Fern Park","Longwood","Lake Mary"]],
"founder":{"@type":"Person","name":"Sean Goolsby"},
"sameAs":["https://detroitfight.com/","https://www.facebook.com/DFCwintersprings/","https://www.instagram.com/detroitfightco/","https://www.instagram.com/detroitfightcompany/","https://www.youtube.com/@detroitfightcompany","https://www.tiktok.com/@detroit.fight.co"]}

TRACK='''<script>
// Analytics and ad tags load only on the live address, never on a preview.
window.dataLayer=window.dataLayer||[];function gtag(){dataLayer.push(arguments);}
(function(){
if(!/(^|\\.)winterspringsjiujitsu\\.com$/.test(location.hostname))return;
gtag('js',new Date());gtag('config','G-N7DTZ9Q3KD');gtag('config','AW-18500089527');
function g(){var s=document.createElement('script');s.async=true;s.src='https://www.googletagmanager.com/gtag/js?id=G-N7DTZ9Q3KD';document.head.appendChild(s);}
!function(f,b,e,v,n,t,s){if(f.fbq)return;n=f.fbq=function(){n.callMethod?n.callMethod.apply(n,arguments):n.queue.push(arguments)};if(!f._fbq)f._fbq=n;n.push=n;n.loaded=!0;n.version='2.0';n.queue=[];s=function(){t=b.createElement(e);t.async=!0;t.src=v;b.head.appendChild(t)};b.readyState==='complete'?s():f.addEventListener('load',s)}(window,document,'script','https://connect.facebook.net/en_US/fbevents.js');
fbq('init','1510598542567332');fbq('track','PageView');
if(/[?&](gclid|gbraid|wbraid)=/.test(location.search)||document.readyState==='complete')g();else addEventListener('load',g);
})();
</script>'''
def lead_scripts():
    t=open(REF+'free-trial.html',encoding='utf-8').read()
    a=re.search(r'(?s)<script>\n// Lead source: note once.*?</script>',t).group(0)
    b=re.search(r'(?s)<script>\n// Ad click ids:.*?</script>',t).group(0)
    # Landing page carries this site's address, so a lead shows which site it came from.
    a=a.replace('landing_page:location.pathname',"landing_page:'winterspringsjiujitsu.com'+location.pathname")
    assert "winterspringsjiujitsu.com'" in a
    return a+'\n'+b
UI='''<script>
(function(){var b=document.querySelector('.tog'),m=document.getElementById('menu');
if(b)b.addEventListener('click',function(){var o=m.classList.toggle('open');b.setAttribute('aria-expanded',o);b.textContent=o?'Close':'Menu';});
document.addEventListener('keydown',function(e){if(e.key==='Escape'&&m.classList.contains('open')){b.click();b.focus();}});
// Class board: open on today's classes, Eastern time.
var bd=document.querySelector('.board');if(bd){var t=bd.querySelectorAll('.tabs button'),d=bd.querySelectorAll('.day');
function show(n){d.forEach(function(x){x.classList.toggle('show',x.dataset.day===n)});t.forEach(function(x){x.setAttribute('aria-pressed',x.dataset.day===n)});}
t.forEach(function(x){x.addEventListener('click',function(){show(x.dataset.day)})});
var now=new Intl.DateTimeFormat('en-US',{timeZone:'America/New_York',weekday:'long'}).format(new Date());
bd.querySelector('.tabs').hidden=false;bd.classList.add('on');show(now==='Sunday'?'Monday':now);}
document.addEventListener('click',function(e){var a=e.target.closest('a');if(!a||typeof gtag!=='function')return;var h=a.getAttribute('href')||'';
if(h.indexOf('tel:')===0)gtag('event','click_call',{link_location:location.pathname});else if(h.indexOf('sms:')===0)gtag('event','click_text',{link_location:location.pathname});});
})();
</script>'''
def strip(s): return html.unescape(re.sub(r'\s+',' ',re.sub(r'<[^>]+>','',s))).strip()
def faq(qs,title='Questions people ask'):
    return f'<section class="sec"><h2>{title}</h2><div class="bd">'+''.join(f'<details><summary>{q}</summary><p>{a}</p></details>' for q,a in qs)+'</div></section>'
def sec(h,b,tint=False,id=''):
    s=f'<section class="sec"{f" id={chr(34)}{id}{chr(34)}" if id else ""}><h2>{h}</h2><div class="bd">{b}</div></section>'
    return f'<div class="tint">{s}</div>' if tint else s
def reviews(qs,h='What members say on Google'):
    return sec(h,''.join(f'<blockquote>{q}</blockquote>' for q in qs)+f'<p class="rv"><a href="{REVIEWS}">Read every review on Google</a></p>')
def board():
    o='<section class="board" aria-labelledby="bh"><div class="hd"><h2 id="bh">Class times</h2><div class="tabs" hidden>'+''.join(f'<button type="button" data-day="{d}" aria-pressed="false">{d[:3]}</button>' for d in DAYS)+'</div></div>'
    for d in DAYS:
        o+=f'<div class="day" data-day="{d}"><h3>{d}</h3><ol>'+''.join(f'<li><b>{t}</b>{n}</li>' for _,t,n,_k in day(d))+'</ol></div>'
    return o+'<p class="note">Kids classes start at age 5. Holiday closures are posted on the <a href="/schedule">schedule page</a>.</p></section>'
def closing(h='Your first class is free',p='Pick a time online and we confirm it by text. Loaner gear is ready when you arrive.',q=''):
    return f'<section class="close"><div class="in"><div><h2>{h}</h2><p>{p}</p></div><a class="btn" href="/free-class{q}">Book a free class</a></div></section>'

def page(p):
    path=p['path']; url=SITE+('/' if path=='/' else path)
    graph=[BIZ]
    if path!='/':
        crumbs=[("Home",SITE+"/")]+([(p['parent'][1],SITE+p['parent'][0])] if p.get('parent') else [])+[(p['crumb'],url)]
        graph.append({"@type":"BreadcrumbList","itemListElement":[{"@type":"ListItem","position":i+1,"name":n,"item":u} for i,(n,u) in enumerate(crumbs)]})
    else: graph.append({"@type":"WebSite","@id":SITE+"/#website","url":SITE+"/","name":"Detroit Fight Company, Jiu-Jitsu in Winter Springs","publisher":{"@id":SITE+"/#business"},"inLanguage":"en-US"})
    if p.get('service'): graph.append({"@type":"Service","name":p['service'][0],"serviceType":p['service'][0],"description":p['service'][1],"provider":{"@id":SITE+"/#business"},"areaServed":{"@type":"City","name":"Winter Springs"},"url":url})
    if p.get('faq'): graph.append({"@type":"FAQPage","mainEntity":[{"@type":"Question","name":strip(q),"acceptedAnswer":{"@type":"Answer","text":strip(a)}} for q,a in p['faq']]})
    graph+=p.get('ld',[])
    crumb='' if path=='/' else '<p class="crumb"><a href="/">Home</a> / '+(f'<a href="{p["parent"][0]}">{p["parent"][1]}</a> / ' if p.get('parent') else '')+p['crumb']+'</p>'
    ph=f'<div class="ph">{pic(p["photo"][0],p["photo"][1],"(min-width: 900px) 48vw, 96vw",eager=True)}</div>' if p.get('photo') else ''
    act=p.get('act','<a class="btn" href="/free-class'+p.get('q','')+'">Book a free class</a> <a href="/schedule">See class times</a>')
    hero=f'<div class="mat"><div class="mid{" two" if ph else ""}"><div class="say">{crumb}<h1>{p["h1"]}</h1><p>{p["lead"]}</p><div class="act">{act}</div></div>{ph}</div>{p.get("board","")}</div>'
    body=hero+p['body']+(faq(p['faq'],p.get('faqh','Questions people ask')) if p.get('faq') else '')+('' if p.get('noclose') else closing(q=p.get('q','')))
    nav=''.join(f'<li><a href="{u}"{" aria-current=page" if u==path else ""}>{n}</a></li>' for u,n in NAV)
    foot=''.join(f'<nav aria-label="{h}"><h2>{h}</h2><ul>'+''.join(f'<li><a href="{u}">{n}</a></li>' for u,n in ls)+'</ul></nav>' for h,ls in FOOT)
    robots='noindex, follow' if p.get('noindex') else 'index, follow, max-image-preview:large'
    pre=''
    if p.get('photo'):
        w,h,ws=IMG[p['photo'][0]]; pre='<link rel="preload" as="image" type="image/webp" imagesrcset="'+', '.join(f'/images/{p["photo"][0]}-{x}.webp {x}w' for x in ws)+'" imagesizes="(min-width: 900px) 48vw, 96vw">'
    # Keep the word whole on every screen: it never breaks at its hyphen in a heading.
    body=re.sub(r'(?s)<(h1|h2|h3|summary|td|li|caption)([^>]*)>(.*?)</\1>',lambda m:f'<{m[1]}{m[2]}>'+re.sub(r'(?<![\w/-])Jiu-Jitsu',r'<span class="nb">Jiu-Jitsu</span>',m[3])+f'</{m[1]}>',body)
    return f'''<!DOCTYPE html>
<html lang="en">
<head>
<meta charset="UTF-8">
<meta name="viewport" content="width=device-width, initial-scale=1">
<title>{p["title"]}</title>
<meta name="description" content="{html.escape(p["desc"])}">
<meta name="robots" content="{robots}">
{"" if p.get("noindex") else f'<link rel="canonical" href="{url}">'}
<meta property="og:type" content="website"><meta property="og:url" content="{url}"><meta property="og:site_name" content="{NAME}"><meta property="og:locale" content="en_US">
<meta property="og:title" content="{p["title"]}"><meta property="og:description" content="{html.escape(p["desc"])}"><meta property="og:image" content="{SITE}/images/og-jiu-jitsu.jpg"><meta property="og:image:width" content="1200"><meta property="og:image:height" content="630"><meta property="og:image:alt" content="Jiu-Jitsu class at Detroit Fight Company in Winter Springs">
<meta name="twitter:card" content="summary_large_image">
<link rel="icon" href="/favicon/favicon.ico" sizes="any"><link rel="icon" type="image/png" sizes="96x96" href="/favicon/favicon-96x96.png"><link rel="apple-touch-icon" href="/favicon/apple-touch-icon.png"><link rel="manifest" href="/site.webmanifest"><meta name="theme-color" content="#1A1A1A">
<link rel="preload" href="/fonts/bebas-neue-400.woff2" as="font" type="font/woff2" crossorigin><link rel="preload" href="/fonts/barlow-condensed-400.woff2" as="font" type="font/woff2" crossorigin>
{pre}
<style>{CSS}{p.get("css","")}</style>
{TRACK}
{lead_scripts()}
<script type="application/ld+json">{json.dumps({"@context":"https://schema.org","@graph":graph},ensure_ascii=False,separators=(",",":"))}</script>
</head>
<body>
<a class="skip" href="#main">Skip to content</a>
<header class="top"><div class="in"><a class="logo" href="/"><img src="/images/DFC_Logo-480.webp" width="480" height="99" alt="Detroit Fight Company, home"></a><button class="tog" type="button" aria-expanded="false" aria-controls="menu">Menu</button><ul class="menu" id="menu">{nav}</ul><a class="btn" href="/free-class{p.get("q","")}">Book a free class</a></div></header>
<main id="main">{body}</main>
<footer><div class="in"><div><h2>{NAME}</h2><p>Calasans Brazilian Jiu-Jitsu<br>1425 Tuskawilla Rd #209<br>Winter Springs, FL 32708<br><a href="{MAPS}">Get directions</a></p><p>Call <a href="tel:4076966969">407-696-6969</a><br>Text <a href="sms:3213862182">321-386-2182</a></p><p>Monday to Friday, 6:00 AM to 9:00 PM<br>Saturday, 10:00 AM to 12:30 PM<br>Sunday, closed</p><p>&copy; 2027 Detroit Fight Company</p></div>{foot}</div></footer>
{"" if p.get("noclose") else f'<div class="bar"><a class="btn" href="/free-class{p.get("q","")}">Book a free class</a></div>'}
{UI}{p.get("js","")}
</body>
</html>
'''
