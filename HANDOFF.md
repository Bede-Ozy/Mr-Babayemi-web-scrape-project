# Handoff

## Exact milestone status

The user has now prioritized dealer extraction. The application remains
implemented, but extraction is the active phase. Phase 1 reconnaissance and
Phase 2 coverage remain incomplete. Run 1 is preserved at 586 clean records,
Run 2 at 947, and Run 3 is the latest completed run with 1,137 clean records
and 80 coverage rows. Eight company-country pairs have dealer/distributor
records; Thailand has service locations only and Japan has company locations
only. There are 72 pairs without verified dealer/distributor records. Absence
of records is not a zero-dealer finding.

## Application

- `backend/main.py`: read-only FastAPI API. It selects among completed runs,
  defaulting to the latest, and serves database-backed overview, 80-pair
  coverage, filtered/paginated records, coordinate-bearing locations, quality
  metrics, and a data dictionary.
- CSV and XLSX endpoints accept the same company/country/business-type/search
  filters as the records API and return dated filenames
  (`dealer_intelligence_filtered_YYYY-MM-DD.{csv,xlsx}` when filtered,
  `dealer_intelligence_export_YYYY-MM-DD.{csv,xlsx}` for complete exports).
  SQLite download preserves the entire database, including raw observations
  and extraction history.
- `frontend/`: React/Vite client. The primary `/` view filters by country and
  business, compares verified dealer/distributor counts, lists dealer names,
  addresses, listing types and source links, and exposes complete CSV/XLSX
  downloads plus a header link to `/data` (Data Centre). Its country-level
  CSV download exports the selected country/businesses and excludes service and
  company locations. The `/data` Data Centre page includes a dedicated Download
  Data section for filtered and complete CSV/XLSX exports plus the SQLite
  snapshot.
- D3.js is used for evidence charts, the bundled world map, and the 80-pair
  coverage matrix. No external tile service or geocoding is used.
- Run 1 database and raw records were not modified by the application; API
  connections use SQLite read-only mode.
- Validation completed: 22 Python tests, TypeScript typecheck, Vite production
  build, and HTTP smoke tests for `/`, `/stories`, and `/api/overview`.
- GitHub `origin` is `https://github.com/Bede-Ozy/Mr-Babayemi-web-scrape-project.git`;
  `main` was pushed and tracks `origin/main`.
- `vercel.json` defines `frontend` (root `frontend/`) and `backend`
  (root `.`), routing `/api/*` to FastAPI and other paths to the Vite SPA.
  The backend entrypoint is `main:app`; `.python-version` selects Python 3.14
  and the SQLite file is included in its function bundle. No service binding
  or production environment variable is needed for the same-origin API.
- The backend reads the bundled SQLite snapshot in read-only mode. Vercel
  function storage is not persistent; future dataset updates must be included
  in a redeployment unless a persistent database is separately approved.
- Prior local readiness checks passed: 14 Python tests, frontend typecheck and
  production build, Vercel JSON syntax, `/api/health` and `/api/overview`
  returned HTTP 200, and the API's read-only database probe returned the
  then-current 586 records and rejected writes. Run 3 now contains 1,137
  records and the full 80-pair coverage snapshot; the current 21-test Python
  suite passes against the completed database.
- `.python-version` pins 3.14, supported by current Vercel documentation. The
  available local interpreter was 3.15.2, so the pinned runtime was not tested
  locally. The Vercel CLI is unavailable; bundle inclusion and platform
  routing still need preview verification.
- `README.md` documents the Services configuration and smoke-test checklist.
  The user reports an existing Vercel deployment since Run 1. The latest Run 3
  database and focused frontend changes are pushed, but production deployment
  status has not been checked.

## Research completed in this continuation

- **Bosch Professional:** The official global selector at
  <https://www.bosch-professional.com/> links entry pages for all 20 target
  markets; each URL is in the matrix. The Australia locator returned 131
  results for Sydney, displayed a Google map and radius filters, and exposed
  dealer name, address, phone, distance and route links. Its observed
  Bosch-hosted `POST /au/en/dealers/dealers` response is documented in
  `reports/api_discovery.md`; no pagination was observed.
  Singapore's official dealer table exposes company, address, phone and fax
  columns; its separate service locator link was not tested.
  Hong Kong's Traditional Chinese dealer table lists names, addresses, phone
  numbers and fax numbers. Its separately linked map locator redirects to the
  local `/dealers/` page but raises `TypeError` (`null.toString()`) before
  usable results.
  Japan's Japanese locator loaded with a map and search field, but the Tokyo
  query did not resolve to a location, so no dealer record was verified.
  Indonesia and South Africa expose official map locators with separate
  Dealer/Service Center tabs, but both raise `TypeError` (`null.toString()`)
  before usable results.
  Nigeria's Dealer Search shows Dealer and Service Center tabs, a location
  search and Google map, but raised `TypeError` (`null.toString()`); a Lagos
  search returned no dealer results. Its footer lists a service centre at MDS
  Logistics Ltd in Ikeja, but ownership is unknown. The other 14 country
  locators remain untested; Singapore's separate service locator, Australia
  pagination/richer profile behavior and a successful Japanese query are
  unresolved.
- **Hilti:** The official global selector links all 20 localized country
  sites. Homepage/navigation research was completed or attempted; no
  independent dealer record was verified. This is not evidence that no
  directory exists or that locations are company-owned.
