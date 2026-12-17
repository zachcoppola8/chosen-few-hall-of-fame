# The Chosen Few Hall of Fame — Version 1.1

This is an **incremental update**, not a new repository. Keep the existing GitHub repository and website URL. The three replacement/addition files in this ZIP are:

- `index.html` — new responsive interface and profile features.
- `scripts/update.py` — existing Sleeper updater with additive player starter totals and transaction player-name lookup. The existing schedule, validation and archive commit/deploy workflow are unchanged.
- `data/profile_extras.json` — initial Week 14 MVP/player-name fallback from your original verified snapshot. A refreshed league.json takes priority. The fallback is used only if the league ID and finalized week match, so stale data is not presented as current.

**Do not replace or delete your existing data/league.json, data/manual.json, config.json or .github/workflows/update.yml.** They are intentionally not in this package.

## Install with GitHub Desktop on Windows

1. Open GitHub Desktop. Select chosen-few-hall-of-fame, then Fetch origin / Pull origin if available so that any automatic data refresh is downloaded first.
2. Right-click the downloaded ZIP → Extract All.
3. In GitHub Desktop choose Repository → Show in Explorer. Copy the contents of the extracted folder into that repository root. Choose Replace if Windows asks about index.html or scripts/update.py.
4. Check the Changes tab. You should see index.html, scripts/update.py, data/profile_extras.json and this instruction file. If league.json, manual.json, config.json or the workflow show changes caused by copying this update, stop and investigate before committing.
5. Enter commit summary: `Launch v1.1 Franchise and Interface Update`. Commit to main; Push origin.
6. In GitHub Actions wait for Refresh league and publish to finish. Open https://zachcoppola8.github.io/chosen-few-hall-of-fame/ and refresh (Ctrl+F5). The push itself deploys the existing data.
7. Optionally run the workflow manually to verify the new player summaries against the live API. If that run fails, the previous published site should remain available. Check the Actions log and send the failing step for troubleshooting.

If the archive has advanced beyond Week 14 since the supplied snapshot, the player MVP section will remain unavailable until a successful refresh with the new updater. This prevents displaying out-of-date data as current.

## What's new
- Seven grouped navigation sections, with contextual subnavigation.
- A landing page with actual standings, record spotlight and recent completed results.
- All ten franchise cards with record, scoring and achievement counts.
- Six manager profile subpages: Overview, Performance, Rivals, Front office, Passport, Honors.
- Weekly and cumulative scoring charts, league-relative scouting percentiles, player starter-point leader (statistical MVP), personal records, milestones, postseason and rivalry breakdowns.
- Twelve automatically evaluated season achievements with unlocking week where available.
- Comparison tools, sorted statistical leaderboards, searchable matchups, draft/transaction filters, and legacy archive sections.

## Methodology and limitations
- All displayed calculations use the selected season. Season-specific roster IDs are not presumed to identify the same manager across seasons. True career totals/ownership history are a future project.
- Titles and achievement criteria are provisional; statistical unlocks are computed from finalized data, not permanent manual awards, and may change after scoring corrections.
- Starter MVP means the player with the largest total fantasy points actually credited in regular-season starting lineups. This is not an official award or all-roster points.
- Scouting bars are percentile ranks relative to other managers within the selected season, ties share midpoint, and clutch is omitted with fewer than three close games. No invented trading or drafting ratings.
- Player names are derived from Sleeper's NFL directory; when unavailable, IDs are shown. No public full player directory, credentials, or personal account records are added.
- Postseason game statistics include consolation games. Bracket data identifies championship matches separately. Historical season and manual award content is unchanged.
- This package does not include a new championship result, awards, newspaper PDFs or Hall of Fame inductees that have not been officially recorded.

## Validation
- Re-ran the updated importer using the original Sleeper ZIP: every pre-existing league-data field matched version 1.0, including all 70 games, 190 picks, 117 completed transaction records, and the ten regular-season standings.
- JavaScript syntax check and automated render/interaction tests passed (mock DOM/canvas): all ten profiles, six profile sections, chart calculations, 45 pairings, 70 matchups, search, filters, comparisons and achievement unlocks.
- Live v1.0 was inspected. A local browser binary was not available, so the v1.1 visual layout, real-device rendering and scheduled live API/deployment remain to be confirmed after installation.

## Rollback
If necessary, use GitHub Desktop's History to revert the v1.1 commit, then push the revert. Do not reset or delete the repository or its historical data.
