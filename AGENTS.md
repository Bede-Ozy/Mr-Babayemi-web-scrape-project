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
- Do not perform full-scale extraction until Phase 1 is completed and reviewed.

## Product scope

The final login-free website will provide an overview dashboard, a D3/Scrollama
competitive storytelling experience, a searchable/downloadable data centre,
and methodology/quality documentation. Do not build these in Phase 1.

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
2. Verify and extend Phase 1 research without promoting assumptions to facts.
3. Update all affected report and status documents.
4. Only after Phase 1 is complete, proceed to extraction-engine design.
