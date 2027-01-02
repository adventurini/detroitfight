#!/usr/bin/env python3
"""Writes sync/partner.json: how to take detroitfight.com's partnership wording back out before this site is built.

Since December 31, 2026 detroitfight.com says that its Jiu-Jitsu is available through a partnership with Calasans
Brazilian Jiu Jitsu. That is true of the gym and makes no sense here: this is the academy. Stage one (sync/sync.py) puts
the older sentence back for every pair in the file, and all the wording of the later stages keeps matching. A pair that
is not on the page is skipped, so the build is the same before and after the gym publishes the change.

python3 sync/tools/partner.py <commit before> <commit with the wording>      run it again when that wording changes
python3 sync/tools/partner.py <before> <with> lead.json index.html kids.html pt/index.html pt/kids.html llms.txt
    the same for sync/lead.json: detroitfight.com leads with boxing and Muay Thai (owner, January 1, 2027), this site does not
"""
import difflib, json, os, subprocess, sys
ROOT = os.path.dirname(os.path.dirname(os.path.dirname(os.path.abspath(__file__))))


def git(*a): return subprocess.check_output(['git', *a], cwd=ROOT)


def main(old, new, name='partner.json', *only):
    out = {}
    for f in git('diff', '--name-only', old, new).decode().split('\n'):
        if not (f.endswith('.html') or f == 'llms.txt') or (only and f not in only): continue
        a = git('show', old + ':' + f).decode('utf-8').splitlines(True); b = git('show', new + ':' + f).decode('utf-8').splitlines(True); text = ''.join(b); pairs = []
        for tag, i1, i2, j1, j2 in difflib.SequenceMatcher(None, a, b, autojunk=False).get_opcodes():
            if tag == 'equal': continue
            while text.count(''.join(b[j1:j2])) != 1 or j1 == j2:          # take in a line above until the passage is on the page once
                i1 -= 1; j1 -= 1
                if i1 < 0 or j1 < 0: sys.exit('no unique passage in ' + f)
            pairs.append([''.join(b[j1:j2]), ''.join(a[i1:i2])])
        out[f] = pairs
        t = text
        for n, o in pairs: t = t.replace(n, o, 1)
        assert t == ''.join(a), f
    json.dump(out, open(os.path.join(ROOT, 'sync', name), 'w', encoding='utf-8'), ensure_ascii=False, indent=1)
    print(len(out), 'files,', sum(len(x) for x in out.values()), 'passages')


if __name__ == '__main__': main(*sys.argv[1:])
