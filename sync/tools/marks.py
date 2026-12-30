#!/usr/bin/env python3
"""One time helper, not part of the build. Makes the share image, the logo picture for search engines and the
site icons from the Calasans Brazilian Jiu Jitsu crest (sync/assets/images/calasans-brazilian-jiu-jitsu-logo.svg,
written by crest.py). The crest is used as it is, never redrawn. Needs rsvg-convert and Pillow.
Usage: marks.py <folder with barlow-condensed-400.ttf>"""
import io, os, re, subprocess, sys
from PIL import Image, ImageDraw, ImageFont
ROOT = os.path.dirname(os.path.dirname(os.path.dirname(os.path.abspath(__file__))))
F = sys.argv[1]; OUT = os.path.join(ROOT, 'sync', 'assets')
CREST = os.path.join(OUT, 'images', 'calasans-brazilian-jiu-jitsu-logo.svg')
BLACK, GREEN, GREY = (10, 10, 10), (125, 155, 118), (216, 216, 216)


def crest(width):
    """The crest as a picture of the given width, white on a clear background."""
    png = subprocess.run(['rsvg-convert', '-w', str(int(width)), CREST], check=True, capture_output=True).stdout
    return Image.open(io.BytesIO(png)).convert('RGBA')


def on_black(size, share, lift=0.0):
    """A black picture of the given size with the crest in the middle, its width the given share of the picture."""
    w, h = size; im = Image.new('RGB', (w * 4, h * 4), BLACK); c = crest(w * 4 * share)
    im.paste(c, ((w * 4 - c.width) // 2, round((h * 4 - c.height) / 2 - h * 4 * lift)), c)
    return im.resize((w, h), Image.LANCZOS)


def spaced(d, text, font, y, width, fill, x0):
    """Draws text letter by letter so that it fills the given width."""
    ws = [d.textlength(c, font=font) for c in text]; gap = (width - sum(ws)) / (len(text) - 1); x = x0
    for c, w in zip(text, ws): d.text((x, y), c, font=font, fill=fill); x += w + gap


# share image, 1200 x 630. The word CALASANS stays inside the middle square, which some apps crop to.
im = on_black((1200, 630), 760 / 1200, lift=0.058); d = ImageDraw.Draw(im)
d.rectangle((540, 512, 660, 516), fill=GREEN)
spaced(d, 'WINTER SPRINGS, FLORIDA', ImageFont.truetype(os.path.join(F, 'barlow-condensed-400.ttf'), 38), 536, 500, GREY, 350)
im.save(os.path.join(OUT, 'images', 'og-image.jpg'), quality=90, optimize=True)

# the logo for search engines: the crest on black, so that it also shows on a white page
on_black((1200, 720), 0.9).save(os.path.join(OUT, 'images', 'calasans-brazilian-jiu-jitsu-logo.png'), optimize=True)

# icons: the crest on a black square. The two app icons keep it inside the round safe area.
fav = os.path.join(OUT, 'favicon'); os.makedirs(fav, exist_ok=True)
on_black((96, 96), 0.94).save(os.path.join(fav, 'favicon-96x96.png'), optimize=True)
on_black((180, 180), 0.88).save(os.path.join(fav, 'apple-touch-icon.png'), optimize=True)
on_black((192, 192), 0.68).save(os.path.join(fav, 'web-app-manifest-192x192.png'), optimize=True)
on_black((512, 512), 0.68).save(os.path.join(fav, 'web-app-manifest-512x512.png'), optimize=True)
small = [on_black((n, n), 0.96) for n in (16, 32, 48)]
small[2].save(os.path.join(fav, 'favicon.ico'), format='ICO', sizes=[(16, 16), (32, 32), (48, 48)], append_images=small[:2])
svg = open(CREST, encoding='utf-8').read(); box = re.search(r'viewBox="([^"]+)"', svg)[1]; x, y, w, h = [float(v) for v in box.split()]
paths = ''.join(re.findall(r'<path[^>]*/>', svg)); high = 94 * h / w
open(os.path.join(fav, 'favicon.svg'), 'w', encoding='utf-8').write(
    '<svg xmlns="http://www.w3.org/2000/svg" viewBox="0 0 100 100"><rect width="100" height="100" fill="#0A0A0A"/>'
    '<svg x="3" y="%.2f" width="94" height="%.2f" viewBox="%s">%s</svg></svg>\n' % ((100 - high) / 2, high, box, paths))
print('share image, logo picture and icons written')
