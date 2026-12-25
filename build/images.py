# Makes the site's photo sizes from the gym's original files.
from PIL import Image, ImageOps
import os,sys
SRC='/home/claude/repo/images/'; OUT='/home/claude/ws/site/images/'
J={ # out name: (source, crop box as fractions l,t,r,b, widths)
 'jiu-jitsu-class-winter-springs':('gym/jiu-jitsu-coach-01.jpg',(0,.03,1,1),(640,1100,1600)),
 'jiu-jitsu-mat-room':('gym/zebra-mat-area-01.jpg',(0,.12,1,.98),(640,1100,1440)),
 'sean-goolsby-head-coach':('gym/sean-goolsby-01.jpg',(0,.0,1,.86),(480,900)),
 'sean-goolsby-ibjjf':('Sean_profile_IBJJF_BW.jpeg',(.12,0,1,.93),(640,1100,1408)),
 'kids-jiu-jitsu-coach-sean':('gym/sean-goolsby-kids-01.jpg',(0,0,1,1),(480,900)),
 'black-belt-certificates':('gym/black-belt-certificates-01.jpg',(.0,.12,1,1),(640,1100,1600)),
 'academy-lobby':('gym/lobby-01.jpg',(0,0,1,1),(640,1100)),
 'xavier-torres-black-belt':('Xavier_profile.jpg',(0,0,1,.9),(480,880)),
 'hana-radi-brown-belt':('Hana_profile.jpeg',(0,.12,1,.78),(480,778)),
 'luis-kids-coach':('Luis_profile.jpg',(0,.1,1,1),(480,900)),
 'john-venturini-ibjjf':('JohnVenturini_profile_IBJJF.jpg',(.1,.3,.95,.85),(480,850)),
 'paulo-games-muay-thai':('Paulo_profile.png',(0,0,1,1),(400,)),
}
D={}
for n,(s,b,ws) in J.items():
    im=ImageOps.exif_transpose(Image.open(SRC+s)).convert('RGB'); w,h=im.size
    im=im.crop((int(b[0]*w),int(b[1]*h),int(b[2]*w),int(b[3]*h)))
    for x in ws:
        x=min(x,im.width); r=im.resize((x,round(im.height*x/im.width)),Image.LANCZOS)
        r.save(f'{OUT}{n}-{x}.webp',quality=78,method=6)
    D[n]=(im.width,im.height,[min(x,im.width) for x in ws])
import json; json.dump(D,open('/home/claude/ws/src/images.json','w'),indent=1)
print(json.dumps(D)); print(sum(os.path.getsize(OUT+f) for f in os.listdir(OUT))//1024,'KB')
