# Agent Instructions

## Project objective

Build a professional, evidence-based dealer intelligence and competitive
benchmarking platform for Bosch Professional, Hilti, Makita and Milwaukee Tool.
The scope is limited to the 20 countries in `config/target_countries.json`.
Read `PROJECT_BRIEF.md` and `PROJECT_STATUS.md` before continuing.

## Stack and delivery

- Collection/processing: Python, Playwright, Requests or HTTPX, BeautifulSoup
  where appropriate, and Pandas.
- Database/backend: SQLite and FastAPI.
- Frontend: React; D3.js for visualisations and Scrollama for scrollytelling.
- Prefer simple, maintainable solutions and the existing stack.
- Keep raw observations separate from cleaned data; preserve original values.
- Keep documentation and handoff files current at each milestone.

## Research and data restrictions

- Use official public sources where possible and cite source URLs and dates.
- Respect site terms, robots instructions, rate limits and access controls.
- Never bypass authentication, CAPTCHA, bot checks or other restrictions.
- Do not probe private endpoints or infer that an inaccessible directory is empty.
- Do not geocode during reconnaissance or invent dealer details/coordinates.
- Distinguish independent dealers, distributors, company stores, offices,
  service centres and service partners. Do not combine them without evidence.
- Mark coverage as unverified when no authoritative total is available.
- Begin extraction only when authorized by the user. If the user explicitly
  directs extraction while Phase 1 remains incomplete, proceed from recorded
  evidence, preserve unresolved gaps, and do not infer zero dealers.

## Product scope

The final login-free website will provide an overview dashboard, a D3/Scrollama
competitive storytelling experience, a searchable/downloadable data centre,
and methodology/quality documentation. The user has authorized application
development with the current 586 clean Run 1 records while reconnaissance and
extraction coverage remain incomplete. Do not delay the application until all
80 company-country pairs are extracted. Keep missing or inaccessible markets
explicitly unknown, preserve all raw observations and completed runs, and
design the API to select later completed runs without overwriting Run 1.

## Working conventions

- Make surgical changes and preserve existing work.
- Never commit credentials, secrets, `.env` files, virtual environments, raw
  bulk datasets, or `node_modules`.
- Do not push to a remote without explicit permission.
- Validate changes with the smallest relevant test or check.
- When work stops, update `PROJECT_STATUS.md` and `HANDOFF.md` with what was
  verified, what remains uncertain, and the exact next step.

## How to continue

1. Read `HANDOFF.md` and the current reports.
2. Follow the current user-authorized phase in `PROJECT_STATUS.md`; do not
   restart research already completed.
3. Keep all source limitations, raw observations and status documents current.
4. Build and validate the currently authorized application phase; do not
   restart Phase 1 research or mutate the extraction database from the API.
