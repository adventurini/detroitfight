#!/usr/bin/env python3
"""One time helper, not part of the build: the film, the cut out pictures and the two stills of the magazine design.

Put beside it, then run it from that folder:
  film-t.mp4 film-w.mp4      11 silent seconds of Sean's IBJJF matches, 720 x 1280 and 1280 x 800, cut from Dropbox, Video,
                             Gi_Submission_Win_Dec24.mov and No_Gi_Submission_Win_Dec24.mov. Only parts without the gym logo.
  cut-profile.webp cut-sean.webp      Sean without the background (@imgly/background-removal-node)
  gi-hand.webp gi-choke.webp          stills of the same Gi match
The film was made black and white with ffmpeg: -vf "hue=s=0,eq=contrast=1.08:gamma=1.22" -an -movflags +faststart"""
import os, subprocess
from PIL import Image, ImageEnhance
A = os.path.join(os.path.dirname(os.path.abspath(__file__)), '..', 'assets', 'images'); F, P = os.path.join(A, 'film'), os.path.join(A, 'pics')
for k, n in (('t', 'tall'), ('w', 'wide')):
    subprocess.run(['ffmpeg', '-y', '-v', 'error', '-i', os.path.join(F, 'win-01-%s.mp4' % n), '-frames:v', '1', '/tmp/first.png'], check=True)
    Image.open('/tmp/first.png').convert('L').save(os.path.join(F, 'win-01-%s.webp' % n), 'WEBP', quality=74, method=6)
Image.open('/tmp/first.png').convert('L').save(os.path.join(F, 'win-01-wide.jpg'), quality=82, optimize=True, progressive=True)
for n, widths in (('cut-profile', (926, 560)), ('cut-sean', (1000, 600))):
    im = Image.open(n + '.webp').convert('RGBA'); a = im.getchannel('A'); g = ImageEnhance.Contrast(im.convert('L')).enhance(1.12)
    im = Image.merge('LA', (g, a)).convert('RGBA')
    for w in widths: im.resize((w, round(im.height * w / im.width)), Image.LANCZOS).save(os.path.join(P, '%s-01-%d.webp' % (n, w)), 'WEBP', quality=78, method=6)
    im.resize((560, round(im.height * 560 / im.width)), Image.LANCZOS).convert('LA').save(os.path.join(P, n + '-01.png'), optimize=True)
for n in ('gi-hand', 'gi-choke'):
    im = Image.open(n + '.webp').convert('RGB'); im.save(os.path.join(P, n + '-01.jpg'), quality=86, optimize=True, progressive=True)
    for w in (480, 720, 960, im.width): im.resize((w, round(im.height * w / im.width)), Image.LANCZOS).save(os.path.join(P, '%s-01-%d.webp' % (n, w)), 'WEBP', quality=76, method=6)
