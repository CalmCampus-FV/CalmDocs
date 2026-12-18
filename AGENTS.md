# AGENTS.md

CalmDocs holds the generated PDFs of CalmCampus and the CalmCampus privacy policy, and serves them at docs.calmcampus.app from its own Vercel project. Read [README.md](README.md) for the layout, the build, and how to add a document or make a new version.

- Never edit a PDF in `public/`: change `docs/<name>/`, run `scripts/build-docs.sh`, look at every page, and commit the PDF with its source. Vercel does not build PDFs.
- The address of a document (`/<name>.pdf`) never changes. A new version replaces the file.
- `archive/` is never served and never linked. Versions 1.0 and 1.1 of the dossier are superseded.
- The research behind the dossier (`research/index.csv`, `NOTES.md`, `research_log.md`) lives in CalmWeb. Refer to it, don't copy it. Every claim, number and citation in the dossier must trace to a row in that `index.csv`.
- The privacy policy is `public/privacy/index.html`, `public/fr/privacy/index.html` and `public/nl/privacy/index.html`, at docs.calmcampus.app/privacy/. It is the policy of the iPhone app (App Store Connect links to it), calmcampus.app, docs.calmcampus.app, the demos (uni., biz.) and the forms (form.), and every statement in it must match the code of CalmCampus (the iOS app), CalmUni, CalmBiz, CalmForms and CalmWeb. When one of them changes what it reads or stores, or a new provider handles data, update the policy first, in all three languages, and change the date at the top, in the last section and on the three index pages. calmcampus.app/privacy/ redirects here (CalmWeb `vercel.json`): keep this address.
- Index pages and the privacy pages: plain HTML and `public/assets/docs.css`. No JavaScript, no `<style>` or `style=""`, nothing from third parties, no trackers or analytics. Change English, French and Dutch together, in natural, plain language.

## Wording rules

For every public string: the index pages, the PDFs and the README.

- CalmCampus is a student prototype with no pilot (none done or planned), no results, no partnerships and no customers.
- Never say it detects, diagnoses, spots, predicts or prevents anything, and never use "early" about the app. Never say it helps people seek help.
- If the user connects Apple Health, the app reads the types listed in the privacy policy and the data overview, only on the phone. Screen time is planned and not in the app: word it conditionally.
- The data overview (`docs/data-overview/`) must match the CalmCampus app code and the privacy policy. When the app changes what it reads or stores, update the policy first, then the overview. Its citations come from the research reports in the CalmCampus repo's `reports/`. Never add "no location", "no HealthKit", "no health data" or "we won't read" lines.
- The CalmTeams data overview (`docs/teams-data-overview/`) must match the CalmTeams app code (CalmCampus-FV/CalmTeams) and the CalmTeams privacy policy (`public/teams/privacy/`), in the same way. It names no company. When a change to the Apple Health set or the research reaches both apps, update both overviews.
- Always show the disclaimer.
- No em dashes or en dashes: use commas, colons, hyphens or "to".
- Findings and titles of cited studies may keep the studies' own wording.
- Names: Florian Braùn (with the ù) and Hélène David.

`scripts/check-wording.py` enforces part of this. Add a phrase to `scripts/wording-allowlist.txt` only when it is a study's finding or title, or says what CalmCampus does not do, and give the reason. Read the hits it only reports.

## Branches

Work on a branch and open the pull request into `main`. Don't add Co-Authored-By lines to commits.
