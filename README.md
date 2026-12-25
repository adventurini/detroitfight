# winterspringsjiujitsu.com

Jiu-Jitsu site for Detroit Fight Company. Never merge this branch into main: main is detroitfight.com.

Pages are generated. Edit `build/chrome.py` (class times, nav, footer, styles), `build/pages1.py` and `build/pages2.py` (page copy) or `build/build.py` (trial form, sitemap, redirects), then run `python3 build/build.py`.

On any address other than winterspringsjiujitsu.com the trial form sends nothing and the analytics tags stay off.

## Launch

Until launch, `HOLD=True` in `build/build.py` makes winterspringsjiujitsu.com forward (temporary redirect) to detroitfight.com/jiu-jitsu. To launch, set `HOLD=False`, rebuild and push. The domain is attached to this branch in the detroitfight Vercel project, so a push here goes live on that address.
