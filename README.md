# winterspringsjiujitsu.com

A copy of detroitfight.com on its own address, without the boxing page. Never merge this branch into main: main is detroitfight.com.

Nothing at the root is edited by hand. `sync/sync.py` writes all of it from the detroitfight.com code. After any change on detroitfight.com:

1. `git fetch origin && python3 sync/sync.py --launch` (leave out `--launch` until the site is live)
2. Commit and push. This branch is attached to winterspringsjiujitsu.com in the detroitfight Vercel project, so a push goes live on that address.

Until launch the address forwards to detroitfight.com/jiu-jitsu.
