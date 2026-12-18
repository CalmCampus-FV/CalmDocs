# CalmDocs

Generated PDFs and the privacy policy of CalmCampus, served at [docs.calmcampus.app](https://docs.calmcampus.app/) from their own Vercel project.

| Document | Address | Version |
| --- | --- | --- |
| Evidence dossier | https://docs.calmcampus.app/evidence-dossier.pdf | 1.2, December 2026 |
| Data overview | https://docs.calmcampus.app/data-overview.pdf | 1.1, December 2026 |
| Privacy policy (web page, EN, FR, NL) | https://docs.calmcampus.app/privacy/ | 14 December 2026 |
| CalmTeams privacy policy (web page, EN, FR, NL) | https://docs.calmcampus.app/teams/privacy/ | 15 December 2026 |
| CalmTeams data overview | https://docs.calmcampus.app/teams-data-overview.pdf | 1.0, December 2026 |

The privacy policy moved here from CalmWeb too, and calmcampus.app/privacy/ redirects to it. The dossier moved here from [CalmWeb](https://github.com/CalmCampus-FV/CalmWeb) (the website, calmcampus.app) after CalmWeb PR #86. The website links to the address above.

The research behind the dossier stays in CalmWeb: `research/index.csv` (one row per source), `research/NOTES.md` and `research/research_log.md`. The weekly check that every source still resolves runs there too.

## Layout

| Path | What |
| --- | --- |
| `docs/<name>/` | Source of one document: one HTML file, its CSS, fonts and images |
| `public/` | The site Vercel serves: the built PDFs, the index page and the privacy policies (`privacy/`, and `teams/privacy/` for CalmTeams) in English, French (`fr/`) and Dutch (`nl/`), and their assets |
| `archive/` | Old versions, never served. Versions 1.0 and 1.1 of the dossier are superseded: never link them |
| `scripts/build-docs.sh` | Builds every document, then runs the wording check |
| `scripts/check-wording.py`, `scripts/wording-allowlist.txt` | The wording check and the phrases it allows |
| `WEASYPRINT_VERSION` | The WeasyPrint version everyone uses, CI included |
| `vercel.json` | Static site, security headers, PDF headers |

## Build

```bash
brew install weasyprint poppler   # or: pip install "weasyprint==70.*", plus poppler for pdftotext
scripts/build-docs.sh
```

The build stops when `weasyprint --version` is not the one in `WEASYPRINT_VERSION`, because another version can lay out pages differently. To move to a new version, change that file, rebuild and look at every page.

**Commit the built PDFs.** Vercel does not build them, it only serves `public/`. On every pull request, GitHub Actions rebuilds them and fails when the text of a committed PDF differs from its source. The fresh PDFs are attached to the run.

## Add a document

1. Make `docs/<name>/` with one HTML file. Its address will be `/<name>.pdf`.
2. Run `scripts/build-docs.sh` and look at every page.
3. Add it to the three index pages (`public/index.html`, `public/fr/index.html`, `public/nl/index.html`) and the table above.
4. Commit the source and the PDF.

## New version of the dossier

1. Copy the current PDF to `archive/` with its version in the name: `cp public/evidence-dossier.pdf archive/evidence-dossier-v1.1.pdf`.
2. In `docs/evidence-dossier/dossier.html`, change the version in the `<title>`, the version and date on the cover, and the "Changes" box. In `dossier.css`, change the version and date in the page footer.
3. Change the version and date on the three index pages and in the table above.
4. Run `scripts/build-docs.sh`, look at every page, and commit the source and the PDF.

## Change the privacy policy

1. Change `public/privacy/index.html`, `public/fr/privacy/index.html` and `public/nl/privacy/index.html` together. The policy must match what the app, the sites, the demos and the forms really do (see AGENTS.md).
2. Change the date at the top and in the last section of each, on the three index pages and in the table above.
3. Run `python3 scripts/check-wording.py` and open the pages.

## Rules

The wording rules for everything public are in [AGENTS.md](AGENTS.md). Work on a branch and open the pull request into `main`.

Figtree and Caprasimo are used under the SIL Open Font License; the licence files are next to the fonts.
