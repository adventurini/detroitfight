# winterspringsjiujitsu.com

A copy of detroitfight.com on its own address, without the boxing page. Never merge this branch into main: main is detroitfight.com.

Nothing at the root is edited by hand. `sync/sync.py` writes all of it from the detroitfight.com code. After any change on detroitfight.com:

1. `git fetch origin && python3 sync/sync.py --launch`
2. Commit and push. This branch is attached to winterspringsjiujitsu.com in the detroitfight Vercel project, so a push goes live on that address.

Every page except privacy, terms and the schedule times uses its own wording, listed sentence by sentence in `sync/rewrites.json` (detroitfight.com sentence first, this site's second). Facts, class times, reviews and cancellation terms stay the same as detroitfight.com. If the script prints NO MATCH, that sentence changed on detroitfight.com: write a new rewrite for it.

Live since December 25, 2026, visible to Google (owner's choice), each page naming its own address as the original.
