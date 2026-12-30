"""Paints gold marks on black cloth out of a photo. Usage: gold.py <in> <out> x0,y0,x1,y1 [more boxes]"""
import sys, cv2, numpy as np
src, out = sys.argv[1], sys.argv[2]
im = cv2.imread(src); f = im.astype(np.int32); b, g, r = f[..., 0], f[..., 1], f[..., 2]
gold = ((r - b > 45) & (g - b > 28) & (r > 75))
mask = np.zeros(im.shape[:2], np.uint8)
for box in sys.argv[3:]:
    x0, y0, x1, y1 = map(int, box.split(','))
    mask[y0:y1, x0:x1][gold[y0:y1, x0:x1]] = 255
mask = cv2.dilate(mask, np.ones((9, 9), np.uint8))
res = cv2.inpaint(im, mask, 7, cv2.INPAINT_TELEA).astype(np.float32)
rng = np.random.default_rng(3); soft = cv2.GaussianBlur(mask, (9, 9), 0)[..., None] / 255.0
res = np.clip(res + rng.normal(0, 2.0, im.shape) * soft, 0, 255).astype(np.uint8)
cv2.imwrite(out, res, [cv2.IMWRITE_JPEG_QUALITY, 90]); print(out, int(mask.sum() / 255), 'px painted')
