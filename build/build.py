import re,sys,os,json,shutil
sys.path.insert(0,os.path.dirname(os.path.abspath(__file__)))
from chrome import *
import pages1,pages2
from pages1 import P,SEAN,L,CALL
OUT=os.path.dirname(HERE)+'/'
# ---------- Trial form: same fields, calendars and webhook as detroitfight.com/free-trial
ft=open(REF+'free-trial.html',encoding='utf-8').read()
form=re.search(r'(?s)<form id="dfc-booking-form".*?</form>',ft).group(0)
for v in ('boxing','mma','youth_boxing','homeschool'):
    form,n=re.subn(r'\s*<option value="'+v+r'".*?</option>','',form); assert n==1,v
form=form.replace('Select a program','Choose a class').replace('Jiu-Jitsu (Gi)</option>','Jiu-Jitsu, Gi</option>').replace('Jiu-Jitsu (No Gi)</option>','Jiu-Jitsu, No Gi</option>').replace('Class Interest *','Class *')
form=form.replace('href="/privacy-policy"',f'href="{MAIN}/privacy-policy"').replace('href="/terms"',f'href="{MAIN}/terms"')
form=form.replace('Pick a class time and you are booked on the spot. Not sure which time? Choose "None of these work" and we text you to set one.','Your time is held as soon as you send this. If none of the times fit, choose the last option and we text you.')
form=form.replace('data-adult="bjj_gi"','data-adult="bjj_gi"')
js=re.search(r'(?s)(// Reads the ad click ids saved.*?)\n// ===== Sticky book bar',ft).group(1)
def rep(a,b,n=1):
    global js
    assert js.count(a)==n,(js.count(a),a); js=js.replace(a,b)
