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
