# Handoff

## Exact milestone status

Phase 1 remains **incomplete**, but the user explicitly authorized extraction
from the existing findings. Extraction run 1 is **completed with gaps**:
586 clean records (580 site-listed dealers and six Makita company locations)
across five dealer-source country pairs, plus one company-locations-only pair.
The 80-row matrix and coverage export do not treat unextracted pairs as zero
dealers. No API backend or frontend has been built.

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
  Extraction subsequently verified an official Singapore dealer finder
  (45 visible listings), recorded Makita Singapore's owned distributor as a
  separate company-location record, and extracted a South Korea dealer
  directory (320 listings over 27 pages). Kazakhstan and Indonesia routes
  name local entities and give contact details, but their ownership and
  business type are unverified.
- **Milwaukee Tool:** The Asia homepage was partly visible in ordinary public
  browsing and refers generally to authorized distributors. Its service-centre
  page returned 403 and browser navigation timed out. No access restriction
  was bypassed; country coverage remains unverified.

## Current files

- `PROJECT_STATUS.md` — current phase and next work.
- `reports/reconnaissance_report.md` — cross-company findings and evidence.
- `reports/country_availability_matrix.csv` — 80 unique company-country pairs,
  official URLs, evidence and research-status/limitation fields.
- `reports/api_discovery.md` — one public Bosch Australia locator request
  and the UI-observed Makita South Korea public JSON listing request.
- `reports/extraction_strategy.md` — extraction methods and operating rules.
- `reports/reconnaissance_limitations.md` — access and evidence gaps.
- `config/target_countries.json` — canonical country scope.
- `README.md`, `CHANGELOG.md` — project overview and milestone history.
- `scripts/extract_dealers.py`, `requirements.txt` — repeatable source adapters,
  validation and export pipeline.
- `database/dealer_intelligence.sqlite` — normalized records, raw observations,
  requests, 80-row coverage and quality results.
- `exports/` — cleaned CSVs, coverage/limitations CSVs and consolidated XLSX.
- `reports/extraction_report.md`, `logs/extraction.log` — measured quality,
  coverage and execution history.

## Exact extraction coverage and remaining work

The extracted dealer counts are Bosch Professional 215 (Australia 131,
Singapore 60, Hong Kong 24) and Makita 365 (Singapore 45, South Korea 320).
Makita also has one separately classified Singapore company-owned distributor
and five Japan company-network locations, bringing its total to 371. Hilti
and Milwaukee have no extracted records in this run. The report lists 51
pairs not extracted, 23 with prior access limitations and one
company-locations-only pair. Bosch Australia is a local-radius sample; only
Makita South Korea's directory total was authoritatively reconciled to
pagination.

Continue from this saved state:

1. Process additional already identified or ordinarily accessible official
   listings without restarting reconnaissance or retrying known blocked pages.
2. Keep unsupported, inaccessible and untested sources distinguished; never
   infer zero dealers.
3. After source additions, rerun `python scripts\extract_dealers.py`, then
   `python -m unittest discover -s tests -v` and `PRAGMA integrity_check`.
4. Do not begin API, dashboard or frontend work until the extraction phase is
   ready and the user directs that next phase.

For a failed source within an existing run, use the supported targeted retry
form, for example:

```powershell
python scripts\extract_dealers.py --resume-run 1 --only "Bosch Professional|Hong Kong"
```

To refresh CSV/XLSX and reports from the stored run after documentation
metadata changes, without network requests:

```powershell
python scripts\extract_dealers.py --resume-run 1 --refresh-exports
```

## Environment and validation

Dependencies are limited to BeautifulSoup for HTML parsing and openpyxl for
the requested workbook. Run `python -m pip install -r requirements.txt` if
they are not present. The five focused tests cover matrix scope, stable
identifiers, map-coordinate parsing, Macau exclusion and the separation of an
owned distributor from dealer counts. There is no application build or
frontend yet.
