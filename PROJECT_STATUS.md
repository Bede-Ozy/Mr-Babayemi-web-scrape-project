# Project Status

**Last updated:** 2026-12-10
**Current phase:** Phase 2 — extraction (Run 3 completed with gaps; client-facing comparison view refocused)

The user has prioritized full dealer extraction. Phase 1 remains incomplete;
unverified company-country pairs remain unknown, not zero-dealer findings.

## Application milestone

- Added a FastAPI backend that opens the existing SQLite database in read-only
  mode. Endpoints select among completed extraction runs and provide overview,
  records, coverage, coordinate-bearing locations, quality metrics, and a data
  dictionary.
- Added filtered and complete CSV/XLSX downloads, plus a direct download of
  the preserved SQLite database. The `/data` Data Centre page now includes a
  dedicated Download Data section offering both filtered (respecting active
  search/filter selections) and complete cleaned dataset exports in CSV and
  XLSX with dated filenames (`dealer_intelligence_filtered_YYYY-MM-DD.*` and
  `dealer_intelligence_export_YYYY-MM-DD.*`). Spreadsheet exports neutralize
  formula-like source strings without changing stored records and leave missing
  values blank.
- The primary React view is a country-first dealer comparison: select a
  country, select businesses, compare verified dealer/distributor counts, and
  review names, addresses, listing types, and source links. Its header provides
  direct navigation to `/data` (Data Centre), and the landing view exposes
  complete CSV/XLSX downloads plus the filtered dealer CSV export once a
  country is selected.
- Company locations use a separate count and map symbol from dealer records.
  Missing dealer evidence is labelled unknown/not extracted, never a zero
  network claim. Coordinates are plotted only when present and within valid
  latitude/longitude ranges.
- The API selects the latest completed run by default and exposes completed
  run history. Database schema and Run 1 contents are unchanged; no app endpoint
  writes to SQLite.
- The primary frontend view is now country-first: users select a location,
  choose businesses to compare, and see dealer/distributor counts and matching
  names, addresses, listing types and source links. Service centres and
  company-owned locations are excluded; incomplete coverage is stated plainly.
- Validation: all 22 Python tests pass; the focused frontend passes its
  TypeScript check and production build. Earlier production-mode home, story
  route, and API smoke tests returned HTTP 200.
- Run 1 remains preserved at 586 clean records. Run 3 is now the latest
  completed run, with 1,137 clean records and 80 coverage rows; see the
  extraction milestone below.
- Prepared a Vercel Services configuration with public `frontend` and
  `backend` services. The frontend is rooted at `frontend/`; the FastAPI
  service is rooted at `.` because the entrypoint, requirements and SQLite
  database are at the repository root. `/api/*` routes to FastAPI and all
  other paths route to the Vite SPA, including its client-side route fallback.
- The frontend uses same-origin `/api/...` requests; no production API URL,
  environment variable or service binding is required. The existing SQLite
  snapshot is included in the backend bundle and remains read-only. Vercel
  configuration describes the current deployment setup. The user reports an
  existing Vercel deployment since Run 1; deployment of the latest Run 3 and
  frontend commits has not been verified.
- Earlier deployment-readiness checks passed locally: 14 Python tests, frontend
  typecheck and production build, JSON parsing, and FastAPI `/api/health` and
  `/api/overview` smoke requests (HTTP 200). The configured database path
  exists, returned 586 clean records through a read-only connection, and
  rejected a write attempt.
- The project pins Python 3.14, which Vercel currently documents as supported;
  the available local interpreter was Python 3.15.2, so the exact pinned
  interpreter was not tested locally. Vercel's CLI is not installed, and only
  a Vercel preview can verify the deployed function bundle and platform
  routing. The latest extraction and frontend commits have been pushed; verify
  the current production deployment includes them.

## Extraction run 1

- **586 clean records:** 580 site-listed dealer records and six Makita
  company-network locations, kept as separate business types.
- Site-listed dealer records by company: Bosch Professional 215; Hilti 0;
  Makita 365; Milwaukee Tool 0. Makita's owned Singapore distributor and five
  Japan company-network locations bring its total to 371.
- Records by country: Australia 131; Hong Kong 24; Singapore 106; South Korea
  320; Japan five company-network locations; all other countries zero
  extracted records (not zero dealers).
- Five company-country pairs yielded dealer records: Bosch Australia
  (partial Sydney sample), Bosch Singapore, Bosch Hong Kong, Makita Singapore
  and Makita South Korea. Four source listings were extracted; Australia is
  only a 50 km Sydney locator sample. Makita Japan contributed company
  locations only.
- The 320 South Korea entries cover all 27 public directory pages and match
  the directory's declared total. This does not establish completeness beyond
  the directory itself.
- Two Macau entries in the Hong Kong table are retained in raw observations
  and excluded from Hong Kong clean records.
- SQLite retains 588 raw observations separately from the clean records,
  including the two out-of-scope Macau listings.
- The Makita Singapore subsidiary is separately recorded with its official
  address, phone and email; it is not counted as an independent dealer.
