# Chosen Few Hall of Fame — Version 1.3: The Legacy Update

Incremental upgrade for the working Version 1.2.1 site. Your existing newspaper PDFs, historical statistics, rivalry notes, configuration, collector and GitHub Actions deployment schedule are preserved.

## Install with GitHub Desktop

1. Open GitHub Desktop, choose your existing Chosen Few Hall of Fame repository and click **Fetch origin**. If offered, click **Pull origin** before copying anything.
2. Extract this ZIP. Copy its **contents** (not the outer ZIP or an extra version folder) into the root of your existing repository.
3. Replace `index.html` and `scripts/media.py`. Merge the `data` folder to add the new `data/legacy.json` public awards archive. If you have already created a populated `data/legacy.json`, keep your populated copy instead of replacing it with the blank starter file. The installation guide is optional to commit.
4. Confirm GitHub Desktop shows only the intended index, media script, new legacy archive and optionally this guide. **Do not replace/delete** `data/league.json`, `data/manual.json`, `data/rivalry_notes.json`, `data/profile_extras.json`, `config.json`, `scripts/update.py`, `.github/workflows/update.yml`, or your `newspapers/` folder.
5. Commit with summary **Version 1.3 — The Legacy Update** and click **Push origin**.
6. In GitHub > Actions, wait for **Refresh league and publish** to succeed. The push run rebuilds the media data and deploys the site. Open the published website and refresh (Ctrl+F5 if necessary).
7. Open **Hall of Legends**. Check Hall of Champions, Awards Museum, Franchise Honors, Season Archives, Hall of Fame, Awards Data Center, and the preserved Hall of Shame.
8. Open **Media Center**. Check the published newspaper gallery and Newspaper Data Center. The latter now distinguishes playoff qualification from championship contention, including in new research packets.
9. If the season just finished, run **Refresh league and publish** manually once. That run actually refreshes finalized Sleeper data. The existing Tuesday/Wednesday scheduled refresh continues working without weekly manual uploads. If the final is not confirmed in the archived data yet, the crown remains pending until a refresh captures it correctly.

## What updates automatically

- Hall of Champions, runner-up, champion's bracket path and verified final score (where single-week round format and finalized scores can be matched).
- Season summaries based on completed matchups, standings, postseason status, records, and confirmed title results.
- Franchise trophy cases reflect confirmed championship records as they enter the archive.
- Awards Data Center shows statistical research for ceremony preparation (regular-season record, points, potential points, efficiency, trades, wins versus expectation, first/second segment scoring, streaks and close games). These are not a formula for award winners or a list of nominees.
- Newspaper Data Center and **new** research packets distinguish berth probability/qualification from actual championship elimination, champion and runner-up. Earlier captured packets are not retrospectively assigned outcomes they did not contain.
- The existing newspaper archive continues to discover new PDF editions as before.

## Ceremony publishing — only after official announcement

**This repository and its Pages site are public.** Never commit ballots, anonymous voter identities, private notes, unannounced winners, or secret ceremony results. Hiding an entry on the website is not a privacy safeguard; the underlying files remain accessible. Keep the ceremony planning and voting in a private chat or document until the results are officially announced.

The blank `data/legacy.json` is intentional. You can send the public award results and ceremony recap to ChatGPT after the ceremony, then receive an updated JSON file for that one annual commit. No weekly update is necessary for voted awards. Existing `data/manual.json` honors and inductions are retained separately.

### Public award data format

An award entry has:
- `season`: a season key from the league archive (e.g. "2026").
- `award`: one of the IDs below.
- `roster_id`: the recipient's **numeric roster ID in that season** (not necessarily the same as another season).
- `announced`: true — save only publicly announced results.
- `citation`: optional public explanation.

Supported IDs:

| ID | Recognition |
|---|---|
| executive | Executive of the Year |
| president | President's Trophy |
| coach | Coach of the Year |
| comeback | Comeback Manager of the Year |
| people | People's Champion |
| villain | Villain of the Year |
| choke | Choke of the Year (proposed; only add if formally approved and announced) |
| legacy | Legacy Award (not necessarily every season) |
| dynasty | Dynasty Crown (not eligible in 2026/Season 1) |

League Champion does not need a manual entry; it is populated from a confirmed championship. The President's Trophy and other statistical awards are **not** inferred from ranks, because award criteria must be commissioner-confirmed. Multiple awards per manager are supported. If multiple publicly confirmed recipients share an honor, each may have an entry. Exact duplicate entries for the same manager/award/season count once.

For Hall of Fame inductees, add public entries under `inductions` with `season`, `roster_id`, `announced: true`, `title` (induction title) and optional `citation`. Inductions remain separate from annual awards.

For season history under `seasons`, add a year-keyed object with any of `title`, `summary`, `moment` (Moment of the Year), `moment_detail`, `ceremony` (public recap) and `photo` (optional path, e.g. `newspapers/2026/season-photo.jpg`). Only publish a photo with permission. Existing deployment already publishes the newspapers folder, so no workflow change is necessary. Moment of the Year is a ceremony archive item rather than a voted award by default.

## Future seasons / career history

The season selector and season archives display seasons already collected by the existing updater. Follow the existing collector/configuration process when the next season's league ID is created. For career trophy cases, explicitly link the correct manager/franchise identity using the existing `data/rivalry_notes.json` identities mapping (season -> roster ID -> stable string identity). Assign the same string only to an actually verified continuing identity. A reused roster number alone never establishes continuity; ambiguous mappings are ignored in the trophy cases.

## Validation and limitations

- Syntax-checked JavaScript and Python; offline mock-DOM tests covered all original sections, all ten manager profiles, rivalry pages, newspaper gallery and all new Hall of Legends pages.
- Tested pending championship, synthetic finalized championship, semifinal elimination, historical cutoff, duplicate awards, non-public results excluded from rendering, Season 1 Dynasty Crown exclusions, and mapped/unmapped/ambiguous future-season identities. Synthetic fixtures were used only for tests and are **not included** in this package.
- Rebuilt media packets and all 15 research PDFs on the archived Week 14 test snapshot; seven existing newspaper issues remained discoverable. Your current Week 15 and any later PDFs are not in the package and will remain in your repo.
- Real-browser layout and live GitHub deployment could not be tested locally. Please verify on the actual website after installation. The working archive isn't included here; the current statistics come from your own repository.
