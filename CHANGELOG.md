# Changelog

## 2026-12-09

- Initialized the project Git repository and established the Phase 1 document
  set.
- Added ignore rules for local environments, secrets, runtime output and raw
  datasets.
- Recorded the 20-country scope, initial official-source observations, country
  matrix and current research limitations.
- Phase 1 remains in progress; no production extraction or application work
  has begun.
- Continued Phase 1 from the existing findings; confirmed Bosch's 20 official
  country entry links and tested the Nigeria Dealer Search, whose runtime
  error prevented usable dealer results.
- Reviewed or attempted all Hilti local homepage destinations and followed
  Makita's official selector routes; documented distinct company-owned,
  distribution and service-centre evidence without inferring dealer coverage.
- Recorded Milwaukee's partial Asia-page access and blocked service-centre
  page without bypassing restrictions.
- Expanded the matrix with an explicit research-status/limitation field and
  reconciled the reports, project status, handoff and README. Phase 1 remains
  incomplete.
- Continued Bosch locator reconnaissance: Australia returned 131 Sydney
  results with a map and radius filters; its UI-triggered public JSON request
  was verified. Singapore's dealer table and Japan's localized map/search page
  were also inspected. The Japan test query did not yield a verified record.
- Followed the official Indonesia and South Africa locator links; both
  exposed map-based search UI but failed at runtime before showing results.
- Reviewed Bosch Hong Kong's Traditional Chinese dealer table and separately
  linked map locator; the table exposes dealer records, while the map locator
  raises a runtime error before usable results.
- Began extraction at the user's direction while preserving Phase 1's
  unresolved status. Added a repeatable SQLite/CSV/XLSX pipeline, raw-source
  observations, request metadata, validation and 80-pair coverage reporting.
- Extracted 131 Bosch Australia Sydney-radius results, 60 Bosch Singapore
  table listings, 24 in-scope Bosch Hong Kong listings (two Macau rows kept
  raw and excluded), 45 Makita Singapore dealer cards, 320 Makita South Korea
  directory entries across 27 pages, one separately classified Makita
  Singapore owned-distributor location, and five Makita Japan company
  locations.
- Verified the Makita South Korea public JSON request through normal UI page
  navigation and matched its declared total of 320; no coordinates were
  inferred. The extraction remains incomplete: 75 pairs have no extracted
  dealer records, including one company-locations-only pair.
- Added five focused unit tests. Validation found no duplicate clean records,
  missing names/addresses or source URLs, out-of-scope clean records, or
  invalid coordinate pairs; missing phone/email/GPS values remain NULL.
- The run contains 586 clean records (580 site-listed dealers and six
  separately classified Makita company/distribution locations); overall
  coverage remains partial.

### Application milestone (2026-12-09)

- Began the user-authorized client application using the existing Run 1
  database; no extraction run, raw observation, or clean record was changed.
- Added read-only FastAPI routes for completed-run selection, overview,
  company/country and location metrics, 80-pair coverage, record search and
  filters, quality, field dictionary, CSV/XLSX downloads, and full SQLite
  download.
- Added React routes for Overview, separate Scrollama competitive stories,
  Data Centre, and Methodology. D3 renders company/country charts, a bundled
  coordinate map, and the research coverage matrix.
- Distinguished dealer records from company-network locations in counts,
  exports, tables, and map symbols; absent evidence is labelled unknown or
  not extracted rather than zero dealers.
- Added API/export tests and updated project setup, authorization, status, and
  continuation documentation. Validation: 14 Python tests, TypeScript
  typecheck, production build, and production-mode HTTP smoke checks pass.
- Pushed the application to the new GitHub `origin` on `main`; added a Vercel
  FastAPI entrypoint, Python 3.14 runtime pin, explicit SQLite bundle inclusion,
  and deployment instructions. Vercel deployment itself remains pending.

## 2026-12-10

- Replaced the single-service Vercel setup with a two-service configuration:
  Vite frontend at `frontend/` and FastAPI backend at repository root.
- Routed `/api/*` to FastAPI and other public paths to the frontend, with an
  SPA fallback for client-side routes. Preserved relative same-origin API
  requests and moved SQLite bundle inclusion into the backend service config.
- Updated deployment, project status and handoff documentation. This
  configuration has not been pushed to GitHub or deployed to Vercel.
- Readiness review passed locally: 14 Python tests, frontend typecheck and
  production build, FastAPI route smoke checks, SQLite path/read-only checks,
  and Vercel JSON syntax. Preview verification remains pending; the local
  interpreter was Python 3.15.2 rather than the pinned 3.14.
