#!/usr/bin/env python3
"""One time helper, not part of the build. Cuts the three font files of this site from Archivo (SIL Open Font License,
github.com/Omnibus-Type/Archivo). Needs fonttools and brotli, and the font from npm: @fontsource-variable/archivo.
Usage: python3 sync/tools/fonts.py <folder with archivo-latin-standard-normal.woff2>"""
import os, sys
from fontTools.ttLib import TTFont
from fontTools.varLib import instancer
OUT = os.path.join(os.path.dirname(os.path.dirname(os.path.abspath(__file__))), 'assets', 'fonts'); os.makedirs(OUT, exist_ok=True)
for name, limits in (('archivo-text', dict(wdth=100, wght=(400, 700))), ('archivo-display', dict(wdth=76, wght=800)), ('archivo-narrow', dict(wdth=80, wght=(400, 700)))):
    f = instancer.instantiateVariableFont(TTFont(os.path.join(sys.argv[1], 'archivo-latin-standard-normal.woff2')), limits); f.flavor = 'woff2'
    p = os.path.join(OUT, name + '.woff2'); f.save(p); print(name, os.path.getsize(p))
