# The tournament calendar and the pages of our own

`python3 sync/library.py` writes every page listed here. It runs at the end of `sync/sync.py`, and alone for the Monday refresh.

* `events.json` the dated events. `watchlist.json` what is postponed or has no day yet. `review.json` finds that are not certain: never on the site. `archive.json` past events. `events.last-good.json` the version before the last change. `CHANGELOG.md` every change. `sources.json` which organizer pages could be read, and when.
* `pages/<address>.<en|pt>.html` and `.json` the other pages. `links.json` one link on an existing page: the text it follows, and the html.
* `parts/` blocks a page pulls in with `{{include:NAME}}`. `assets/` is copied over the site as it is, `assets/api/camp.js` included: edit that one, not `api/camp.js`.
* `pt.json` Portuguese for the notes. A CHECK line names what is missing.
* `places.json` where every Florida town and ZIP code is, for the search by distance. `sync/tools/places.py` writes it, only by hand. Town data: GeoNames, CC BY 4.0, credited on the page; keep the credit.

## The search by city or ZIP code

A visitor types a city or a ZIP code, sets the miles to any number (owner, January 1, 2027: "setting it static at 30 miles is silly") and gets every event within that straight line. The box starts at 30 miles, in Portuguese at 50 km (`far` in `T`). Typing Florida gives the whole state. This page holds Florida only, so another state, USA, or a town it does not know gets a button that opens the same search on `/jiu-jitsu-tournaments-near-me`; Enter goes there directly for a state or USA. Two small letters such as "ga" are the start of Gainesville until the visitor presses Enter; "GA" in capitals is Georgia. Orlando has to return Kissimmee (owner, December 31, 2026). An event is measured from the middle of its venue's ZIP code when it has a `"zip"`, or else from the middle of its city. `library_test.py` fails when Orlando or 32801 does not return every Kissimmee event. A CHECK line names an event whose city is not in `places.json`: give that event a `"zip"`.

## The tournament rules pages

One page per organizer and one that compares them (owner, December 31, 2026). `rules/<address>.json` is the data of one page, `rules/techniques.json` the names and the order of the submissions, `../library_rules.py` writes the pages. Never edit the built html.

* A chart row is `["heelhook", "NNNY", "an optional note"]`: one letter per column. Y legal, N illegal, S legal with a limit (needs the note), G only in No Gi, g needs a gi. `"from"` says in words what "legal from this column on" means, for the comparison page.
* `"masters": {"same": "adults", "intro": "..."}` when the organizer gives Masters the adult list. Say so in the intro.
* Write only what the organizer publishes, in our own words. What it does not say is named as missing, never guessed. No advice on cutting weight.
* Dates of events are never written in these files. The pages take them from `events.json` and `watchlist.json`.

### The legal moves finder (owner, January 1, 2027)

At the top of `/jiu-jitsu-tournament-rules`. A visitor picks sex, Gi or No Gi, competition age and belt, and gets one chart of every move at every organizer. Code: `../library_finder.py`. The answers are worked out in the build, the page only looks them up.

* The moves come from the charts in `rules/<address>.json`. Change a rule there and the finder follows by itself.
* `rules/finder.json` says which column of which chart a person belongs to. Every mix of age, belt and style must match exactly one line in `"place"` or `"none"`. When an organizer changes its age groups, skill levels or column titles, change it here too: the build prints CHECK lines and writes no rules page until it fits.
* Two columns in one line means that the belt alone does not decide. Where they differ the chart says Limit, and a line in `"notes"` has to say what decides.
* `"unnamed"`: the moves an organizer does not name, and what its rules say instead. They count as legal (owner, January 1, 2027: "If unnamed it would be legal"), except in a division without any submissions, such as FUJI white belts ages 4 to 7. The page names them in one line above the chart. A new gap gives a CHECK line until it is added here. NAGA and the knee reap in adult No Gi: nagafighter.com says that all levels may apply virtually all other submissions (read January 1, 2027).
* `"over"`: one cell that needs a warning. Today: NAGA and the straight foot lock for white belts in Gi.
* Sex does not change the legal moves at any organizer (read December 31, 2026). It picks the weight classes.
* The address keeps the choice (`#chart=f.nogi.12.grey`), so a coach can send a parent the finished chart. Nothing about the visitor is stored. Analytics gets the event `rules_chart` with the style and kids, adult or masters, never the age or the sex.

