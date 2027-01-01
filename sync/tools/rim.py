#!/usr/bin/env python3
"""One time helper, not part of the build. The home page now shows the coaching photo bright (owner, December 31, 2026),
and white specks of the painted out wall logo showed beside the coach's arms. This gives those specks the colour of the
black wall pad and leaves every skin and cloth pixel as it is. It writes a new name, jiu-jitsu-coach-02, because browsers
keep a photo for a year. Needs Pillow, numpy and OpenCV."""
import os, cv2, numpy as np
from PIL import Image
OUT = os.path.join(os.path.dirname(os.path.dirname(os.path.abspath(__file__))), 'assets', 'images', 'gym')
BOXES = [(638, 540, 652, 558), (650, 558, 674, 582), (674, 582, 688, 600), (652, 590, 674, 620), (650, 618, 676, 632), (672, 608, 690, 626),
         (707, 543, 713, 551), (708, 612, 718, 628), (893, 536, 906, 552), (882, 592, 893, 604), (866, 608, 880, 620)]
im = cv2.imread(os.path.join(OUT, 'jiu-jitsu-coach-01.jpg')); f = im.astype(np.int32); lum = f.mean(axis=2); sat = f.max(axis=2) - f.min(axis=2)
mask = np.zeros(lum.shape, np.uint8)
for x0, y0, x1, y1 in BOXES: mask[y0:y1, x0:x1][(lum[y0:y1, x0:x1] > 82) & (sat[y0:y1, x0:x1] < 42)] = 255
skin = (f[..., 2] - f[..., 0] > 30) & (lum > 60)
mask = cv2.dilate(mask, np.ones((3, 3), np.uint8)); mask[skin] = 0
im = cv2.inpaint(im, cv2.rectangle(np.zeros(lum.shape, np.uint8), (499, 633), (506, 643), 255, -1), 4, cv2.INPAINT_TELEA)   # a black corner on a sleeve
pad = np.array([33, 30, 29], np.float32); out = im.astype(np.float32); soft = cv2.GaussianBlur(mask, (3, 3), 0)[..., None] / 255.0; soft[skin] = 0; soft[mask > 0] = 1
out = out * (1 - soft) + (pad + np.random.default_rng(7).normal(0, 2.4, im.shape)) * soft
im = Image.fromarray(cv2.cvtColor(np.clip(out, 0, 255).astype(np.uint8), cv2.COLOR_BGR2RGB)); print(int((mask > 0).sum()), 'pixels changed')
im.save(os.path.join(OUT, 'jiu-jitsu-coach-02.jpg'), quality=88, optimize=True, progressive=True)
for w in (480, 720, 960, 1440):
    p = os.path.join(OUT, 'jiu-jitsu-coach-02-%d.webp' % w); im.resize((w, round(im.height * w / im.width)), Image.LANCZOS).save(p, 'WEBP', quality=74, method=6); print(w, os.path.getsize(p))
