#!/usr/bin/env python3
"""One time helper, not part of the build. Writes the Calasans Brazilian Jiu Jitsu crest as a clean vector file.

Where the artwork comes from: the print shop's proof for the gym's shirt order of September 2026, a PDF in the
gym mailbox. Its page 9 is the crest at print size, drawn as outlines (no picture, no live fonts). It is the same
crest as on the front door and the team rash guards. Nothing is redrawn here: the outlines are copied, the black
page background and the page frame are left out, and the numbers are rounded to two decimals.

    pdftocairo -svg -f 9 -l 9 "<the proof>.pdf" page9.svg
    python3 sync/tools/crest.py page9.svg

Output: sync/assets/images/calasans-brazilian-jiu-jitsu-logo.svg, white on a clear background, for dark pages.
For a light background change every #fff in the file to #000. Then run marks.py for the share image and icons."""
import os, re, sys
ROOT = os.path.dirname(os.path.dirname(os.path.dirname(os.path.abspath(__file__))))
OUT = os.path.join(ROOT, 'sync', 'assets', 'images', 'calasans-brazilian-jiu-jitsu-logo.svg')
NAME = 'Calasans Brazilian Jiu Jitsu'
TOKEN = re.compile(r'([MLCZ])|(-?\d+\.?\d*(?:e-?\d+)?)')


def num(v):
    t = ('%.2f' % v).rstrip('0').rstrip('.')
    return '0' if t in ('-0', '') else t


def main(src):
    s = open(src, encoding='utf-8').read(); xs, ys, fills, evenodd, strokes = [], [], [], [], []
    for tag, a in re.findall(r'<(rect|path)\b([^>]*)/>', s):
        at = dict(re.findall(r'([\w:-]+)="([^"]*)"', a)); stroke = at.get('stroke')
        if tag == 'rect' or (stroke and 'rgb(100%' not in stroke): continue          # page background, page frame
        m = re.match(r'matrix\(([^)]*)\)', at.get('transform', ''))
        A = [float(x) for x in m.group(1).split(',')] if m else [1, 0, 0, 1, 0, 0]
        d, pair, first = '', [], True
        for c, n in TOKEN.findall(at['d']):                                          # the transform is applied here
            if c: d += c; first = True; continue
            pair.append(float(n))
            if len(pair) == 2:
                X = A[0] * pair[0] + A[2] * pair[1] + A[4]; Y = A[1] * pair[0] + A[3] * pair[1] + A[5]
                xs.append(X); ys.append(Y); d += ('' if first else ' ') + num(X) + ' ' + num(Y); pair = []; first = False
        if stroke: strokes.append((d, float(at['stroke-width']) * abs(A[0]), at.get('stroke-miterlimit', '4')))
        elif at.get('fill-rule') == 'evenodd': evenodd.append(d)
        else: fills.append(d)
    pad = max(w for _, w, _ in strokes) / 2 + 0.6
    x0, y0, x1, y1 = min(xs) - pad, min(ys) - pad, max(xs) + pad, max(ys) + pad
    body = ''.join('<path fill="none" stroke="#fff" stroke-width="%s" stroke-miterlimit="%s" d="%s"/>' % (num(w), ml, d) for d, w, ml in strokes)
    body += ''.join('<path fill="#fff" fill-rule="evenodd" d="%s"/>' % d for d in evenodd) + '<path fill="#fff" d="%s"/>' % ''.join(fills)
    svg = ('<svg xmlns="http://www.w3.org/2000/svg" viewBox="%s %s %s %s" role="img" aria-label="%s"><title>%s</title>%s</svg>\n'
           % (num(x0), num(y0), num(x1 - x0), num(y1 - y0), NAME, NAME, body))
    os.makedirs(os.path.dirname(OUT), exist_ok=True); open(OUT, 'w', encoding='utf-8').write(svg)
    print('crest written: %d bytes, %s wide by %s high' % (len(svg), num(x1 - x0), num(y1 - y0)))


if __name__ == '__main__':
    main(sys.argv[1])