### The ways to the rules, and the phone menu (owner, December 31, 2026, 10:23 and 10:24 PM)
* `link_pages()` in `library.py` puts Tournaments and Rules in the top bar and in the phone menu, and the Resources row in every footer, the home pages included. A page with a footer but no place for the row gives a CHECK line.
* `rule_row()` is the row "Rules by organizer" at the top of both calendars. It names every file in `rules/` by itself.
* `MENU` in `library.py` is the look of the menu below 1280 px: two columns, so everything fits on an upright phone without scrolling. On the owner's iPhone the one column list did not scroll and Free Trial could not be reached. A new menu link makes the list longer: look at it at 375 by 553 before it goes live. Safari itself could not be tested here, only Chrome.

### The rules check

A scheduled task reads every address in `"sources"` and compares it with its `"mark"` (version, file name, number of pages, last change).

* Nothing changed: set `"checked"` to the day, build, test, publish.
* A file, a date or a version changed: read the whole rule set again, change the data and the `"mark"`, write the change under `"new"` when it matters to a competitor, and put it on a branch for the owner to approve. Charts that are pictures are read by eye, twice.
* A page that does not open keeps its old `"checked"` date. After 45 days the build prints a CHECK line.
* In January the birth years in the kids tables of the IBJJF move by one.

## Pages about one event (owner, December 31, 2026: "A page for each big Florida event", Pans first)

* `pages/ibjjf-pans.<en|pt>.html` and `.json`. The address has no year on purpose: next year the same page is rewritten for the next event, so it keeps its links and its place on Google.
* `"event"` in the `.json` is the id in `events.json`. With it the name of that event on the calendar, and in the short lists on other pages, opens our page. The Registration page button still goes to the organizer. `"teaser"` is the line under the name.
* `"facts"` is the start, the end and the registration deadline the page was written for. When the Monday refresh changes one of them the build prints a NOTE line: correct the page in both languages, then `"facts"`. It also prints one when the event is over. A NOTE line does not hold back the refresh, so put it in the report.
* `"faq"` writes the questions on the page (`{{faq}}`) and the FAQPage data. The SportsEvent data comes from `events.json`.
* `{{days:ibjjf-pans-days}}` is the grid of who fights on which day. Its data is `parts/ibjjf-pans-days.json`, one line per division. Source: the IBJJF pre schedule page, which the IBJJF updates as people register. Read it on Mondays from February on. On March 15, 2027 the final schedule replaces it: change the data, the sentence above the grid and its date.
* The class times on the page are the ones of `schedule.html` for the week of March 15, 2027. A schedule change means editing them here too.
* Parking and bag rules come from ohpark.com. Read them again in March.

## The summer camp page (owner, December 31, 2026: no dates yet, a page for inquiries)

* `/summer-camp` and `/pt/summer-camp`. The page says plainly that weeks, hours, ages and price are not set. When one is decided, move it from "Not Set Yet" to "Set", change the matching answer in the `.html` and in the `ld` of the `.json`, in both languages, and the `llms` line.
* The ten weeks on the form are the Seminole County school break, not camp dates. They are in both pages and in `assets/api/camp.js`: change them together.
* The form posts to `/api/camp`, never to the trial webhook (that one texts "What day works best for your first class?" and opens a free trial lead). It saves the parent in HighLevel with the tag "summer camp inquiry", a note with the answers and a task for Sean. It sends no text or email. In Analytics it counts as `camp_inquiry`, not as a lead.
* No `Event` data until there are real dates. `/camp` and `/kids-camp` forward to the page (`forwards()` in `library.py`).

## The weight class search, the gi size charts and the national tournament search (owner, January 1, 2027)

