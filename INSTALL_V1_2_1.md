# Chosen Few Hall of Fame v1.2.1 — Newspaper Archive Fix

This is an incremental update for your working v1.2 repository.

## What's included

- Seven original approved-iteration newspaper PDFs, unchanged: inaugural issue (through Week 7), and Weeks 9, 10, 11, 12, 13, and 14. Where several versions were saved, the most recently revised/final version was chosen; exact duplicate copies omitted. No separate Week 8 edition was located.
- Real front-page cover thumbnails and a latest-issue feature, direct Read PDF and Download PDF actions.
- Newspaper library is the default Media Center tab. Newspaper Data Center remains separate: PDF research packets plus text for ChatGPT. Machine-readable JSON endpoints remain available for integration, but no JSON download buttons clutter the page.
- A discovery script indexes actual PDF filenames automatically, and generates optional research packet PDFs from existing Markdown. Your Sleeper updater, existing data and scheduled refresh times are untouched.

## Install

1. Open GitHub Desktop and select your existing Chosen Few Hall of Fame repository.
2. Fetch origin and Pull origin if offered. Extract the v1.2.1 ZIP.
3. Copy the CONTENTS of the extracted folder into the existing repo root, merging folders. Only index.html and .github/workflows/update.yml are replacements. scripts/newspaper_archive.py and newspapers/2026 are new additions.
4. Compare any existing files in newspapers/2026 before overwriting; if you have already published a different PDF with the same filename, keep the intended official edition. The supplied originals are actual saved copies.
5. Review GitHub Desktop changes. Do not delete or replace data/league.json, data/manual.json, data/rivalry_notes.json, config.json, scripts/update.py or scripts/media.py.
6. Commit "v1.2.1 Newspaper archive and PDF downloads" and Push origin.
7. Open GitHub Actions. Verify the push deploy succeeds and "Index published newspapers and render PDF data packets" reports 7 editions (or more if you've added your own), then open Media Center on the site. Click Read PDF and Download PDF to verify.
8. Optional: Run Refresh league and publish manually to check the complete pipeline. The Tuesday and Wednesday schedule stays the same.

IMPORTANT: Your repository and Pages site are public. By committing the historical newspaper PDFs you are publishing their contents to the public internet. Review the editions first; if any should remain league-private, remove them from the extracted newspapers folder before copying or use access controls appropriate to your league. Do not publish private notes or conversations without permission.

## Weekly production

1. After the collector finishes a week, go to Media Center > Newspaper Data Center.
2. Read the packet PDF or download the text file to attach to the newspaper chat. PDFs are research packets, NOT completed newspaper editions. Add extra league stories, jokes and commissioner notes in chat as desired. Previous published editions are now available as design references in the newspaper library.
3. Once you approve the new newspaper PDF, save it to the repository's newspapers/SEASON/week-NN.pdf path, e.g. newspapers/2026/week-15.pdf.
4. Commit and push. The site finds the new file automatically, adds it to the cover gallery, and makes it the newest issue for that season. No manual JSON entry or website editing required. Optional thumbnail: save a same-named JPEG next to the PDF. When the runner has Poppler installed, the script can auto-render a thumbnail; otherwise it displays a clean issue placeholder with working links.

The newspaper remains created in ChatGPT and approved by you. There is no automatic publishing of AI-written stories or ChatGPT-to-GitHub file synchronization.

## Implementation and testing

Existing v1.2 statistics, rivalry center, player data, and archive scripts are unchanged. The workflow adds an optional ReportLab installation and a discovery/rendering step AFTER the original Save archive step, so PDF research artifacts and the catalog are deployed, not repeatedly committed to Git. If ReportLab is unavailable, the published PDF gallery and text research packets remain available; missing packet PDFs are omitted from the UI. Future PDFs in the current or upcoming season work when named as above. Existing manual external newspaper links are preserved in an additional-links panel.

Offline validation: all original PDFs copied byte-for-byte; 7 covers rendered; all 15 generated packet PDFs open successfully (14 individual weeks plus latest); Week 14 PDF rendered and visually inspected; archive links and original v1.2 navigation passed automated JS mock-DOM tests; adding a test Week 15 file automatically indexed an eighth issue, then removed it. No fake edition is included.

Live GitHub Pages rendering/download behavior and the newly added workflow step remain to be verified after installation. The update is not deployed by downloading the ZIP alone.