- All 80 company-country pairs have coverage rows: 51 not extracted, 23 with
  prior access limitations, one company-locations-only pair, four source
  listings and one partial locator sample.
- Validation found no duplicate clean records, missing dealer names/addresses,
  missing source URLs, out-of-scope clean records or invalid coordinate
  pairs. Source omissions remain NULL: 16 phone values, 581 email values and
  413 coordinate pairs are missing; 173 records have both coordinates.
- Outputs: `database/dealer_intelligence.sqlite`, five CSV/XLSX exports,
  `reports/extraction_report.md` and `logs/extraction.log`. The run status is
  `completed_with_gaps`; the dataset is not a complete country-wide inventory.

## Extraction run 2 — 2026-12-10

- **Run 1 preserved:** Run 1 still contains 586 clean records. Run 2 is
  completed with gaps and contains **947 clean records**: 799 dealer/listed
  distributor records, 142 Makita authorized service-point records, and six
  separately classified company/distribution locations.
- **New dealer data:** Makita Philippines added 219 official dealer listings
  from all 219 location detail pages in its public sitemap. Two records lack
  a published address and retain NULL; no phone, email or GPS was invented.
- **New service data:** Makita Thailand added 142 Authorized Service Point
  records after retrieving all 77 province selector pages. Every coordinate
  came from its official store-map link; all 142 records include coordinates
  and phone numbers, and 118 include email. Ownership remains unverified, so
  these are not counted as dealers.
- The run re-collected existing supported sources: Bosch Australia (131
  Sydney-area sample), Bosch Singapore (60), Bosch Hong Kong (24), Makita
  Singapore (45 dealers plus one owned distributor), Makita Japan (five
  company locations), and Makita South Korea (320 across 27 pages).
- **Dealer coverage:** six company-country pairs have dealer/distributor
  records. Thailand has service locations only; Japan has company locations
  only. **74 pairs still have no verified dealer records.** Coverage status
  across all 80 pairs: six source listings, one partial locator sample, one
  company-locations-only pair, 49 not extracted and 23 with prior access
  limitations.
- Run 2 recorded 331 successful public-source requests and no request errors.
  The existing 23 access limitations remain unresolved; the full matrix and
  source-specific limitations are preserved in the coverage exports.
- Quality checks: 947 clean records; no duplicate clean records, missing
  names or source URLs, out-of-range coordinates, or SQLite integrity/
  foreign-key errors. Two warnings identify the missing Philippines
  addresses. Missing contact and GPS fields remain NULL.
- Validation completed: all 16 Python tests pass. A latest-run API smoke test
  returned Run 2 with 947 records, 799 dealer records and all 80 coverage
  pairs; run history retained Runs 2 and 1. SQLite `integrity_check` returned
  `ok` and `foreign_key_check` returned no violations.
- Outputs refreshed from the database: `exports/dealer_records.csv`,
  `exports/coverage.csv`, `exports/unavailable_combinations.csv`,
  `exports/data_quality_issues.csv`, `exports/dealer_intelligence.xlsx`,
  `reports/extraction_report.md`, and `logs/extraction.log`.

## Extraction run 3 — 2026-12-10

- **Run 1 and Run 2 preserved.** Run 3 is completed with gaps and contains
  **1,137 clean records**: 989 dealer/distributor records, 142 Makita
  authorized service points, and six separately classified company locations.
- **Nigeria added 190 records:** 189 Bosch Professional locator entries
  classified as site-listed regular dealers, plus one Hilti authorized
  importer/distributor profile for Anker Support Services Ltd. The distributor
  is not an independent dealer outlet count.
- Bosch's public locator was searched from 38 place-autocomplete centres at
  100 km: the 36 state capitals, FCT and Lagos metropolitan centre. The 680
  returned hits included 491 overlapping source IDs and were deduplicated to
  189 records. The locator exposes no nationwide total or pagination and 159
  hits reported distances beyond the selected radius; country-wide coverage
  remains unverified.
- **Dealer/distributor coverage:** eight of 80 pairs now have verified
  records; 72 pairs still have no verified dealer/distributor records. Run 3
  coverage statuses are six source listings, three partial samples, one
  company-locations-only pair, 48 not extracted, and 22 prior access
  limitations. Thailand remains service-only; Japan remains company-
  locations-only.
- All 370 recorded Run 3 requests succeeded. Nigeria Makita and Milwaukee
  sources did not yield verified dealer listings; the Makita regional route
  failed at transport level, while no Nigeria-specific Milwaukee directory
  was verified. No access restriction was bypassed.
- Quality checks: 1,137 records; zero quality errors, zero duplicate clean
  records and three warnings (two missing Philippines addresses and one
  Bosch locator result-distance limitation). Nigeria's 189 Bosch records all
  have source IDs, addresses and Bosch-provided coordinates; 188 lack phone
  numbers and 117 lack email. Hilti's profile omits phone, email and GPS.
- Validation completed: all 22 Python tests pass; SQLite `integrity_check`
  returned `ok`, and `foreign_key_check` found no violations. Run 1 remains
  at 586 records and Run 2 at 947.
