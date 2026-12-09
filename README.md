# Dealer Intelligence and Competitive Benchmarking Platform

This repository is the foundation for a public-source dealer/distributor
benchmarking project covering Bosch Professional, Hilti, Makita and Milwaukee
Tool in the 20 countries listed in `config/target_countries.json`.

## Current milestone

Phase 1 reconnaissance remains incomplete, but extraction has begun at the
user's direction. The first run produced 586 clean records from five
company-country dealer listings plus six separately classified Makita
company/distribution locations. Bosch Australia's 131 records are a
Sydney-area sample; Makita South Korea's 320 listings match the public
directory's declared total. Most company-country pairs remain unextracted or
limited, so the data is not a complete country-wide inventory and no
unverified pair is treated as having zero dealers.

The database, raw observations, CSV/XLSX exports, 80-row extraction coverage,
quality report and execution log are documented in `HANDOFF.md` and
`reports/extraction_report.md`. No API backend, dashboard or frontend has
been built.

## Project documentation

- `AGENTS.md` — permanent instructions for coding agents.
- `PROJECT_BRIEF.md` — requirements and project scope.
- `PROJECT_STATUS.md` — progress and outstanding work.
- `HANDOFF.md` — continuation notes for another agent.
- `reports/` — reconnaissance findings and recommended methods.
- `exports/` — cleaned CSV files, coverage/limitations and Excel workbook.
- `database/dealer_intelligence.sqlite` — raw observations and clean records.

## Repository setup

The extraction script uses Python's standard library plus BeautifulSoup and
openpyxl. Install them with `python -m pip install -r requirements.txt`.
Run the focused checks with `python -m unittest discover -s tests -v`.

## Important limitation

This is a login-free platform by requirement. Anyone who obtains its deployed
URL will be able to access it; an unlisted URL is not security or access
control.
