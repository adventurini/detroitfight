# winterspringsjiujitsu.com

The website of Calasans Brazilian Jiu Jitsu, the Jiu-Jitsu academy at 1425 Tuskawilla Rd #207, Winter Springs, FL. Never merge this branch into main: main is detroitfight.com.

Nothing at the root is edited by hand. `sync/sync.py` writes all of it, in two stages:

1. Stage one copies the detroitfight.com code and rewords it sentence by sentence (`sync/rewrites.json`), as before.
2. Stage two (`sync/calasans.py`, owner's instruction of December 30, 2026) turns that copy into the Calasans site: the name, the Calasans Brazilian Jiu Jitsu crest in place of the Detroit Fight Company logo, no boxing or Muay Thai pages, six coaches, suite #207, map links by coordinates, and a page about Claudio Calasans (`sync/pages`). It also copies `sync/assets` over the site: the share image, the icons and three photos with the wall logo taken out. Sentences that need their own wording are in `sync/calasans.json`, per page: the stage one sentence first, this site's sentence second.

After any change on detroitfight.com:

1. `git fetch origin && python3 sync/sync.py --launch`
2. Read what it prints. NO MATCH means a sentence changed on detroitfight.com. Write a new swap for it in the file the line names (`rewrites.json` for stage one, `calasans.json` for a line that starts with CHECK).
3. Commit and push. This branch is attached to winterspringsjiujitsu.com in the detroitfight Vercel project, so a push goes live on that address.

`--copy-only` stops after stage one. That is the text the swaps in `sync/calasans.json` are written against.

What to know:

* Every page names this site as the original. This came with the December 30 change and replaces the December 29 copy mark, so `--original` no longer changes anything.
* Nothing on this site links to detroitfight.com or to the Detroit Fight Company Google listing. Keep it that way.
* The name Detroit Fight Company stays only where a sentence is true of the gym and not of the academy: the boxing, Muay Thai and MMA classes, the building, the Step Up For Students listing, the legal entity, the text message consent lines and the gym's social accounts. The rule is KEEP in `sync/calasans.py`. Pages about the gym itself keep their own text (GYM_PAGES).
* The crest is the artwork from the print shop's proof for the September 2026 shirt order, the same crest as on the front door (see `sync/tools/crest.py`; `sync/tools/marks.py` makes the share image and icons from it). Calls go to the academy's own number, (689) 232-4004 (PHONE_TO), bought on December 30, 2026; texts go to the shared texting line that stage one sets. Still owed by the owner: the property manager's word on suite #207 (SUITE_NEW).
* `sync/tools` holds the two helpers that made the files in `sync/assets`. They are not part of the build.
* No page on either site may say UFC (owner, December 29, 2026). No membership price on the site.