- Outputs refreshed from Run 3: database, CSV/XLSX exports, coverage,
  extraction report and logs. See `reports/nigeria_discrepancy_report.md`
  for the discrepancy findings and source-specific limitations.

## Phase 1 reconnaissance carried forward

- Re-inspected the existing project state and continued from prior research.
- Confirmed the Bosch Professional global country selector links official
  entry pages for all 20 target markets. The URLs are recorded in the matrix.
- Initially tested the official Bosch Nigeria Dealer Search; its startup
  runtime error and unselected place query did not show results. Follow-up
  selection of a valid autocomplete suggestion enabled the official public
  dealer request and the Run 3 partial extraction.
- Tested Bosch's official Australia locator: a Sydney search showed 131 dealer
  results, a map, result cards and a 5/25/50/100 km radius filter. The public
  request and its JSON response shape are documented in the API report.
- Verified a Bosch Singapore dealer table with company, address, phone and fax
  columns. Its separate service locator link was not tested.
- Verified a Bosch Hong Kong Traditional Chinese dealer table with dealer
  names, addresses, phone numbers and fax numbers. Its separate map locator
  raised `TypeError` (`null.toString()`) before usable results.
- Opened Bosch Japan's Japanese dealer locator; map/search UI loaded, but the
  Tokyo query did not resolve to a location and no dealer record was verified.
- Followed the official Indonesia and South Africa site links to their dealer
  locator pages. Both show a map and separate Dealer/Service Center tabs, but
  both raise `TypeError` (`null.toString()`) before usable results.
- Reviewed or attempted Hilti local homepage/navigation research for all 20
  selector-linked markets. No independent dealer records were verified.
- Followed the official Makita selector for the 20 markets and distinguished
  verified company/distribution and service-location observations from
  unverified independent dealer information.
- Documented Milwaukee's partial regional homepage access and inaccessible
  service-centre destination without bypassing controls.
- Updated all Phase 1 reports and the 80-row matrix with official URLs,
  evidence and a separate research-status/limitation field.

## Verified distinctions

- Makita Singapore Pte Ltd is explicitly a wholly owned subsidiary and
  wholesaler/distributor, not an independent dealer.
- The official Makita Japan page lists 21 branches and 129 sales offices;
  these are company-network locations, not verified dealer records.
- Makita Korea separates `직영서비스센터` (direct-operated service centres)
  from `공식서비스센터` (official service centres); ownership of the latter is
  not established.
- Bosch Nigeria's footer lists a Bosch Service Centre at MDS Logistics Ltd in
  Ikeja, but the operator's ownership relationship to Bosch is unverified.
- Hilti's official Nigeria profile identifies Anker Support Services Ltd. as
  an authorized importer/distributor and describes a Lagos showroom; it is
  not a national outlet directory.
- Bosch Australia's page-triggered public dealer-data request was verified;
  pagination, nested response schema and country-wide completeness remain
  unverified.

## Still unresolved

- Bosch's local locator behavior in 14 remaining markets, plus a successful
  Japanese location query and full profile behavior. Nigeria pagination and
  national total are not exposed.
- Independent dealer/distributor directory coverage for Hilti and the other
  unextracted Makita markets; only Makita Philippines and Thailand were
  added in Run 2.
- Ownership/business-type classification for Makita's named Kazakhstan and
  Indonesia entities and Korean official-service-centre entries.
- Milwaukee country-specific official sources and dealer/service records.
- Country-wide totals for sources without authoritative expected counts.

## Known limitations

- Bosch Hong Kong, Indonesia and South Africa locators raised `TypeError`
  (`null.toString()`) before usable results. The Nigeria locator has a startup
  error but works after selecting a valid autocomplete suggestion; its
  38-centre sample is partial. Australia's public locator request was verified;
  Google Maps traffic is not Bosch dealer-data traffic.
- Several Makita pages were blocked with HTTP 403 or failed at transport
  level. Exact destinations and outcomes are recorded in the matrix and
  limitations report.
- Milwaukee's service-centre page returned 403 and browser navigation timed
  out. No restriction was bypassed.
- Runs 2 and 3 had no failed requests among 331 and 370 requests,
  respectively. The 22 remaining Run 3 prior access-limitation statuses
  remain open; no restrictions were bypassed.
- No country is marked as having zero dealers solely because a directory was
  not found.

## Next recommended work

1. Continue extraction in a fresh Run 4, prioritizing unprocessed Bosch
   Professional countries, then verified Hilti and Milwaukee country sources.
   Re-collect existing supported listings so the latest run remains a full
   snapshot; keep Runs 1–3 intact.
2. Resolve known public-source limitations only through normal access. Record
   a clear reason and move on when a source is blocked, fails or has no
   verified listing; never infer zero dealers.
3. Keep source scope, missing fields and market-level uncertainty visible; do
   not present this partial coverage as a complete national inventory.
4. For future client-facing UI updates, focus on dealer/distributor
   comparisons by country, keep service centres separate, and explain unknown
   or partial coverage in plain language. Do not start a frontend redesign
   during extraction.
5. After extraction, verify the multi-run API/deployment behavior and perform
   Vercel preview checks before any public deployment.
