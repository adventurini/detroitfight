# winterspringsjiujitsu.com

A copy of detroitfight.com on its own address, without the boxing page. Never merge this branch into main: main is detroitfight.com.

Nothing at the root is edited by hand. `sync/sync.py` writes all of it from the detroitfight.com code. After any change on detroitfight.com:

1. `git fetch origin && python3 sync/sync.py --launch`
2. Commit and push. This branch is attached to winterspringsjiujitsu.com in the detroitfight Vercel project, so a push goes live on that address.

Every page except privacy, terms and the schedule times uses its own wording, listed sentence by sentence in `sync/rewrites.json` (detroitfight.com sentence first, this site's second). Facts, class times, reviews and cancellation terms stay the same as detroitfight.com. If the script prints NO MATCH, that sentence changed on detroitfight.com: write a new rewrite for it.

Live since December 25, 2026. Since December 29, 2026 (owner's decision) this site is marked as a copy: every page names detroitfight.com as the original, which is what `--launch` now does by itself. `--launch --original` turns that around and needs the owner's word. No page on either site may say UFC (owner, December 29, 2026); do not write a rewrite that does.
