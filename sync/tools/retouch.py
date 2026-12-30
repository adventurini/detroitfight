#!/usr/bin/env python3
"""One time helper, not part of the build. Paints the Detroit Fight Company wall logo out of two photos and
crops a third, then writes the results to sync/assets/images/gym under the original file names.
The build copies sync/assets over the copied site. Needs Pillow, numpy and OpenCV. Run it from the branch root
right after sync.py has copied the original photos."""
import os, sys, cv2, numpy as np
from PIL import Image
ROOT = os.path.dirname(os.path.dirname(os.path.dirname(os.path.abspath(__file__))))
SRC = sys.argv[1] if len(sys.argv) > 1 else os.path.join(ROOT, 'images', 'gym')
OUT = os.path.join(ROOT, 'sync', 'assets', 'images', 'gym')

def paint_out(name, boxes, thresh=105, grow=5, people=True):
    """White paint on the black wall pads is filled in from the pad around it. Skin is set aside first and put back untouched."""
    im = cv2.imread(os.path.join(SRC, name + '.jpg')); h, w = im.shape[:2]; f = im.astype(np.float32)
    lum = f.mean(axis=2); bl, gr, rd = f[..., 0], f[..., 1], f[..., 2]
    skin = np.zeros((h, w), np.uint8)
    if people:
        skin = ((rd - bl > 28) & (rd >= gr) & (lum > 55)).astype(np.uint8) * 255
        skin = cv2.dilate(cv2.morphologyEx(skin, cv2.MORPH_CLOSE, np.ones((17, 17), np.uint8)), np.ones((3, 3), np.uint8))   # tattoo ink inside an arm counts as the arm
    mask = np.zeros((h, w), np.uint8)
    for x0, y0, x1, y1 in boxes: mask[y0:y1, x0:x1][lum[y0:y1, x0:x1] > thresh] = 255
    mask[skin > 0] = 0
    mask = cv2.dilate(mask, np.ones((grow * 2 + 1, grow * 2 + 1), np.uint8)); mask[skin > 0] = 0
    # the pad colour around each point, from pad pixels only
    wall = ((lum < 78) & (mask == 0) & (skin == 0)).astype(np.float32); k = (201, 201)
    pad = np.dstack([cv2.blur(f[..., c] * wall, k) / np.maximum(cv2.blur(wall, k), 1e-3) for c in range(3)])
    temp = f.copy(); temp[skin > 0] = pad[skin > 0]                       # so no skin colour bleeds into the wall
    out = cv2.inpaint(np.clip(temp, 0, 255).astype(np.uint8), mask, 6, cv2.INPAINT_TELEA).astype(np.float32)
    rng = np.random.default_rng(7); soft = cv2.GaussianBlur(mask, (7, 7), 0)[..., None] / 255.0
    out = out + rng.normal(0, 2.4, im.shape) * soft                         # the grain of the photo
    out[skin > 0] = f[skin > 0]
    # white paint left in the thin rim beside an arm or hand: give it the pad colour
    strict = (rd - bl > 28) & (rd >= gr) & (lum > 55); o = out; ol = o.mean(axis=2); osp = o.max(axis=2) - o.min(axis=2)
    left = np.zeros((h, w), bool)
    near = cv2.dilate(mask, np.ones((9, 9), np.uint8)) > 0                  # only right beside what was painted out
    for x0, y0, x1, y1 in boxes: left[y0:y1, x0:x1] = (ol[y0:y1, x0:x1] > 150) & (osp[y0:y1, x0:x1] < 34) & (skin[y0:y1, x0:x1] == 0) & near[y0:y1, x0:x1]
    out[left] = pad[left] + rng.normal(0, 2.4, (int(left.sum()), 3))
    return Image.fromarray(cv2.cvtColor(np.clip(out, 0, 255).astype(np.uint8), cv2.COLOR_BGR2RGB)), int(mask.sum() / 255)

def copy_from_above(name, box, dy, thresh=62, grow=5):
    im = cv2.imread(os.path.join(SRC, name + '.jpg')); h, w = im.shape[:2]; f = im.astype(np.float32); lum = f.mean(axis=2)
    x0, y0, x1, y1 = box; mask = np.zeros((h, w), np.uint8); mask[y0:y1, x0:x1][lum[y0:y1, x0:x1] > thresh] = 255
    mask = cv2.dilate(mask, np.ones((grow * 2 + 1, grow * 2 + 1), np.uint8))
    wall = ((lum < 78) & (mask == 0)).astype(np.float32); k = (121, 121)
    pad = np.dstack([cv2.blur(f[..., c] * wall, k) / np.maximum(cv2.blur(wall, k), 1e-3) for c in range(3)])
    src = np.roll(f, dy, axis=0) + (pad - np.roll(pad, dy, axis=0))         # the pad above, shifted to the local brightness
    soft = cv2.GaussianBlur(mask, (7, 7), 0)[..., None] / 255.0
    out = f * (1 - soft) + src * soft
    return Image.fromarray(cv2.cvtColor(np.clip(out, 0, 255).astype(np.uint8), cv2.COLOR_BGR2RGB)), int(mask.sum() / 255)

def save(im, name):
    im.save(os.path.join(OUT, name + '.jpg'), quality=86, optimize=True, progressive=True)
    for wd in (480, 960, 1440):
        if wd <= im.size[0]:
            im.resize((wd, round(im.size[1] * wd / im.size[0])), Image.LANCZOS).save(os.path.join(OUT, '%s-%d.webp' % (name, wd)), quality=80, method=6)

os.makedirs(OUT, exist_ok=True)
im, n = paint_out('jiu-jitsu-coach-01', [(500, 532, 700, 642), (858, 528, 918, 630)]); print('coach photo:', n, 'pixels'); save(im, 'jiu-jitsu-coach-01')
im, n = copy_from_above('zebra-mat-area-01', (140, 436, 470, 526), 88); print('mat photo:', n, 'pixels'); save(im, 'zebra-mat-area-01')
# the certificate photo: keep the two framed certificates, leave the wall logo under them out (same 3:2 shape and size)
im = Image.open(os.path.join(SRC, 'black-belt-certificates-01.jpg')).convert('RGB'); w, h = im.size
cw = round(w * 0.58); ch = round(cw * h / w); x0 = round(w * 0.555 - cw / 2); im = im.crop((x0, round(h * 0.02), x0 + cw, round(h * 0.02) + ch)).resize((w, h), Image.LANCZOS)
save(im, 'black-belt-certificates-01'); print('certificates photo cropped')
