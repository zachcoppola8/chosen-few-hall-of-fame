# Chosen Few Hall of Fame — Version 1.2: Rivalry & Media Update

**Install into your existing repository, not a separate folder or new repository.** This is an incremental update. The original live league archive, manual awards, manager data, and settings are not included or overwritten by this ZIP.

## 1. Install with GitHub Desktop

1. Open GitHub Desktop, select **chosen-few-hall-of-fame**, click **Fetch origin**, then **Pull origin** if available. This brings any weekly collector updates down before editing.
2. Extract this ZIP. In GitHub Desktop select **Repository → Show in Explorer**.
3. Copy the **contents** of the extracted folder into the root of your existing repository. Allow Windows to merge the folders and replace these specific files when prompted:
   - `index.html`
   - `scripts/update.py`
   - `.github/workflows/update.yml`
   - New: `scripts/media.py`, `data/rivalry_notes.json`, `INSTALL_V1_2.md`
4. **Do not move the existing files into a backup folder or delete any existing root folders.** Keep `data/league.json`, `data/manual.json`, `data/profile_extras.json`, and `config.json` exactly where they are. If you already created a custom `data/rivalry_notes.json`, preserve it instead of overwriting it.
5. In GitHub Desktop review Changes. Do not commit unexpected archive deletions or changes. Enter commit summary **Launch Version 1.2 – Rivalry and Media Update**. Commit to main and Push origin.
6. In GitHub open **Actions → Refresh league and publish**. Wait for the push-triggered deployment, then open https://zachcoppola8.github.io/chosen-few-hall-of-fame/ and refresh.
7. **Important: manually run Refresh league and publish once** using Run workflow on main. This first full refresh fetches expanded player scoring and confirmed future fixtures, saves the archive and packets, and deploys the site. A push alone generates packets from whatever archival detail is already present, so some sections may be temporarily unavailable until this full refresh succeeds.
8. Verify **Refresh finalized data**, **Build rivalry center and newspaper packets**, **Save archive**, and **Deploy Pages** are all successful. On the site, check Competition → Rivalries and Media Center → Newspaper Data Center. The displayed finalized week should match Sleeper.

The recurring Tuesday/Wednesday 15:00 UTC schedule remains unchanged (10 AM EST / 11 AM EDT). GitHub cron may run late, and scheduled workflows can be disabled after extended repository inactivity. Check Actions if the finalized week becomes stale. The new workflow upgrades checkout to v5, setup-python to v6, and configure-pages to v6; it retains the known Pages deployment/upload major versions. Some transitive Node deprecation warnings may remain.

## 2. Weekly newspaper workflow

After the collector refresh completes, open **Media Center → Newspaper Data Center → Download text packet**. Attach that one Markdown file to the dedicated newspaper chat and add any commissioner notes, inside jokes, or specific editorial requests. The newspaper remains human/ChatGPT-written; this update does not auto-publish or use an AI API key.

Direct current packet URLs (available after successful deployment):
- https://zachcoppola8.github.io/chosen-few-hall-of-fame/data/newspaper/latest.md
- https://zachcoppola8.github.io/chosen-few-hall-of-fame/data/newspaper/latest.json

The text packet is intentionally designed to be readable in ChatGPT. Direct retrieval from the public GitHub Pages URL by ChatGPT is not yet verified; if it fails, download/upload the file instead. The JSON file includes full rivalry history, machine-readable scoring and rankings. All earlier weeks remain available in the packet archive on the site.

The newspaper maintains its recurring Stock Market, Rivalry Watch, Playoff Odds Movement, League Classifieds, and strength-of-schedule sections. Statistical highlights are candidate awards, not commissioner-confirmed annual awards.

## 3. Rivalries and Commissioner-controlled storylines

**Competition → Rivalries** features the upcoming verified matchup selected by historical intensity and stakes; other confirmed matchups are also shown. If Sleeper has not published upcoming pairings, the site explicitly says no verified fixture is available. No future scores are collected or used. The Head-to-head section preserves the existing season comparison and adds verified historical series. Historical storylines has searchable fact-based moments and manually recorded stories.

Edit `data/rivalry_notes.json` in a text editor to maintain manual storylines or override a featured matchup. For example (illustrative entries; do not add example facts as real history):

```json
{
  "identities": {
    "2026": {"1": "zach", "2": "eli"},
    "2027": {"4": "zach", "2": "eli"}
  },
  "featured_games": {"2026-W15": [6, 9]},
  "storylines": [
    {
      "season": "2026",
      "week": 14,
      "title": "Commissioner story title",
      "text": "Enter a verified league event here."
    }
  ]
}
```

