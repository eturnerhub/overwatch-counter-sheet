# Overwatch Counter Sheet

A phone-first Overwatch helper to use during a match. Fan-made, free and ad-free.

**Live app:** https://eturnerhub.github.io/overwatch-counter-sheet/
On Android, open it in Chrome and choose **Add to Home screen** (or **Install app**). It works offline after the first visit.

## What's in it

| Tab | What it does |
|---|---|
| Team | Pick both teams (and bans) by scoreboard slot; see counter swaps for each slot, best first. |
| Coach | A game plan for your lineup: kill order, when to go and when to back off, and a card per hero. |
| Heroes | Every hero: how to play (abilities in order, real combos), perks with pro pick rates, and counters, pairings and maps. |
| Comps | How to spot poke, brawl and dive, and what to run into each. |

All numbers are **5v5 Role Queue, console (controller), Americas**.

## How the data stays fresh

A GitHub Action (`.github/workflows/pages.yml`) runs every **Monday at 11:23 UTC**:

1. `scripts/fetch_blizzard.py` pulls win and pick rates from Blizzard's hero stats page (every rank and map, controller, Americas).
2. `scripts/fetch_counterwatch.py` pulls counter ratings and best-duo partners from Counterwatch.
3. `scripts/build.py` puts them into `src/template.html` and writes `app/index.html`.
4. The new numbers are committed and `app/` is deployed to GitHub Pages.

Each fetch script checks that every hero came back complete. If a site is down or its layout changed, the run fails and the old numbers stay up. To refresh right away: **Actions → Refresh data and deploy → Run workflow**.

What the weekly job does **not** update (these need a hand edit to `src/template.html`):

* Patch notes and anything a patch changes in the text: tips, combos, ability lists, the Coach's notes.
* New heroes. If the data has a hero the sheet doesn't, the build leaves them out and says so in the run summary.
* Perks and pro perk picks (`PERKS` in the template).

## Layout

```
app/            what GitHub Pages serves: index.html (built), manifest, offline worker, icons
src/template.html   the page, with __BZ__, __M__, __SYN__ and date slots for the weekly data
data/           blizzard.json, counterwatch.json, updated.json (dates of the last pull)
scripts/        fetch_blizzard.py, fetch_counterwatch.py, build.py
```

**Edit `src/template.html`, never `app/index.html`**, then run `python3 scripts/build.py`. Pushing to `main` deploys.

## Sources

* Win and pick rates: [Blizzard hero stats](https://overwatch.blizzard.com/en-us/rates/)
* Counter ratings and best duos: [Counterwatch](https://www.counterwatch.gg/stats/overwatch/counters)
* Hero kits and perk text: Blizzard's hero pages via [OverFast API](https://overfast-api.tekrop.fr/)
* Ability details used for combos: [Overwatch Wiki](https://overwatch.weirdgloop.org/w/Heroes)
* Pro perk picks: [OWTICS](https://owtics.gg/)

Not affiliated with or endorsed by Blizzard Entertainment. Overwatch is a trademark of Blizzard Entertainment, Inc. No official hero portraits or art are used.
