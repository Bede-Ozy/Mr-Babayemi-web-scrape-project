# Extraction Strategy

**Review date:** 2026-12-09
**Status:** Extraction is underway with the user's authorization to proceed
from the existing reconnaissance. Phase 1's unresolved gaps remain explicit;
they are not interpreted as zero dealers.

## Collection rules

- Use only official public source pages and public requests observed through
  their normal UI. Do not bypass authentication, CAPTCHA, bot checks or other
  access controls.
- Keep dealer/distributor listings separate from company headquarters,
  branches, plants, distribution centres, stores and service centres.
- Preserve source-language names and addresses, source URLs, raw fields and
  request metadata. Missing values and coordinates remain NULL.
- Make source-specific requests at modest rates. Do not infer a common API or
  country route from another market.
- Report the source listing's own completeness signal separately from
  completeness of the company's overall network.

## Implemented source adapters

| Company / country | Method | Scope and limitation |
|---|---|---|
| Bosch Professional / Australia | One UI-observed public POST with the same Sydney search and 50 km radius | 131 listed dealers; a local-area sample, not national coverage. |
| Bosch Professional / Nigeria | Page-triggered public POST after selecting valid autocomplete places | 38 overlapping 100 km searches from the 36 state capitals, FCT and Lagos metropolitan centre; deduplicated by Bosch source ID. The endpoint exposes no country-wide total or pagination and some results are beyond the selected radius. |
| Bosch Professional / Singapore | Parse the official public HTML dealer table | 60 source rows extracted; no authoritative expected total. |
| Bosch Professional / Hong Kong | Parse the official Traditional Chinese dealer table | 26 source rows; two Macau listings retained in raw observations and excluded from Hong Kong clean records. |
| Hilti / Nigeria | Parse the official authorized-distributor profile | One verified importer/distributor and described Lagos showroom; not a nationwide directory. Missing contact and GPS data remain NULL. |
| Makita / Singapore | Parse all visible cards on the official Find a Dealer page and the official company's contact block | 45 site-listed dealers plus one separately classified owned-distributor location with address, phone and email; authorization is not claimed for every dealer listing, and no authoritative total is published. |
| Makita / Japan | Parse individually named official network locations | Five company-owned locations are included as non-dealer records; aggregate branch/sales-office totals were not expanded. |
| Makita / South Korea | Retrieve the public JSON request observed when the official directory UI changed pages | 320 unique entries over 27 pages, matching the API's declared total. This validates directory pagination, not the whole network. |

Other company-country pairs remain unextracted where the accepted
reconnaissance did not establish an accessible public dealer source. Their
existing evidence and limitations are carried into `exports/coverage.csv` and
`exports/unavailable_combinations.csv`.

## Data pipeline

`scripts/extract_dealers.py` uses source-specific adapters, appends raw JSON
observations and request hashes/status to SQLite, writes normalized records
to a separate table, validates scope and data quality, and generates CSV,
XLSX and coverage reports. It supports a targeted retry within an existing
run and refreshing exports from stored data without network requests.

Database tables include extraction runs, requests, raw observations, clean
records, 80-row source coverage and quality issues. Exports distinguish
site-listed dealer records from company-network locations. GPS is accepted
only from Bosch's public response or coordinates embedded in an official
listing's Google Maps link; no address geocoding is performed.

## Remaining work

- Identify and extract additional sources only when supported by the existing
  official-source evidence or a genuinely accessible public locator; do not
  spend time retrying known blocked or broken pages.
- Keep inaccessible, untested and directory-not-verified pairs separate.
- Re-run quality checks after adding sources and do not claim country-wide
  completeness without an authoritative source signal.
- Do not build the API, frontend or dashboards during extraction.
