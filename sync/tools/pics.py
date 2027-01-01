#!/usr/bin/env python3
"""Makes the photos in sync/assets/images/pics. It is a record of where each one came from, and is not part of the build.

Put the originals beside it, then run it from that folder:
  shoot/      Dropbox, Photos, Google Jiu-Jitsu Uploads (the July 2026 shoot)
  vid/pick/   stills: tr + second from "Training Reel revision .mp4", rl + second from "2026_Competitors_Reel_Dec24.mov"
Each photo is cropped so that no text from the video and no gym logo shows, and the shadows are opened a little.
Nothing about a person is changed. The small gym label on two plain adult shirts is covered with the cloth beside it.
"""
import os, numpy as np, cv2
from PIL import Image, ImageOps
OUT=os.path.join(os.path.dirname(os.path.abspath(__file__)),'..','assets','images','pics'); os.makedirs(OUT,exist_ok=True)
S='shoot/DFC-JiuJitsu-%s.jpg'; V='vid/pick/%s.png'
# name: source, crop box, lift of the shadows, small marks to clear (full size boxes)
P={'roll-01':(V%'tr229',(0,700,1080,1860),.10,[]),
'class-watch-01':(V%'tr38',(0,600,1080,1450),.10,[]),
'beginners-drill-01':(V%'tr275',(0,600,1080,1500),.06,[(742,790,830,850)]),
'control-01':(V%'tr76',(0,650,1080,1660),.22,[]),
'standing-01':(V%'tr209',(0,640,1080,1660),.18,[]),
'no-gi-01':(S%'46',(0,690,1365,1760),.22,[]),
'class-listening-01':(S%'40',(930,170,2048,1120),.10,[]),
'sean-portrait-01':(S%'49',(0,60,1365,1000),.16,[]),
'kids-class-01':(S%'22',(70,90,1990,1230),.24,[]),
'team-medals-01':(V%'rl76',(0,455,1080,1185),.05,[(552,652,648,692)]),
'champion-belt-01':(V%'rl1',(0,215,1080,1115),0,[]),
'pan-podium-01':(V%'rl57',(0,290,1080,1185),.03,[]),
'orlando-gold-01':(V%'rl32',(60,300,1080,1085),.05,[]),
'hand-raised-01':(V%'rl73',(0,420,1080,1185),.12,[]),
'coach-medal-01':(V%'rl74',(0,190,1080,1185),.05,[(655,570,765,610)]),
'youth-match-01':(V%'rl67',(0,330,1080,1185),.03,[])}
def lift(a,k):
    if not k: return a
    x=a/255.; l=x.mean(axis=2,keepdims=True); g=x**(1-k*1.35)                    # opens the shadows
    y=x*(l**1.2)+g*(1-l**1.2); return np.clip(y*255,0,255)
for n,(f,box,k,marks) in P.items():
    im=ImageOps.exif_transpose(Image.open(f)).convert('RGB'); a=np.array(im)
    if marks:
        m=np.zeros(a.shape[:2],np.uint8)
        for x0,y0,x1,y1 in marks:
            q=a[y0:y1,x0:x1].mean(axis=2); m[y0:y1,x0:x1]=cv2.dilate((q>np.percentile(q,35)+9).astype(np.uint8)*255,np.ones((5,5),np.uint8))
        a=cv2.inpaint(a,m,5,cv2.INPAINT_TELEA)
    if n=='team-medals-01':
        x0,y0,x1,y1=735,728,786,751; w=x1-x0; q=a[y0+24:y1+24,x0:x1].astype(np.float32); e=np.zeros((y1-y0,w),np.float32); e[3:-3,2:-3]=1
        e=cv2.GaussianBlur(e,(5,5),0)[...,None]; a=a.copy(); a[y0:y1,x0:x1]=(a[y0:y1,x0:x1]*(1-e)+q*e).astype(np.uint8)
    a=lift(a.astype(np.float32),k).astype(np.uint8); im=Image.fromarray(a).crop(box)
    if im.width>1600: im=im.resize((1600,round(im.height*1600/im.width)),Image.LANCZOS)
    im.save(f'{OUT}/{n}.jpg',quality=86,optimize=True,progressive=True)
    for w in (480,720,960,1440):
        if w<im.width: im.resize((w,round(im.height*w/im.width)),Image.LANCZOS).save(f'{OUT}/{n}-{w}.webp','WEBP',quality=76,method=6)
    im.save(f'{OUT}/{n}-{im.width}.webp','WEBP',quality=76,method=6) if im.width<1440 else None