The featured-game override is the season-and-week of the **upcoming game** and uses **that season's roster IDs**; it is accepted only if the fixture exists. Omit it to use automatic selection. The identity mapping is optional for the inaugural year; explicitly verify ownership before joining historical records in later seasons. Never assume a reused roster ID or a matching display name identifies the same person. The selected season's confirmed roster IDs are used to display prior meetings, and prior seasons are included only where both identities map.

After editing notes, commit and push; the media center regenerates from the preserved archive. **This repository is public: avoid recording private messages, credentials or sensitive personal information in notes.** Inside jokes or material intended only for ChatGPT can be provided directly in the newspaper chat.

## 4. Add completed editions to the newspaper library (optional)

Make a root folder named `newspapers` and copy a finished PDF there (e.g., `newspapers/2026-week-14.pdf`). Add an entry to the existing `data/manual.json` array named `newspapers` without removing its awards or inductions:

```json
{"season":"2026","title":"Week 14 Special Edition","details":"Playoff preview","url":"newspapers/2026-week-14.pdf"}
```

Alternatively put an authorized public https link in the `url` field. Do not publish PDFs on a public repository unless you want them public. Commit and push. The workflow copies the optional newspapers directory to GitHub Pages. The library is intentionally empty until actual edition links are added.

## 5. Calculation methodology and limitations

- **Rivalry intensity** is a provisional editorial index out of 100: experience = 6 points per meeting up to 30; series balance = up to 25 based on win difference relative to meetings; close games = up to 25 based on share of meetings within 10 fantasy points; confirmed championship bracket elimination/final meetings = 10 each up to 20. Legendary >= 85; bitter >= 65; building >= 35; ordinary below 35. Dominance and winning streaks are reported separately. The weekly selection adds 30 points for known championship-bracket stakes or 8 for adjacent regular-season standings. This is not a probability.
- Historical game stories use recorded scores and confirmed bracket data. A dynasty's rise/fall, trade fallout, personal rivalries and other non-statistical context require commissioner records or sufficient verified future seasons.
- Power ranking score weights season regular-season scoring percentile 60% and win-total percentile 40%. Tie ranks use midpoint. It is an editorial metric, not official standings or a predictive model.
- Playoff berth odds use 2,000 seeded simulations of remaining known regular-season fixtures, drawing each team's own completed weekly scores independently, then sorting by wins and points for. These are model estimates, not official Sleeper odds; it assumes standard wins/PF seeding and does not model injuries, projections or special commissioner/division rules. Model outputs require complete schedules and at least two weeks of scoring. Upon official bracket confirmation, berth odds become 100/0. Odds movement is percentage points versus the prior packet.
- Strength of schedule is mean regular-season scoring average of the opponents actually played, with repeat opponents counted per meeting. Postseason games do not alter regular-season ranks/strength metrics.
- Starter and bench player leaders use actual Sleeper scoring and submitted starting lineup. Bench points include nonstarting roster players with point data, not necessarily eligible lineup substitutions.
- Previous weeks are reconstructed from the saved archive where a contemporaneous packet was not captured. Reconstruction uses known finalized results only through that week, with the now-known future fixture schedule. It is labeled, not presented as historical predictions made at the time. A current-week packet saved by a refresh is preserved once the archive advances, rather than silently rewriting it; manual additions can appear in the latest packet but do not change frozen historical snapshots. Existing league.json still refreshes and reflects corrected scores independently.
- Championship bracket placement and consolation games are separate from verified elimination games. The automatic elimination designation assumes the collected single-week round format. In unsupported formats it reports unverified postseason rather than inferring.
- No credentials, complete user records or full NFL directory are stored. The publicly served JSON includes fantasy roster scores and manager names.
- This is tested against the original 2026 Week 14 Sleeper snapshot, not against the current live API or actual GitHub runner. Version 1.2 is not deployed by this ZIP. A browser executable failed to launch in the build environment; interface rendering and navigation were tested with JavaScript mock DOM, but real-device visual verification remains for installation.

## 6. Rollback

If needed, use GitHub Desktop History to revert **only the Version 1.2 installation commit**, then Push origin. Do not delete the repository or overwrite refreshed archive files. Generated packet files can remain as historical records. The older workflow will serve its original site layout. If the workflow changed or the revert conflicts with automatically generated files, stop and inspect the conflict before committing.
