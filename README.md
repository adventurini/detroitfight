# winterspringsjiujitsu.com

The website of Calasans Brazilian Jiu Jitsu, the Jiu-Jitsu academy at 1425 Tuskawilla Rd #207, Winter Springs, FL. Never merge this branch into main: main is detroitfight.com.

Nothing at the root is edited by hand. `sync/sync.py` writes all of it, in three stages:

1. Stage one copies the detroitfight.com code and rewords it sentence by sentence (`sync/rewrites.json`), as before.
2. Stage two (`sync/calasans.py`, owner's instruction of December 30, 2026) turns that copy into the Calasans site: the name, the Calasans Brazilian Jiu Jitsu crest in place of the Detroit Fight Company logo, no boxing or Muay Thai pages, six coaches, suite #207, map links by coordinates, and a page about Claudio Calasans (`sync/pages`). It also copies `sync/assets` over the site: the share image, the icons and three photos with the wall logo taken out. Sentences that need their own wording are in `sync/calasans.json`, per page: the stage one sentence first, this site's sentence second.
3. Stage three (`sync/jiujitsu.py`, owner's instruction of December 30, 2026: "We need to put a schedule on the site that's just the jiu jitsu schedule") makes the site Jiu-Jitsu only. Its wording lives in `sync/jiujitsu.json`: what each sentence, heading, title and description becomes, in English and Portuguese, and the short list of texts that may still name another sport or the gym. The top of `sync/jiujitsu.py` explains the file.

After any change on detroitfight.com:

1. `git fetch origin && python3 sync/sync.py --launch`
2. Read what it prints. NO MATCH means a sentence changed on detroitfight.com. Write a new swap for it in the file the line names (`rewrites.json` for stage one, `calasans.json` or `jiujitsu.json` for a line that starts with CHECK). CHECK: LEFT means a text still names boxing, Muay Thai, kickboxing, MMA or Detroit Fight Company: give it a rule in `jiujitsu.json`, or put it on the allow list there if it is a coach's own record. The build is clean when it prints no CHECK line.
3. Commit and push. This branch is attached to winterspringsjiujitsu.com in the detroitfight Vercel project, so a push goes live on that address.

`--copy-only` stops after stage one. That is the text the swaps in `sync/calasans.json` are written against. The rules in `sync/jiujitsu.json` are written against the page as stage two leaves it: run the build with `JJ_DUMP=/some/folder` to get a copy of every page at that point.

What to know:

* Every page names this site as the original. This came with the December 30 change and replaces the December 29 copy mark, so `--original` no longer changes anything.
* Nothing on this site links to detroitfight.com or to the Detroit Fight Company Google listing. Keep it that way.
* This is a Jiu-Jitsu site. No page, class row, form option, title or description offers boxing, Muay Thai, kickboxing or MMA, and the pages for them are gone (`REMOVED` in `sync/calasans.py` says where each old address lands). The schedule is the Jiu-Jitsu classes only, as a table. The gym's live Gymdesk schedule is not on this site because it shows every class in the building, so the pages say to text to ask which classes are No Gi in a given week.
* The name Detroit Fight Company stays in five places only: the legal pages and the line that says who operates the academy (Detroit Fight LLC), the text message consent lines under the trial forms (the name registered with the phone carriers), the Step Up For Students instructions (the name parents search for), and one line on the membership page that says the membership also covers the gym's other classes. Coach biographies and the guides that compare martial arts may name other sports.
* The crest is the artwork from the print shop's proof for the September 2026 shirt order, the same crest as on the front door (see `sync/tools/crest.py`; `sync/tools/marks.py` makes the share image and icons from it). Calls go to the academy's own number, (689) 232-4004 (PHONE_TO), bought on December 30, 2026; texts go to the shared texting line that stage one sets. Still owed by the owner: the property manager's word on suite #207 (SUITE_NEW).
* `sync/tools` holds the helpers that made the files in `sync/assets`. They are not part of the build. `gold.py` painted the gym's marks off two photos (a gi and a pair of gi pants); the lobby photo with the wall logo is not used.
* Hours are the gym's hours and are copied as they are: Monday to Friday 6:00 AM to 9:00 PM, Saturday 10:00 AM to 12:30 PM (owner, December 30, 2026, after a build that ended the weekdays at 8:00 PM with the last Jiu-Jitsu class). Do not shorten them.
* Gi and No Gi days are not on the schedule (owner, December 30, 2026). The pages say to text to ask.
* No page on either site may say UFC (owner, December 29, 2026). No membership price on the site.