- **Makita:** Official selector routes were recorded for all target markets.
  Makita Singapore Pte Ltd is a verified wholly owned distribution
  subsidiary. The Japan site lists 21 branches and 129 sales offices. The
  Korean service page explicitly distinguishes `직영서비스센터` (direct-operated
  service centres) from `공식서비스센터` (official service centres).
  Run 2 extracted 219 Philippines dealer listings from all detail pages in
  the official location sitemap, plus 142 Thailand Authorized Service Point
  locations from all 77 province selector pages. Thailand service-point
  coordinates came from official map links; ownership is not established.
  Singapore's 45 dealer listings and separate owned distributor and Korea's
  320 dealer entries over 27 pages were also re-collected. Kazakhstan and
  Indonesia routes name local entities and give contact details, but their
  ownership and business type are unverified.
- **Milwaukee Tool:** The Asia homepage was partly visible in ordinary public
  browsing and refers generally to authorized distributors. Its service-centre
  page returned 403 and browser navigation timed out. No access restriction
  was bypassed; country coverage remains unverified.

## Current files

- `PROJECT_STATUS.md` — current phase and next work.
- `reports/reconnaissance_report.md` — cross-company findings and evidence.
- `reports/country_availability_matrix.csv` — 80 unique company-country pairs,
  official URLs, evidence and research-status/limitation fields.
- `reports/api_discovery.md` — verified Bosch Australia and Nigeria and Makita
  Korea public listing requests, plus the Philippines sitemap and Thailand
  locator.
- `reports/extraction_strategy.md` — extraction methods and operating rules.
- `reports/reconnaissance_limitations.md` — access and evidence gaps.
- `config/target_countries.json` — canonical country scope.
- `README.md`, `CHANGELOG.md` — project overview, Vercel Services setup and
  milestone history.
- `vercel.json` — two-service routing and backend SQLite bundle inclusion.
- `scripts/extract_dealers.py`, `requirements.txt` — repeatable source adapters,
  validation and export pipeline.
- `database/dealer_intelligence.sqlite` — normalized records, raw observations,
  requests, 80-row coverage and quality results.
- `exports/` — cleaned CSVs, coverage/limitations CSVs and consolidated XLSX.
- `reports/extraction_report.md`, `logs/extraction.log` — measured quality,
  coverage and execution history.
- `reports/nigeria_discrepancy_report.md` — client-oriented findings on the
  earlier Nigerian scrape claim, current Bosch/Hilti records and limitations.

## Exact extraction coverage and remaining work

Run 3 contains **1,137 clean records**: 989 dealer/distributor records, 142
Thailand authorized service points, and six separately classified company
locations. Bosch Professional has 404 site-listed records, including 189 new
Nigeria records; Hilti has one Nigeria authorized importer/distributor
profile; Makita has 732 records; Milwaukee has none extracted. Run 1 remains
586 and Run 2 remains 947.

Run 3 re-collected the previously supported sources and added Bosch Nigeria
and Hilti Nigeria. Bosch's locator returned 680 hits across 38 place searches;
491 overlapping source IDs were deduplicated to 189 unique records. The API
has no national total or pagination and 159 hits reported distances beyond
the requested 100 km radius. Hilti's Anker Support Services Ltd. profile is
one distributor, not a count of independent dealer outlets. Neither result
establishes national coverage.

All 370 Run 3 source requests succeeded. Quality checks found zero errors,
zero duplicate clean records and three warnings: two Makita Philippines
records with missing addresses and one warning about Bosch results reported
beyond its search radius. SQLite `integrity_check` returned `ok`, and
`foreign_key_check` found no violations. All 22 Python tests pass.

All 80 pairs have explicit statuses: six source listings, three partial
locator samples, one company-locations-only pair, 48 not extracted, and 22
prior access limitations. Eight pairs have dealer/distributor records; 72
still have no verified dealer/distributor records. Thailand remains
service-only and Japan company-locations-only. The latest export and database
are the authoritative Run 3 snapshot.

## Next extraction batch

Continue from Run 3 without overwriting Runs 1–3. Prioritize verified public
sources in unprocessed Bosch Professional countries, then Hilti and Milwaukee.
Keep inaccessible sources and unverified markets explicitly unknown; do not
retry known restrictions by bypassing controls. Re-collect supported sources
in a fresh Run 4 so the API can select a complete latest-run snapshot.

## Client-facing frontend direction

The frontend has been refocused per the user's direction: choose a country
first, then select businesses to compare verified dealer/distributor listings.
Keep service centres and company-owned locations out of counts and results.
Keep the incomplete-coverage caveat concise and client-friendly. Do not restore
the removed dashboard detail to the primary view without user direction.

Continue from this saved state:

1. Install Python and frontend dependencies using the commands in `README.md`.
2. For development, run `python -m uvicorn backend.main:app --reload` and
   `npm --prefix frontend run dev` in separate terminals. Vite proxies `/api`
   to port 8000.
3. For single-server use, run `npm --prefix frontend run build`, then
   `python -m uvicorn backend.main:app --host 127.0.0.1 --port 8000`.
   FastAPI serves `frontend/dist` when the production bundle exists.
4. Run `python -m unittest discover -s tests -v` and
   `npm --prefix frontend run typecheck`; rebuild after frontend changes.
5. Continue extraction in a fresh run, re-collecting existing supported
   sources so every completed run remains a full snapshot. Preserve Runs 1–3;
   the API selects the latest completed run by default.

For a failed source within an existing run, use the supported targeted retry
form, for example:

```powershell
python scripts\extract_dealers.py --resume-run 2 --only "Bosch Professional|Hong Kong"
```

To refresh CSV/XLSX and reports from the stored run after documentation
metadata changes, without network requests:

```powershell
python scripts\extract_dealers.py --resume-run 2 --refresh-exports
```

## Environment and validation

Install dependencies with the commands in `README.md` if they are not
present. The current local checks passed as listed above. Check the existing
Vercel project's Deployments for the latest pushed commit; if it did not deploy
automatically, redeploy from `main`. Verify `/api/overview` reports Run 3 and
1,137 records and that country-first dealer comparison loads.