* `/jiu-jitsu-weight-classes` (`library_weights.py`). A visitor types a weight and gets the class at all eight organizers. It reads the weight tables of the rules files and the `"weight"` lines of `rules/finder.json`, nothing else, so a corrected table corrects the search. A seventh value on a `"weight"` line names the class above the last column (IBJJF kids: "Ultra Heavy"). No advice on making a weight: the page only says how far a weight is under the limit.
* `/bjj-gi-size-chart` (`library_sizes.py`, data in `sizes.json`). One chart per brand and cut, each read on the brand's own site, never on another blog. Ranges are written `5'7" to 5'10"` and `170 to 190`, open ends `140 and under`, `240 and up`, `Up to 110`, `Under 3'`. The size finder is made from the same rows. A chart that is only a picture goes in `"missing"` with the link to the brand's page. No hyphen in any text: the build prints `CHECK: SIZES` and keeps the last good page. After 120 days the build asks for the charts to be read again: read each brand page twice, correct the rows, then `"checked"`.
* `/jiu-jitsu-tournaments-near-me` (`library_us.py`). The search takes a town or ZIP code with any number of miles (buttons in `RADII`, or the box), a state by name or two letters, or USA (owner, January 1, 2027). New York and Washington are read as the cities, with a button for the state. The address keeps the search: `#near=NAME&r=MILES&at=LAT,LON`, `#state=TX`, `#usa`, and `#q=TEXT&r=MILES` for a text that the page still has to look up. The Florida calendar links with these, so keep them the same in both files. The list is the Florida calendar's events plus `events_us.json`, the other states. The Florida calendar, its page and its tests never read the second file. An event there needs `id`, `source`, `org`, `title`, `start`, `end`, `city`, `state`, `url` and `evidence`; `zip` when the organizer prints the venue address; `place` when the organizer's name for the town is not the town's name ("Bossier" is Bossier City). The build finds where each event is and prints `CHECK: US` for one it cannot place.
* The national lists are refreshed with `python3 sync/library.py refresh-us harvest.json`: `{"sources": {"naga": {"ok": true, "note": ""}}, "events": [{"source": "naga", "id": "...", ...}]}`. The sources are the keys of `"sources"` in `events_us.json`: NAGA events page, AGF tournaments page, IBJJF calendar page (its list needs a few seconds to appear), JJWL home pages for adults and youth, and Smoothcomp. A list that did not load or gave nothing changes nothing. An event that is gone from a list stays until its day has passed, with `missed` counted up. Events in Florida are left out: they belong to the Florida calendar. The date on the page moves only when every list was read.
* The same rule as in Florida: an event goes on the list only when the organizer's own page shows its name, its day and its town. Ids: `smoothcomp-` and the number for an event with a Smoothcomp address, else the organizer, the town or name and the year and month (`naga-dallas-2027-02`, `ibjjf-dallas-winter-2027`).
* Smoothcomp (owner, January 1, 2027: "Why doesn't the national search include JJWL and everything else on Smoothcomp?"). Most organizers are only there: Grappling Industries, FUJI BJJ, NEWBREED, Grappling X, Tap Cancer Out and about 70 more. It needs a browser on a computer, the web reader cannot open it. One page holds every coming event in the United States, `https://smoothcomp.com/en/events/upcoming?countries=US`. The top of `../library_smoothcomp.py` has the one line to run on it. Save the rows, run `python3 sync/library_smoothcomp.py rows.json harvest.json`, read its LEFT OUT and NO STATE lines, then `refresh-us`. Never open its single event pages by script: a bot check guards them, and it stays closed to us.
* `smoothcomp_us.json` keeps what a person decided: `"skip"` with the reason (clinics, private events, shows), better `"titles"` and `"towns"`, and the names of organizers. Look at the titles of new events once before they go live.
* The town of a Smoothcomp event is often only the big city in its name: "NAGA Detroit" is in Wayne, "FUJI BJJ Atlanta" can be in Marietta. `library_smoothcomp.py` prints `THE VENUE IS n MILES FROM` for each of these. Put the pin in https://geocoding.geo.census.gov/geocoder/geographies/coordinates (x is the longitude), read "Incorporated Places", and write the town in `"towns"`. That stays, whatever the list prints later. Write the printed city there too when it is right, so that the note stops. An unincorporated place gets the town of its ZIP code.
* `"rough"` in the same file: pins that are only the middle of a town. They get no map link.
* An event that two lists have stays one entry, the one that came first. Its other ids are in `"also"`. `"at"` is the venue itself, so the distance is measured from the hall and not from the middle of the town.
* The page shows 40 tournaments at a time (`FIRST`) with a button for more. All of them are in the html.
* Where a town or a ZIP code is: `assets/calendar/us`, ten files of ZIP codes and 26 of towns, written by `sync/tools/places_us.py` (GeoNames towns, CC BY 4.0, credited on the page; Census Bureau ZIP code centers). The page loads one of them per search. `plain()` in `library_us.py`, in the tool and in the page's script must stay the same: it is how "St. Charles" finds "Saint Charles".

