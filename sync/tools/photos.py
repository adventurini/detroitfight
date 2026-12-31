#!/usr/bin/env python3
"""Makes the WebP sizes of the photos on this site. Not part of the build: run it after a photo changes, then build.

python3 sync/tools/photos.py          writes to sync/assets/images, from the originals in images/

A phone shows a photo about 372 points wide, which is 650 to 1,100 dots. detroitfight.com offers 480 and 960 only, so a
phone took 960 where 720 is enough (Lighthouse, December 31, 2026). sync/finish.py puts the 720 size in the markup.
A changed photo needs a new file name: the browser keeps files in /images for a year (sync/finish.py, CACHE)."""
import os
from PIL import Image
ROOT = os.path.dirname(os.path.dirname(os.path.dirname(os.path.abspath(__file__))))
SRC, OUT = os.path.join(ROOT, 'images'), os.path.join(ROOT, 'sync', 'assets', 'images')
# photo: the widths this site uses. Quality is the same for all; two very grainy photos take a lower one.
PHOTOS = {'Hana_profile.jpeg': (480, 720), 'JohnVenturini_profile_IBJJF.jpg': (480, 720, 960), 'Luis_profile.jpg': (480, 720, 960),
          'Paulo_profile.png': (400,), 'Sean_profile_IBJJF_BW.jpeg': (480, 720, 960), 'Xavier_profile.jpg': (480, 720, 880),
          'gym/black-belt-certificates-01.jpg': (480, 720, 960), 'gym/claudio-calasans-01.jpg': (480, 674),
          'gym/jiu-jitsu-coach-01.jpg': (480, 720, 960, 1440), 'gym/sean-goolsby-01.jpg': (480, 720, 960),
          'gym/sean-goolsby-kids-01.jpg': (480, 720, 960), 'gym/zebra-mat-area-01.jpg': (480, 720, 960)}
LOWER = {'gym/sean-goolsby-01.jpg': 62, 'gym/zebra-mat-area-01.jpg': 68}

if __name__ == '__main__':
    before = after = 0
    for f, widths in PHOTOS.items():
        im = Image.open(os.path.join(SRC, f)).convert('RGB'); stem = os.path.splitext(f)[0]
        for w in widths:
            h = round(im.height * w / im.width); p = os.path.join(OUT, '%s-%d.webp' % (stem, w)); os.makedirs(os.path.dirname(p), exist_ok=True)
            old = os.path.join(SRC, '%s-%d.webp' % (stem, w)); was = os.path.getsize(old) if os.path.exists(old) else 0
            im.resize((w, h), Image.LANCZOS).save(p, 'WEBP', quality=LOWER.get(f, 74), method=6)
            now = os.path.getsize(p); before += was; after += now if was else 0
            print('%-46s %5d  %7d -> %7d' % (stem, w, was, now))
    print('same sizes, before and after:', before, after)
