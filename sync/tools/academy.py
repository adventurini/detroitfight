#!/usr/bin/env python3
"""One time helper, not part of the build: the photos of the academy (sync/assets/images/pics/academy-*).

Owner, January 1, 2027: the photos of the gym "are terrible. It's ok if we use photos that have a Detroit Fight Company logo
on them. Or even better, swap out the DFC logo for the Calasans one digitally". These are whole frames of the July 2026
shoot. The gym's painted logo is taken off the wall pads, the front desk and the lobby column, and the crest is set on the
same surface in its perspective. In four photos (39, 38, 29, 11) a person stood in front of a logo, so that one is gone and
the crest sits on the free wall beside it. People and their clothes are not changed. Small clean ups: two phones and a rag
on the edge of the pads, wet footprints on the mat. Nothing was generated.

Put beside it, then run it from that folder:
  mid/1.jpg 5 11 12 22 29 38 39 40   the originals of Dropbox, Photos, turned upright, longest side 2400 pixels
  crest.png                          rsvg-convert -w 2400 calasans-brazilian-jiu-jitsu-logo.svg
Needs Pillow, numpy and OpenCV. Writes to the folder out."""
import numpy as np, cv2
from PIL import Image
import os
A=5.204                                                     # width / height of the logo's frame
CREST=np.array(Image.open('crest.png').convert('RGBA'))[...,3].astype(np.float32)/255; CA=CREST.shape[1]/CREST.shape[0]
W=1000.; H=W/A
RNG=np.random.default_rng(5)
def nblur(x,m,s):
    k=(0,0); return cv2.GaussianBlur(x*m,k,s)/np.maximum(cv2.GaussianBlur(m,k,s),1e-4)
def skin(f): 
    l=f.mean(2); return ((f[...,2]-f[...,0]>24)&(f[...,2]>=f[...,1])&(l>45)).astype(np.uint8)
