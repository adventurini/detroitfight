# The tournament calendar and the pages of our own

`python3 sync/library.py` writes every page listed here. It runs at the end of `sync/sync.py`, and alone for the Monday refresh.

* `events.json` the dated events. `watchlist.json` what is postponed or has no day yet. `review.json` finds that are not certain: never on the site. `archive.json` past events. `events.last-good.json` the version before the last change. `CHANGELOG.md` every change. `sources.json` which organizer pages could be read, and when.
* `pages/<address>.<en|pt>.html` and `.json` the other pages. `links.json` one link on an existing page: the text it follows, and the html.
* `pt.json` Portuguese for the notes. A CHECK line names what is missing.
* `places.json` where every Florida town and ZIP code is, for the search by distance. `sync/tools/places.py` writes it, only by hand. Town data: GeoNames, CC BY 4.0, credited on the page; keep the credit.

## The search by city or ZIP code

A visitor types a city or a ZIP code and gets every event within 30 miles in a straight line (owner, December 31, 2026: Orlando has to return Kissimmee). An event is measured from the middle of its venue's ZIP code when it has a `"zip"`, or else from the middle of its city. `library_test.py` fails when Orlando or 32801 does not return every Kissimmee event. A CHECK line names an event whose city is not in `places.json`: give that event a `"zip"`.

## The Monday refresh

One scheduled task writes, no other. It makes a harvest file and runs `python3 sync/library.py refresh harvest.json`:

    {"sources": {"smoothcomp": {"ok": true, "note": "all of Florida, 12 months"}, "ibjjf": {"ok": false, "note": "page did not load"}},
     "events": [{"source": "smoothcomp", "id": "smoothcomp-36362", "org": "FUJI BJJ", "title": "...", "start": "2027-01-09", "city": "Kissimmee", "state": "FL",
                 "url": "https://fujibjj.smoothcomp.com/en/event/36362", "confirmed": true}]}

* The id of a Smoothcomp event is `smoothcomp-` and the number in its address. For an event that is already listed only `source`, `id` and what changed are needed. An event that was seen and did not change still goes in, so its checked day moves.
* `"zip"` is the ZIP code of the venue, when the organizer's page shows the full address. It matters most in Tampa, Jacksonville, Orlando and Miami, where the venue can be far from the middle of the city.
* `confirmed` is true only when the organizer's own page shows the name, the day, the city and that it is Jiu-Jitsu or submission grappling. Everything else goes in without it and lands in `review.json`.
* A source that did not load is `"ok": false`. Its events stay as they are. A source with `"ok": true` and no events counts as failed when events were expected.
* A source with `"optional": true` in `sources.json` does not hold back the "last full check" date at the top of the page. Every other source must be read for that date to move.
* A cancellation is only `"status": "cancelled"` from the organizer's page. An event that is missing from a list is never cancelled by itself.

`python3 sync/library_test.py` checks all of this on a copy: an outage, a new date, duplicates, bad data and a second run.
