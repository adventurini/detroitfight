#!/usr/bin/env python3
"""One time helper, not part of the build. Draws the stand in share image and site icons for
Calasans Brazilian Jiu Jitsu: type only, no crest. Replace the files in sync/assets when the real artwork arrives.
Usage: marks.py <folder with bebas-neue-400.ttf, barlow-condensed-400.ttf>"""
import os, sys
from PIL import Image, ImageDraw, ImageFont
ROOT = os.path.dirname(os.path.dirname(os.path.dirname(os.path.abspath(__file__))))
F = sys.argv[1]; OUT = os.path.join(ROOT, 'sync', 'assets')
BLACK, WHITE, GREEN, GREY = (10, 10, 10), (255, 255, 255), (125, 155, 118), (216, 216, 216)

def spaced(d, text, font, y, width, fill, x0):
    """Draws text letter by letter so that it fills the given width."""
    ws = [d.textlength(c, font=font) for c in text]; gap = (width - sum(ws)) / (len(text) - 1); x = x0
    for c, w in zip(text, ws): d.text((x, y), c, font=font, fill=fill); x += w + gap

# share image, 1200 x 630
im = Image.new('RGB', (1200, 630), BLACK); d = ImageDraw.Draw(im)
big = ImageFont.truetype(os.path.join(F, 'bebas-neue-400.ttf'), 250); mid = ImageFont.truetype(os.path.join(F, 'bebas-neue-400.ttf'), 78)
small = ImageFont.truetype(os.path.join(F, 'barlow-condensed-400.ttf'), 38)
x0, width = 160, 880
spaced(d, 'CALASANS', big, 118, width, WHITE, x0)
spaced(d, 'BRAZILIAN JIU JITSU', mid, 352, width, WHITE, x0)
d.rectangle((x0, 462, x0 + width, 466), fill=GREEN)
spaced(d, 'WINTER SPRINGS, FLORIDA', small, 492, 520, GREY, x0 + (width - 520) / 2)
os.makedirs(os.path.join(OUT, 'images'), exist_ok=True); im.save(os.path.join(OUT, 'images', 'og-image.jpg'), quality=90, optimize=True)

# icon: a white C on black with the green bar
def icon(size, pad=0.0):
    s = size * 4; im = Image.new('RGB', (s, s), BLACK); d = ImageDraw.Draw(im)
    r = s * (0.30 - pad); cx, cy = s / 2, s * 0.46; wd = round(s * 0.115)
    d.arc((cx - r, cy - r, cx + r, cy + r), 42, 318, fill=WHITE, width=wd)
    d.rectangle((cx - r, s * 0.86 - s * pad, cx + r, s * 0.895 - s * pad), fill=GREEN)
    return im.resize((size, size), Image.LANCZOS)
fav = os.path.join(OUT, 'favicon'); os.makedirs(fav, exist_ok=True)
icon(96).save(os.path.join(fav, 'favicon-96x96.png')); icon(180).save(os.path.join(fav, 'apple-touch-icon.png'))
icon(192, 0.04).save(os.path.join(fav, 'web-app-manifest-192x192.png')); icon(512, 0.04).save(os.path.join(fav, 'web-app-manifest-512x512.png'))
icon(48).save(os.path.join(fav, 'favicon.ico'), sizes=[(16, 16), (32, 32), (48, 48)])
open(os.path.join(fav, 'favicon.svg'), 'w').write(
  '<svg xmlns="http://www.w3.org/2000/svg" viewBox="0 0 100 100"><rect width="100" height="100" fill="#0A0A0A"/>'
  '<path d="M72.3 66.1A30 30 0 1 1 72.3 25.9" fill="none" stroke="#fff" stroke-width="11.5"/>'
  '<rect x="20" y="86" width="60" height="3.5" fill="#7D9B76"/></svg>\n')
print('share image and icons written')
