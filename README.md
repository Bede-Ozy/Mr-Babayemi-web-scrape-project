# Dealer Intelligence and Competitive Benchmarking Platform

This repository is the foundation for a public-source dealer/distributor
benchmarking project covering Bosch Professional, Hilti, Makita and Milwaukee
Tool in the 20 countries listed in `config/target_countries.json`.

## Current milestone

The client-facing application is implemented over the preserved SQLite
database; the active priority is extraction. Run 1 remains unchanged at 586
clean records, Run 2 at 947, and the latest completed Run 3 contains 1,137
clean records: 989 dealer/distributor records, 142 Makita Thailand authorized
service points, and six separately classified company locations. Run 3 added
189 Bosch Professional Nigeria locator records and one Hilti authorized
importer/distributor profile. The Bosch Nigeria sample comes from 38
overlapping 100 km place searches; the locator exposes no national total or
pagination and is not a country-wide census.

Eight company-country pairs have dealer/distributor records; 72 pairs still
have no verified dealer/distributor records. The source coverage remains
partial, and no unknown pair is treated as having zero dealers. Bosch
Australia's 131 records are a Sydney-area sample, while Makita South Korea's
320 entries match that public directory's declared total. See
`reports/nigeria_discrepancy_report.md` for the Nigerian scrape discrepancy,
verified sources and limitations.

The primary client view is a country-first dealer comparison: select a
location, choose businesses, compare verified dealer/distributor counts, and
review the corresponding names, addresses, listing types and source links.
Download the cleaned dealer/distributor records as CSV using the selected
country and businesses. Service centres and company-owned locations are
excluded. Partial and unverified coverage is explained in plain language;
missing listings are not presented as proof that no dealers exist.

## Project documentation

- `AGENTS.md` — permanent instructions for coding agents.
- `PROJECT_BRIEF.md` — requirements and project scope.
- `PROJECT_STATUS.md` — progress and outstanding work.
- `HANDOFF.md` — continuation notes for another agent.
- `reports/` — reconnaissance findings and recommended methods.
- `exports/` — cleaned CSV files, coverage/limitations and Excel workbook.
- `database/dealer_intelligence.sqlite` — raw observations and clean records.
- `backend/` — read-only FastAPI endpoints and filtered downloads.
- `frontend/` — React, D3.js and Scrollama client application.

## Repository setup

Install the Python dependencies:

```powershell
python -m pip install -r requirements.txt
```

Install frontend dependencies once:

```powershell
npm --prefix frontend install
```

For local development, start the API and frontend in separate terminals:

```powershell
python -m uvicorn backend.main:app --reload
npm --prefix frontend run dev
```

Open `http://127.0.0.1:5173`. Vite proxies `/api` requests to FastAPI on port
8000. For a single-server production-style run, build the client and start
FastAPI; it serves `frontend/dist` when that directory exists:

```powershell
npm --prefix frontend run build
python -m uvicorn backend.main:app --host 127.0.0.1 --port 8000
```

## Deploy to Vercel

The root `vercel.json` configures two Vercel services in one project:

- `frontend` uses the `frontend/` directory, Vite, `npm run build`, and the
  `dist/` output. Its service-level rewrite sends client-side routes such as
  `/stories` and `/data` to the SPA entry point.
- `backend` uses the repository root (`.`), where `main.py`, `requirements.txt`
  and `database/` are located. The `main:app` entrypoint exposes FastAPI;
  `.python-version` selects Python 3.14 and the function configuration includes
  the SQLite database in its bundle.

The public `/api/*` rewrite targets `backend` before the catch-all sends other
paths to `frontend`. The original API path is preserved. The frontend calls
relative `/api/...` URLs, so no production API host or environment variable is
needed. `VITE_API_BASE` should remain unset for this same-origin setup; the
localhost proxy in `frontend/vite.config.ts` is for local development only.

1. In Vercel, choose **Add New → Project** and import
   `Bede-Ozy/Mr-Babayemi-web-scrape-project` from GitHub.
2. Keep the project **Root Directory** at the repository root (`./`) so
   Vercel reads this `vercel.json`. Do not change the frontend service root
   from `frontend` or the backend service root from `.`.
3. Keep the service build/install settings from `vercel.json` and the
   framework defaults. No environment variables or service bindings are
   required.
4. After authorizing a deployment, smoke-test `/`, `/stories`, `/data`,
   `/methodology`, `/api/health`, `/api/overview`, and the CSV/XLSX/SQLite
   download links. Also reload the deep links directly to verify SPA routing.

The application is intentionally login-free and publishes the contents of
the tracked database to anyone with the deployment URL. The deployed API
opens SQLite read-only; Vercel's serverless filesystem is not a persistent
write target. The current app has no API database writes, so the bundled
database is a read-only deployment snapshot. To update the dataset, update
the repository database through the extraction workflow and redeploy. For
live write/update workflows, a persistent database architecture would be
required before adding such behavior.

Run backend and extraction tests, then frontend checks:

```powershell
python -m unittest discover -s tests -v
npm --prefix frontend run typecheck
npm --prefix frontend run build
```

The API is read-only against `database/dealer_intelligence.sqlite`. The
SQLite download contains the full database, including raw observations and
run history. On `/data` (Data Centre), the Download Data section provides both
filtered and complete cleaned dataset exports in CSV and Excel (XLSX) formats
with dated filenames (`dealer_intelligence_filtered_YYYY-MM-DD.{csv,xlsx}` and
`dealer_intelligence_export_YYYY-MM-DD.{csv,xlsx}`), keeping missing source
fields blank. The comparison view also provides a dealer-only CSV for its
selected country and businesses.

## Important limitation

This is a login-free platform by requirement. Anyone who obtains its deployed
URL will be able to access it; an unlisted URL is not security or access
control.
