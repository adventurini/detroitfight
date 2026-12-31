"""Submit the pages of winterspringsjiujitsu.com that the last push changed to IndexNow (Bing, Yandex, Naver, Seznam, Yep).

usage: calasans_indexnow.py [--dry-run] [--all]

1. Compares the pushed commit with the one before it. --all takes every page in sitemap.xml instead.
2. Waits until the live site shows the pushed version of one changed page (Vercel needs a minute).
3. Sends the list. The key is public by design: IndexNow reads it at https://winterspringsjiujitsu.com/<key>.txt.
"""
import glob, json, re, subprocess, sys, time, urllib.error, urllib.request

HOST = 'winterspringsjiujitsu.com'


def listed():
    """The pages in the sitemap: file name -> address."""
    out = {}
    for u in re.findall(r'<loc>([^<]+)</loc>', open('sitemap.xml', encoding='utf-8').read()):
        path = u.split(HOST, 1)[1].strip('/')
        out[{'': 'index.html', 'pt': 'pt/index.html'}.get(path, path + '.html')] = u
    return out


def changed():
    r = subprocess.run(['git', 'diff', '--name-only', '--diff-filter=ACMR', 'HEAD^', 'HEAD'], capture_output=True, text=True)
    return None if r.returncode else [f for f in r.stdout.split('\n') if f.endswith('.html')]


def live(url, want):
    try:
        req = urllib.request.Request(url, headers={'User-Agent': 'calasans-indexnow', 'Cache-Control': 'no-cache'})
        return urllib.request.urlopen(req, timeout=30).read() == want
    except (urllib.error.URLError, TimeoutError): return False


def main():
    pages = listed(); files = None if '--all' in sys.argv else changed()
    take = {f: u for f, u in pages.items() if files is None or f in files}
    if not take: print('no page in the sitemap changed, nothing to submit'); return
    key = next((f[:-4] for f in glob.glob('*.txt') if re.fullmatch(r'[0-9a-f]{32}\.txt', f) and open(f).read().strip() == f[:-4]), None)
    if not key: sys.exit('no IndexNow key file at the root')
    print('%d pages' % len(take)); [print('  ' + u) for u in take.values()]
    if '--dry-run' in sys.argv: print('dry run, not sent'); return
    f, u = next(iter(take.items())); want = open(f, 'rb').read()
    for _ in range(40):
        if live(u, want): break
        time.sleep(15)
    else: print('the live site does not show this version after 10 minutes, sending the list anyway')
    body = json.dumps({'host': HOST, 'key': key, 'keyLocation': 'https://%s/%s.txt' % (HOST, key), 'urlList': list(take.values())}).encode()
    req = urllib.request.Request('https://api.indexnow.org/indexnow', data=body, headers={'Content-Type': 'application/json; charset=utf-8'}, method='POST')
    try: status = urllib.request.urlopen(req, timeout=30).status
    except urllib.error.HTTPError as e: status = e.code
    print('IndexNow answered', status)                  # 200 and 202 both mean the list was taken
    if status not in (200, 202): sys.exit(1)


if __name__ == '__main__': main()