## The tabs over the tournament tools (owner, January 1, 2027)

* Tournaments, My Weight Class, Rules for Me: one row (`tabs()` in `library.py`, `.tl` in `modern.css`) right over the tool on both calendars, the national list, `/jiu-jitsu-weight-classes`, `/jiu-jitsu-tournament-rules` and the eight organizers. They are links to three pages, not hidden panels, so each keeps its own address, title and place in Google. Not in the main menu: that one is for classes.
* A tab opens the next page with the row at the top of the screen. The Tournaments tab goes back to the list the visitor came from, also the national search with its town, or the Portuguese calendar.
* What is picked on one tool (sex, Gi or No Gi, age, belt, weight) is picked on the other: `ME` in `library.py`, in `sessionStorage`. It stays in that browser tab, is never sent anywhere and is gone when the tab is closed.

## The Monday refresh

One scheduled task writes, no other. It makes a harvest file and runs `python3 sync/library.py refresh harvest.json`:

    {"sources": {"smoothcomp": {"ok": true, "note": "all of Florida, 12 months"}, "ibjjf": {"ok": false, "note": "page did not load"}},
     "events": [{"source": "smoothcomp", "id": "smoothcomp-36362", "org": "FUJI BJJ", "title": "...", "start": "2027-01-09", "city": "Kissimmee", "state": "FL",
                 "url": "https://fujibjj.smoothcomp.com/en/event/36362", "confirmed": true}]}

* The id of a Smoothcomp event is `smoothcomp-` and the number in its address. For an event that is already listed only `source`, `id` and what changed are needed. An event that was seen and did not change still goes in, so its checked day moves.
* **Every event needs the address of its venue** (owner, January 1, 2027: "I don't think the calendar is getting the addresses of the tournaments right for most of the tournaments."). Give all four: `"venue": "Kissimmee Middle School, 2410 Dyer Blvd"` (the hall, a comma, the street with its number), `"city"` (the town the hall is in, not the big city in the event's name), `"zip"`, and `"at": [28.31736, -81.43838]` (the pin of Smoothcomp's list, `location_lat` and `location_long`, five decimals). The page prints them as one line that opens a map, and the calendar files carry them.
* Where to read an address: the organizer's own page for the event, or the site of the hall. Never guess one from the pin. Then compare: the street and the pin must be less than half a mile apart (https://geocoding.geo.census.gov answers with the coordinates of an address). When the two do not fit, open both pages.
* Without a published address leave `"venue"` empty and give only `"at"`. The town then opens the map at the pin and the page says "Ask the organizer for the address." Each refresh prints `NO STREET ADDRESS` for these: look again every week.
* A list that prints less than we know never replaces an address: the big city, or the hall without its street, are ignored. Another hall is taken, and then the old street, ZIP code and pin go.
* An event that `watchlist.json` has as postponed is left out, also when its organizer's list still shows a day. Take it off the watchlist first.
* `confirmed` is true only when the organizer's own page shows the name, the day, the city and that it is Jiu-Jitsu or submission grappling. Everything else goes in without it and lands in `review.json`.
* A source that did not load is `"ok": false`. Its events stay as they are. A source with `"ok": true` and no events counts as failed when events were expected.
* A source with `"optional": true` in `sources.json` does not hold back the "last full check" date at the top of the page. Every other source must be read for that date to move.
* A cancellation is only `"status": "cancelled"` from the organizer's page. An event that is missing from a list is never cancelled by itself.

`python3 sync/library_test.py` checks all of this on a copy: an outage, a new date, duplicates, bad data and a second run.