rep("source: 'detroitfight.com',","source: 'winterspringsjiujitsu.com',")
rep("source_page: val('source_page') || 'direct',","source_page: 'winterspringsjiujitsu.com ' + (val('source_page') || 'direct'),")
rep("sourcePage: window.location.pathname,","sourcePage: 'winterspringsjiujitsu.com' + window.location.pathname,")
rep("landing_page: window.location.pathname }","landing_page: 'winterspringsjiujitsu.com' + window.location.pathname }")
# A preview address never sends a real lead unless ?live=1 is in the address.
rep("  const payload = buildPayload(form);\n","  const payload = buildPayload(form);\n  if (!/(^|\\.)winterspringsjiujitsu\\.com$/.test(location.hostname) && !/[?&]live=1/.test(location.search)) {\n    console.log('preview payload', payload);\n    if (submitBtn) { submitBtn.disabled = false; submitBtn.textContent = originalBtnText; }\n    alert('Preview only. Nothing was sent.');\n    return;\n  }\n")
# The former agency account is never used from this site, so its test switch is removed.
import re as _re
_i=js.index("    // Test mode: ?ghl=new"); _j=js.index("    const res = await fetch(dfcHookParam === 'old'")
js=js[:_i]+"    // Test mode: ?ghl=new posts this one submission there too and skips the lead and conversion events.\n    const dfcTestHook = new URLSearchParams(window.location.search).get('ghl') === 'new';\n"+js[_j:]
js,_n=_re.subn(r"await fetch\(dfcHookParam === 'old'\s*\? '[^']*'\s*: ('[^']*'), \{",r"await fetch(\1, {",js); assert _n==1
js=js.replace(" && dfcHookParam !== 'old'",""); assert 'dfcHookParam' not in js and '5UfUHR9' not in js, [js[m.start()-80:m.start()+80] for m in _re.finditer('dfcHookParam|5UfUHR9',js)]
form_css='''
.fm{background:var(--ink);color:#fff}.fm .in{max-width:900px;margin:0;padding:clamp(28px,4vw,48px) clamp(20px,4.6vw,68px) clamp(30px,5vw,60px)}
.fm h2{font-size:clamp(38px,5vw,56px)}.fm a{color:#B9D0B3}
.dfc-row{display:grid;gap:0 18px}@media(min-width:620px){.dfc-row{grid-template-columns:1fr 1fr}}
.dfc-field{margin:0 0 18px}.dfc-label{display:block;font-weight:700;margin:0 0 6px}
.dfc-input{width:100%;min-height:54px;padding:12px 14px;font:400 21px/1.3 var(--body);color:var(--ink);background:#fff;border:2px solid #fff;border-radius:0}
.dfc-textarea{min-height:110px}.dfc-notice,.form-policy-links{font-size:18px;color:#CFCFCF;margin:8px 0 0}
.dfc-more{margin:4px 0 18px;border-color:#4A4A4A!important}.dfc-more summary{font-size:21px}.dfc-more summary::after{filter:invert(1)}
.sms-consent{margin:0 0 22px}.consent-label{display:grid;grid-template-columns:26px 1fr;gap:12px;font-size:17px;line-height:1.4;color:#DDD;margin:0 0 12px}.consent-label input{width:24px;height:24px;margin:0;accent-color:var(--mat)}
.dfc-btn{width:100%;background:var(--mat);color:var(--ink);border:0;font:700 24px/1 var(--body);padding:20px;cursor:pointer}.dfc-btn:hover{background:#8FAD88}.dfc-btn:disabled{opacity:.6}
.dfc-divider{border:0;border-top:1px solid #4A4A4A;margin:24px 0}.dfc-sub{font-size:25px;color:#fff;margin:12px auto 0}.dfc-sub[hidden],[hidden]{display:none!important}
.mat.sm{padding-bottom:0}.mat.sm .say{padding-bottom:0}.mat.sm .say p{margin-bottom:0}.fmw{background:var(--mat);padding:0 var(--rim) var(--rim)}.fmw .fm{max-width:1320px;margin:0 auto}
'''
fq=[('Do I need to pay or give a card?','No. The first class is free and we do not ask for a card.'),('What if I need to change the time?',f'Reply to the text we send you, or {CALL}.'),('What should I wear?',f'A fitted shirt and shorts without pockets or zippers. {L("/first-class","The first class guide")} covers the rest.')]
fc=dict(path='/free-class',crumb='Book a free class',title='Book a Free Jiu-Jitsu Class in Winter Springs, FL',
desc='Pick a time and book a free Jiu-Jitsu, Kids Jiu-Jitsu or Muay Thai class at Detroit Fight Company in Winter Springs, FL. No card needed.',
h1='Book your free class',lead='Choose a class and a time. We confirm by text. No card, and nothing to buy.',act='',noclose=True,css=form_css,
body=f'<div class="fmw"><section class="fm" id="dfc-booking-root" aria-label="Free class form"><div class="in" id="dfc-form-wrap">{form}</div></section></div>'
+sec('Where to go','<p>Detroit Fight Company, 1425 Tuskawilla Rd #209, Winter Springs, FL 32708, in the Promenade at Tuskawilla. Free parking in front. <a href="'+MAPS+'">Get directions</a>.</p><p>Rather talk to a person? Call <a href="tel:4076966969">407-696-6969</a> or text <a href="sms:3213862182">321-386-2182</a>.</p>'),
faqh='Before you send it',faq=fq,js='<script>\n'+js+'\n</script>')
P.append(fc)
P.append(dict(path='/404',crumb='Page not found',title='Page not found | Detroit Fight Company',desc='That page is not here.',h1='That page is not here',lead='The address may be old or mistyped. These will get you back on the mat.',noindex=True,noclose=True,
act='<a class="btn" href="/">Go to the home page</a> <a href="/schedule">Class schedule</a> <a href="/free-class">Book a free class</a>',body=''))
for p in P:
    h=page(p)
    if p['path']=='/free-class': h=h.replace('<div class="mat"><div class="mid">','<div class="mat sm"><div class="mid">',1)
    f=OUT+('index.html' if p['path']=='/' else p['path'][1:]+'.html'); open(f,'w',encoding='utf-8').write(h)