class Photo:
    def __init__(s,n): s.n=n; s.f=cv2.imread(f'mid/{n}.jpg').astype(np.float32); s.h,s.w=s.f.shape[:2]
    def people(s,sk,l,thr,P):
        f=s.f; sat=f.max(2)-f.min(2); raw=sk.copy(); sk=cv2.morphologyEx(sk,cv2.MORPH_CLOSE,np.ones((9,9),np.uint8))
        b=((l>thr)&(sat<34)&(raw==0)&(P>0)).astype(np.uint8); k,lab,st,_=cv2.connectedComponentsWithStats(b,connectivity=8); big=st[:,4]>40; big[0]=False
        sk[big[lab]]=0; return sk                            # a letter that touches an arm is a letter, a highlight inside the arm is the arm
    def clear(s,poly,thr,grow=4,guard=True,shift=None,keep=None,quad=None,sig=40,okthr=None,specks=True,noise=None):
        """paint removed inside poly: pixels brighter than thr (over the local wall) become wall. Texture comes from the wall itself, moved along the pads."""
        f=s.f; P=np.zeros((s.h,s.w),np.uint8); cv2.fillPoly(P,[np.array(poly,np.int32)],1)
        l=f.mean(2); sk=skin(f) if guard else np.zeros_like(P)
        if guard: sk=cv2.morphologyEx(sk,cv2.MORPH_OPEN,np.ones((3,3),np.uint8)); sk=s.people(sk,l,thr,P)
        if keep is not None: cv2.fillPoly(sk,[np.array(k,np.int32) for k in keep],1)
        m=((l>thr)&(P>0)&(sk==0)).astype(np.uint8); m=cv2.dilate(m,cv2.getStructuringElement(cv2.MORPH_ELLIPSE,(2*grow+1,)*2)); m[(sk>0)]=0; m[P==0]=0
        ys,xs=np.where(P>0); pad=int(sig*4); y0,y1,x0,x1=max(ys.min()-pad,0),min(ys.max()+pad,s.h),max(xs.min()-pad,0),min(xs.max()+pad,s.w); sl=np.s_[y0:y1,x0:x1]
        g=f[sl]; mm=m[sl]; okthr=okthr or thr*1.5; sat=g.max(2)-g.min(2); ssat=cv2.GaussianBlur(sat,(0,0),2); far=cv2.dilate(skin(f)[sl] if guard else sk[sl],np.ones((15,15),np.uint8)); ok=((g.mean(2)<okthr)&(mm==0)&(far==0)&(ssat<16+.12*g.mean(2))).astype(np.float32)
        lf=np.dstack([nblur(g[...,c],ok,sig) for c in range(3)])
        if shift:                                            # seams and grain of the pad above or below, slid along the seam direction
            out=None
            for sh in shift:
                M=np.float32([[1,0,sh[0]],[0,1,sh[1]]]) if len(sh)==2 else np.float32([[1+sh[2],0,sh[0]],[0,1,sh[1]]]); src=cv2.warpAffine(f,M,(s.w,s.h),flags=cv2.INTER_LINEAR,borderMode=cv2.BORDER_REFLECT)[sl]; sok=cv2.warpAffine(((f.mean(2)<okthr)&(m==0)&(cv2.dilate(sk,np.ones((13,13),np.uint8))==0)).astype(np.float32),M,(s.w,s.h))[sl]
                slf=np.dstack([nblur(src[...,c],(sok>.99).astype(np.float32),sig) for c in range(3)]); cand=lf+(src-slf); use=(sok>.99)
                if out is None: out=lf.copy(); done=np.zeros(use.shape,bool)
                t=use&~done; out[t]=cand[t]; done|=use
            out=np.where(done[...,None],out,lf+RNG.normal(0,4,lf.shape))
        else:
            n=RNG.normal(0,1,g.shape[:2]).astype(np.float32); n=cv2.GaussianBlur(n,(0,0),.8); n/=n.std(); hf=noise or (g.mean(2)-nblur(g.mean(2),ok,3))[ok>0].std(); out=lf+n[...,None]*hf
        a=cv2.GaussianBlur(mm.astype(np.float32),(0,0),1.1); a=np.maximum(a,mm)*(sk[sl]==0); a=a[...,None]
        new=g*(1-a)+out*a                                    # the last white specks between a letter and an arm
        op=np.dstack([cv2.morphologyEx(new[...,c],cv2.MORPH_OPEN,np.ones((7,7),np.uint8)) for c in range(3)]); near=cv2.dilate(mm,np.ones((9,9),np.uint8))>0
        nl=new.mean(2); t=((nl-op.mean(2)>34)&(nl>thr*.9)&(new.max(2)-new.min(2)<46)&near).astype(np.uint8); t=cv2.dilate(t,np.ones((3,3),np.uint8)).astype(np.float32); t=cv2.GaussianBlur(t,(0,0),.7)[...,None] if specks else 0
        s.f[sl]=new*(1-t)+op*t; return s
    def patch(s,box,dx,dy):
        x0,y0,x1,y1=box; d=np.clip(s.f,0,255).astype(np.uint8); src=d[y0-dy:y1-dy,x0-dx:x1-dx]
        out=cv2.seamlessClone(src,d,np.full(src.shape[:2],255,np.uint8),((x0+x1)//2,(y0+y1)//2),cv2.NORMAL_CLONE); s.f[y0-2:y1+2,x0-2:x1+2]=out[y0-2:y1+2,x0-2:x1+2].astype(np.float32); return s
    def at(s,M,x,y,wpx):
        I=np.linalg.inv(M); q=cv2.perspectiveTransform(np.float32([[[x,y]]]),I)[0][0]; e=cv2.perspectiveTransform(np.float32([[[q[0]-50,q[1]],[q[0]+50,q[1]]]]),M)[0]; return float(q[0]),float(q[1]),wpx*100/np.linalg.norm(e[1]-e[0])
    def homo(s,q): return cv2.getPerspectiveTransform(np.float32([[0,0],[W,0],[W,H],[0,H]]),np.float32(q))
    def crest(s,M,cx,cy,w,paint,seam=.5,blur=.8,light=None,people=None,alpha=.96,grain=3.):
        """cx, cy, w in logo units (the old frame is 1000 wide)."""
        h=w/CA; K=np.float32([[w/CREST.shape[1],0,cx-w/2],[0,h/CREST.shape[0],cy-h/2],[0,0,1]]); T=M@K
        pts=cv2.perspectiveTransform(np.float32([[[0,0],[CREST.shape[1],0],[CREST.shape[1],CREST.shape[0]],[0,CREST.shape[0]]]]),T)[0]
        ss=4; x0,y0=np.floor(pts.min(0)).astype(int)-12; x1,y1=np.ceil(pts.max(0)).astype(int)+12
        S=np.float32([[ss,0,-x0*ss],[0,ss,-y0*ss],[0,0,1]])
        kx=CREST.shape[1]/np.linalg.norm(pts[1]-pts[0])/ss; src=cv2.GaussianBlur(CREST,(0,0),max(.01,kx*.5))
        a=cv2.warpPerspective(src,S@T,((x1-x0)*ss,(y1-y0)*ss),flags=cv2.INTER_LINEAR); a=cv2.resize(a,(x1-x0,y1-y0),interpolation=cv2.INTER_AREA); a=cv2.GaussianBlur(a,(0,0),blur)*alpha
        sl=np.s_[y0:y1,x0:x1]; g=s.f[sl]; l=g.mean(2)
        if people is not None: a=a*(1-people[sl])
        base=cv2.GaussianBlur(l,(0,0),18); wall=np.median(l); dark=np.clip((base-cv2.GaussianBlur(l,(0,0),2.0))/np.maximum(base,8),0,1)     # seams
        p=np.array(paint[::-1],np.float32); p=np.ones_like(g)*p*(1-seam*np.clip(dark*2.4-.45,0,1))[...,None]
        if light: lx=np.linspace(light[0],light[1],g.shape[1])[None,:,None]; p=p*lx
        else: p=p*np.clip((base/wall),.8,1.12)[...,None]**.45
        n=RNG.normal(0,1,g.shape[:2]).astype(np.float32); n=cv2.GaussianBlur(n,(0,0),.8); p=p+(n/n.std()*grain)[...,None]
        s.f[sl]=g*(1-a[...,None])+p*a[...,None]; s.box=(x0,y0,x1,y1); return s
    def save(s): cv2.imwrite(f'mid/{s.n}-c.png',np.clip(s.f,0,255).astype(np.uint8)); return s
    def view(s,box,out,z=2):
        c=np.clip(s.f,0,255).astype(np.uint8)[box[1]:box[3],box[0]:box[2]]; cv2.imwrite(out,cv2.resize(c,None,fx=z,fy=z,interpolation=cv2.INTER_CUBIC))

# photo 12.jpg
p=Photo('12')
Q=[(23,702),(716,767),(709,871),(2,856)]
p.clear([(0,690),(20,690),(730,755),(722,890),(0,890)],62,grow=5,guard=False,shift=[(27.3,-205,-.0245),(-27.3,205,.0245)],sig=45,okthr=90)
M=p.homo(Q)
p.crest(M,500,100,640,(238,238,238),seam=.45,blur=.9)
S=[(5,80),(-4,-75)]
p.clear([(1936,818),(2018,806),(2036,880),(1936,888)],112,grow=4,shift=S,sig=22,okthr=150,keep=[[(1930,800),(1951,822),(1952,832),(1944,872),(1947,884),(1936,892),(1900,890),(1900,800)]])
p.clear([(1802,840),(1822,838),(1824,870),(1816,884),(1803,862)],105,grow=3,sig=10,okthr=120)
p.clear([(1846,828),(1874,831),(1873,842),(1868,862),(1862,884),(1812,884),(1822,870),(1838,852)],105,grow=3,sig=10,okthr=120)
p.save();

# photo 11.jpg
p=Photo('11')
Q=[(1446,1023),(1829,973),(1845,1053),(1452,1092)]
p.clear([(1436,1010),(1835,962),(1856,1062),(1436,1102)],125,grow=4,shift=[(-37,110,.032),(37,-115,-.032)],sig=30,okthr=150)
M=p.homo(Q)
p.crest(M,1120,90,760,(250,250,250),seam=.4,blur=.8)
p.save();

# photo 39.jpg
p=Photo('39')
p.clear([(1726,820),(1890,820),(1890,862),(1726,862)],70,grow=3,shift=[(0,50),(0,-48)],sig=16,guard=False,okthr=110)
M=p.homo([(1733,826),(1881,826.5),(1881.5,853),(1733,853)])
p.crest(M,500,105,1100,(226,226,222),seam=.4,blur=.7,grain=2)
p.clear([(1298,800),(1340,800),(1340,850),(1298,850)],75,grow=3,shift=[(0,56),(0,-60)],sig=14,okthr=100,keep=[[(1290,790),(1300,800),(1300,815),(1290,815)]])
# the wet footprints on the mat, smoothed over
P=np.zeros((p.h,p.w),np.uint8); cv2.fillPoly(P,[np.array([(640,1075),(930,1052),(1060,1050),(1215,1085),(1215,1175),(960,1200),(820,1180),(680,1175)],np.int32)],1)
cv2.polylines(P,[np.array([(600,1234),(790,1183),(1010,1122),(1300,1045)],np.int32)],False,0,5); cv2.polylines(P,[np.array([(600,1117),(790,1184),(960,1238)],np.int32)],False,0,5)
g=p.f.copy(); lum=cv2.GaussianBlur(g.mean(2),(0,0),1.8); el=cv2.getStructuringElement(cv2.MORPH_ELLIPSE,(81,31)); cl=cv2.morphologyEx(cv2.GaussianBlur(g.mean(2),(0,0),4),cv2.MORPH_CLOSE,el); cl=cv2.GaussianBlur(cl,(0,0),8)
w=cv2.GaussianBlur(P.astype(np.float32),(0,0),2.2); w=np.minimum(w,P); d=np.clip(cl-1.5-lum,0,None)*w; p.f=g*(1+(d/np.maximum(lum,5))[...,None])

p.save();

# photo 29.jpg
p=Photo('29')
Q=[(1107,689.5),(1518,674),(1518,760),(1107,770)]
p.clear([(1379,676),(1485,674),(1502,712),(1521,750),(1521,768),(1386,768)],80,grow=4,sig=18,okthr=60)
p.clear([(1364,756),(1380,756),(1380,778),(1362,778)],80,grow=3,sig=14,okthr=60)
p.clear([(1104,684),(1126,684),(1114,694),(1106,706)],90,grow=3,sig=14,okthr=60)
M=p.homo(Q)
p.crest(M,1830,75,760,(238,238,238),seam=.5,blur=.9)
p.patch((836,410,898,488),74,2)
p.save();

# photo 38.jpg
p=Photo('38')
Q=[(731,1068),(1141,1012),(1141,1131),(731,1203)]          # the visible right end, carried to the left behind him
p.clear([(1036,1016),(1150,1004),(1150,1142),(1020,1158),(958,1182),(950,1150),(946,1130),(978,1100),(1020,1118),(1050,1102),(1060,1070),(1058,1040)],80,grow=4,sig=20,okthr=60)
p.clear([(938,1030),(962,1030),(976,1060),(980,1095),(952,1150),(958,1182),(948,1180),(944,1120)],80,grow=3,sig=14,okthr=60)
M=p.homo(Q)
x,y,w=p.at(M,1322,1046,300); p.crest(M,x,y,w,(238,238,238),seam=.4,blur=.9)
p.patch((382,618,454,724),82,4)                            # a phone on the edge of the wall pads
p.save();

# photo 1.jpg
p=Photo('1')
Q=[(652,927),(1523,946),(1530,1118),(638,1211)]
p.clear([(610,910),(1540,930),(1548,1135),(1310,1190),(610,1225)],95,grow=5,guard=False,shift=[(33,-292,-.0295)],sig=40,okthr=130,specks=False)
p.clear([(810,150),(1110,150),(1110,600),(800,600)],58,grow=5,guard=False,sig=45,okthr=75,noise=1.3,specks=False)
p.clear([(1838,900),(1984,900),(1984,972),(1838,972)],60,grow=3,guard=False,sig=18,okthr=90,noise=1.6,specks=False)
M=p.homo(Q)
x,y,w=p.at(M,1085,1075,640); p.crest(M,x,y,w,(244,244,246),seam=.35,blur=.7,grain=1.5)
x,y,w=p.at(M,1018,360,400); p.crest(M,x,y,w,(236,236,236),seam=0,blur=.7,grain=1.5)
p.save()

# photo 5.jpg
p=Photo('5')
p.clear([(774,238),(892,238),(892,532),(770,532)],112,grow=4,guard=False,sig=26,okthr=125,noise=1.6,specks=False)
p.clear([(333,728),(432,728),(432,838),(333,818)],85,grow=3,guard=False,sig=16,okthr=110,noise=1.6,specks=False)
M=p.homo([(770,390.5),(995,287),(995,389),(770,469.5)])
x,y,w=p.at(M,884,386,188); p.crest(M,x,y,w,(232,232,232),seam=0,blur=.7,grain=2)
M=p.homo([(340,737),(427,737),(424,830),(337,810)]); x,y,w=p.at(M,384,772,52); p.crest(M,x,y,w,(230,230,232),seam=.2,blur=.6,grain=1.5)
p.save()

# photo 40.jpg
p=Photo('40'); p.patch((1680,286,1758,346),96,15); p.save()       # a rag on the edge of the wall pads

# grade and web sizes
OUT='out'; os.makedirs(OUT,exist_ok=True)
# name: (source, crop box in the 2400 px frame, how much the shadows open, denoise)
P={'academy-single-leg-01':('12-c.png',None,.10,4),'academy-sean-teaching-01':('38-c.png',(0,360,1600,2400),.08,4),'academy-mat-room-01':('39-c.png',None,.14,4),
   'academy-lounge-01':('5-c.png',None,.16,3),'academy-front-desk-01':('1-c.png',None,.20,3),'academy-class-circle-01':('40-c.png',None,.04,3),
   'academy-takedown-01':('29-c.png',None,.10,3),'academy-hand-fight-01':('11-c.png',None,.10,4),'academy-kids-team-01':('22.jpg',(150,120,2250,1520),.26,3)}
for n,(f,box,k,dn) in P.items():
    a=cv2.imread('mid/'+f); a=cv2.fastNlMeansDenoisingColored(a,None,dn,dn+3,5,15) if dn else a
    x=a.astype(np.float32)/255; l=x.mean(2,keepdims=True); g=x**(1-k*1.35); y=x*(l**1.2)+g*(1-l**1.2)          # opens the shadows, leaves the lights
    b=cv2.GaussianBlur(y,(0,0),60); y=y+(y-b)*.10; s=cv2.GaussianBlur(y,(0,0),1.3); y=y+(y-s)*.45                 # a little depth, a little edge
    im=Image.fromarray(cv2.cvtColor((np.clip(y,0,1)*255).astype(np.uint8),cv2.COLOR_BGR2RGB)); im=im.crop(box) if box else im
    im.thumbnail((2000,2000) if im.width>im.height else (1400,1800),Image.LANCZOS); im.save(f'{OUT}/{n}.jpg',quality=84,optimize=True,progressive=True)
    ws=[w for w in (480,720,960,1440) if w<im.width-60]+[im.width]
    for w in ws: im.resize((w,round(im.height*w/im.width)),Image.LANCZOS).save(f'{OUT}/{n}-{w}.webp','WEBP',quality=72,method=6)
    print(n,im.size,[os.path.getsize(f'{OUT}/{n}-{w}.webp')//1024 for w in ws])
