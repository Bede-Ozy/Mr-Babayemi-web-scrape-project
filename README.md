# Dealer Intelligence and Competitive Benchmarking Platform

This repository is the foundation for a public-source dealer/distributor
benchmarking project covering Bosch Professional, Hilti, Makita and Milwaukee
Tool in the 20 countries listed in `config/target_countries.json`.

## Current milestone

The client-facing application is being built over the preserved SQLite
database. Run 1 contains 586 clean records: 580 dealer listings and six
separately classified Makita company/distribution locations. The source
coverage is partial; no unverified company-country pair is treated as having
zero dealers. Bosch Australia's 131 records are a Sydney-area sample, while
Makita South Korea's 320 entries match that public directory's declared total.

The application reads completed runs without writing to the database and
supports run selection so future extraction runs can be added without
overwriting Run 1. Its dashboard and comparisons identify source limitations;
the interface does not claim complete national dealer inventories.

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

The repository is configured as a single Vercel project: FastAPI serves the
React build and the same-origin API. The root `main.py` exposes the ASGI app,
`.python-version` selects Python 3.14, and `vercel.json` includes the existing
SQLite database in the serverless function bundle.

1. In Vercel, choose **Add New → Project** and import
   `Bede-Ozy/Mr-Babayemi-web-scrape-project` from GitHub.
2. Set the **Root Directory** to the repository root (`./`), not `frontend`.
   Select or allow Vercel to detect the FastAPI/Python project.
3. Keep the **Install Command** at its detected default. Set the **Build
   Command** to:

   ```text
   npm --prefix frontend ci && npm --prefix frontend run build
   ```

4. Leave **Output Directory** unset; FastAPI serves the built `frontend/dist`
   assets and the SPA routes.
5. Add no environment variables for the default same-origin deployment, then
   click **Deploy**. Every push to `main` will trigger a production deployment.
6. Smoke-test `/`, `/stories`, `/data`, `/methodology`,
   `/api/health`, `/api/overview`, and the CSV/XLSX/SQLite download links.

The application is intentionally login-free and publishes the contents of
the tracked database to anyone with the deployment URL. The deployed API
opens SQLite read-only; Vercel's serverless filesystem is not a persistent
write target. To update the dataset, update the repository database through
the extraction workflow and redeploy. For live write/update workflows, move
to a managed persistent database before adding such behavior.

Run backend and extraction tests, then frontend checks:

```powershell
python -m unittest discover -s tests -v
npm --prefix frontend run typecheck
npm --prefix frontend run build
```

The API is read-only against `database/dealer_intelligence.sqlite`. The
SQLite download contains the full database, including raw observations and
run history. CSV and Excel downloads honor the selected run and active filters.

## Important limitation

This is a login-free platform by requirement. Anyone who obtains its deployed
URL will be able to access it; an unlisted URL is not security or access
control.