idx=[p for p in P if not p.get('noindex')]
import datetime
D='2027-01-11'
open(OUT+'sitemap.xml','w').write('<?xml version="1.0" encoding="UTF-8"?>\n<urlset xmlns="http://www.sitemaps.org/schemas/sitemap/0.9">\n'+''.join(f'  <url><loc>{SITE}{p["path"]}</loc><lastmod>{D}</lastmod></url>\n' for p in idx)+'</urlset>\n')
open(OUT+'robots.txt','w').write('User-agent: *\nAllow: /\n\n'+''.join(f'User-agent: {b}\nAllow: /\n\n' for b in ['GPTBot','OAI-SearchBot','ChatGPT-User','ClaudeBot','PerplexityBot','Google-Extended'])+f'Sitemap: {SITE}/sitemap.xml\n')
t=lambda rows:'\n'.join(f'- {a}: {b}, {c}' for a,b,c in rows)
open(OUT+'llms.txt','w').write(f'''# Detroit Fight Company, Jiu-Jitsu in Winter Springs, FL

> Brazilian Jiu-Jitsu academy at 1425 Tuskawilla Rd #209, Winter Springs, FL 32708. Head Coach and owner Sean Goolsby is an IBJJF Black Belt and 2026 Pan American Champion. The first class is free.

This is the Jiu-Jitsu site of Detroit Fight Company. The full site, with boxing and MMA, is https://detroitfight.com. It is one business at one address. It is not in Detroit, Michigan.

Call 407-696-6969. Text 321-386-2182. Email sean@detroitfight.com.

## Adult Jiu-Jitsu, ages 15 and older, Gi and No Gi
{t(ADULT)}

## Kids Jiu-Jitsu, ages 5 and up
{t(KIDS)}

## Muay Thai
{t(MT)}

## Pages
'''+''.join(f'- [{strip(p["h1"])}]({SITE}{p["path"]}): {p["desc"]}\n' for p in idx))
json.dump({"name":NAME,"short_name":NAME,"description":"Jiu-Jitsu in Winter Springs, FL","start_url":"/","display":"browser","background_color":"#1A1A1A","theme_color":"#1A1A1A","icons":[{"src":"/favicon/web-app-manifest-192x192.png","sizes":"192x192","type":"image/png"},{"src":"/favicon/web-app-manifest-512x512.png","sizes":"512x512","type":"image/png"}]},open(OUT+'site.webmanifest','w'),indent=1)
# ---------- Hosting: same security headers and short links as the main site
v=json.load(open(REF+'vercel.json')); keep={r['source']:r for r in v['redirects'] if r['source'] in('/review','/directions','/waiver','/join')}
assert len(keep)==4
red=[{"source":"/:path*","has":[{"type":"host","value":"www.winterspringsjiujitsu.com"}],"destination":SITE+"/:path*","statusCode":301}]+list(keep.values())+[{"source":"/index.html","destination":"/","permanent":True},{"source":"/free-trial","destination":"/free-class","permanent":True},{"source":"/privacy-policy","destination":MAIN+"/privacy-policy","permanent":False},{"source":"/terms","destination":MAIN+"/terms","permanent":False}]
hd=v['headers']+[{"source":"/images/(.*)","headers":[{"key":"Cache-Control","value":"public, max-age=2592000"}]}]
# Before launch (Monday, January 4, 2027) the real address sends visitors to the current site. Set HOLD=False and rebuild to launch.
HOLD=True
if HOLD: red=red[:1]+[{"source":"/((?!site\\.webmanifest$).*)","has":[{"type":"host","value":"winterspringsjiujitsu.com"}],"destination":"https://detroitfight.com/jiu-jitsu","permanent":False}]+red[1:]
json.dump({"cleanUrls":True,"trailingSlash":False,"redirects":red,"headers":hd},open(OUT+'vercel.json','w'),indent=2)
# ---------- Booking endpoint
a=open(REF+'book.js').read()
def ra(x,y):
    global a
    assert a.count(x)==1,x; a=a.replace(x,y)
ra("(^|\\.)detroitfight\\.com$|","(^|\\.)winterspringsjiujitsu\\.com$|")
ra("  '7jCUOLzJdGiD8ypboyLa': 'Boxing',\n",""); ra("  'fpCtXoskFspF3ZTe4F7L': 'MMA',\n",""); ra("  'ghqmRB4Z37K77RF6NSIk': 'Kids Jiu-Jitsu',\n  'OL0zzRflcDkRORFbjFiP': 'Youth Boxing'\n","  'ghqmRB4Z37K77RF6NSIk': 'Kids Jiu-Jitsu'\n")
ra("source: 'detroitfight.com trial booking'","source: 'winterspringsjiujitsu.com trial booking'")
ra("Only the six class calendars","Only the three class calendars on this site"); ra("Called by the trial forms on free-trial.html and go/jiu-jitsu.html","Called by the form on free-class.html")
os.makedirs(OUT+'api',exist_ok=True); open(OUT+'api/book.js','w').write(a)
print(len(P),'pages')
