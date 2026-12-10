# Project Status

**Last updated:** 2026-12-10
**Current phase:** Phase 3 — client-facing application (implemented; validation complete)

The user explicitly authorized application development before extraction
coverage is complete. Phase 1 remains incomplete; the application presents
unverified company-country pairs as unknown and does not infer zero dealers.

## Application milestone

- Added a FastAPI backend that opens the existing SQLite database in read-only
  mode. Endpoints select among completed extraction runs and provide overview,
  records, coverage, coordinate-bearing locations, quality metrics, and a data
  dictionary.
- Added filtered and complete CSV/XLSX downloads, plus a direct download of
  the preserved SQLite database. Spreadsheet exports neutralize formula-like
  source strings without changing stored records.
- Added a React client with separate Overview, Competitive Story, Data Centre,
  and Methodology routes. D3 renders source-backed record comparisons, a
  bundled basemap, and the 80-pair coverage matrix; Scrollama drives three
  separate Bosch-vs-competitor stories.
- Company locations use a separate count and map symbol from dealer records.
  Missing dealer evidence is labelled unknown/not extracted, never a zero
  network claim. Coordinates are plotted only when present and within valid
  latitude/longitude ranges.
- The API selects the latest completed run by default and exposes completed
  run history. Database schema and Run 1 contents are unchanged; no app endpoint
  writes to SQLite.
- Validation: 14 Python tests pass (including filters, CSV/XLSX/SQLite
  downloads, database read-only behavior, and original extraction helper
  tests); frontend TypeScript check and production build pass; production-mode
  home, story route, and API smoke tests return HTTP 200.
- Current Run 1 remains 586 clean records (580 dealer listings and six company
  locations), 80 coverage rows, 173 valid coordinate pairs, with incomplete
  source coverage. No new extraction was performed.
- Added Vercel deployment entrypoint/configuration: root `main.py`, Python
  3.14 pin, and explicit SQLite bundle inclusion. The app has not yet been
  deployed to Vercel; follow the repository-root build instructions in
  `README.md`.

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

## Phase 1 reconnaissance carried forward

- Re-inspected the existing project state and continued from prior research.
- Confirmed the Bosch Professional global country selector links official
  entry pages for all 20 target markets. The URLs are recorded in the matrix.
- Tested the official Bosch Nigeria Dealer Search. Dealer and Service Center
  tabs, search field and map are visible, but a runtime error prevented usable
  dealer results; profiles, filters and pagination remain unverified.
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
- Bosch Australia's page-triggered public dealer-data request was verified;
  pagination, nested response schema and country-wide completeness remain
  unverified.

## Still unresolved

- Bosch's local locator behavior in 14 remaining markets, plus a successful
  Japanese location query, full profile behavior and pagination.
- Independent dealer/distributor directory coverage for Hilti and the other
  unextracted Makita markets.
- Ownership/business-type classification for Makita's named Kazakhstan and
  Indonesia entities and Korean official-service-centre entries.
- Milwaukee country-specific official sources and dealer/service records.
- Country-wide totals for sources without authoritative expected counts.

## Known limitations

- Bosch Hong Kong, Indonesia, South Africa and Nigeria locators raised
  `TypeError` (`null.toString()`) before usable results; searching Lagos
  yielded no dealer results. Australia's public locator request was verified;
  Google Maps traffic is not Bosch dealer-data traffic.
- Several Makita pages were blocked with HTTP 403 or failed at transport
  level. Exact destinations and outcomes are recorded in the matrix and
  limitations report.
- Milwaukee's service-centre page returned 403 and browser navigation timed
  out. No restriction was bypassed.
- No country is marked as having zero dealers solely because a directory was
  not found.

## Next recommended work

1. Import the GitHub repository into Vercel at the repository root, set the
   frontend build command documented in `README.md`, deploy, and smoke-test the
   production URL.
2. Before public deployment, configure an explicit trusted host/origin policy,
   HTTPS, a managed database path, and deployment-specific resource limits.
   The requested application has no authentication; the URL grants access.
3. When later extraction runs are authorized, preserve Run 1, append a new
   completed run, and verify that the run selector, totals, coverage and
   filtered exports use the selected run.
4. Keep source scope and market-level uncertainty visible; do not present the
   current partial data as a complete national or competitive inventory.
