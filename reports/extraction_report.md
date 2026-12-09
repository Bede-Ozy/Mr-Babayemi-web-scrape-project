# Extraction coverage and data quality

**Run ID:** 1
**Extraction date (UTC):** 2026-12-09
**Overall status:** Partial; the dataset is not a complete country-wide inventory.

## Results

- Clean records: **586** (580 site-listed dealer records; 6 company-network locations).
- Company-country pairs with dealer records: **5 of 80**.
- Source listings extracted: **4**; partial locator samples: **1**; company-location-only sources: **1**.
- Pairs not extracted or without dealer coverage: **75**; prior access limitations: **23**; extraction errors: **0**.
- Raw observations: **588**, including 2 out-of-scope records retained only in raw data.

## Records by company

| Company | Clean records |
|---|---:|
| Bosch Professional | 215 |
| Hilti | 0 |
| Makita | 371 |
| Milwaukee Tool | 0 |

## Records by country

| Country | Clean records |
|---|---:|
| Australia | 131 |
| China | 0 |
| Egypt | 0 |
| Hong Kong | 24 |
| Indonesia | 0 |
| Japan | 5 |
| Kazakhstan | 0 |
| Malaysia | 0 |
| Morocco | 0 |
| New Zealand | 0 |
| Nigeria | 0 |
| Philippines | 0 |
| Singapore | 106 |
| South Africa | 0 |
| South Korea | 320 |
| Taiwan | 0 |
| Thailand | 0 |
| Turkey | 0 |
| UAE | 0 |
| Vietnam | 0 |

## Record categories

| Business type | Count |
|---|---:|
| company_distribution_center | 2 |
| company_head_office | 1 |
| company_office | 1 |
| company_owned_distributor | 1 |
| company_plant | 1 |
| site_listed_dealer | 580 |

## Quality checks

- Quality issues: 0 total (0 errors, 0 warnings).
- Duplicate clean records: 0; missing names: 0; missing addresses: 0; missing source URLs: 0.
- Missing phone values: 16; missing email values: 581; missing coordinate pairs: 413; valid coordinate pairs: 173. Missing source values remain NULL and were not imputed.
- Country assignment and coordinate ranges were checked; no out-of-scope clean records or invalid coordinate pairs were found.
- Makita South Korea pagination is checked against the public directory's declared total and unique source IDs.
- Raw observations and request metadata are kept in separate SQLite tables; the raw JSON preserves source fields, including excluded out-of-scope rows.

## Source-specific scope and limitations

- **Bosch Australia:** 131 results for a Sydney-centered 50 km search. This is a partial locator sample, not national coverage; pagination and national totals are unverified. Coordinates came from Bosch's public response.
- **Bosch Singapore:** the visible official dealer table was extracted. Its expected total and completeness beyond that table are unverified.
- **Bosch Hong Kong:** the official Traditional Chinese dealer table was extracted. Macau rows remain in raw observations and are excluded from the Hong Kong clean dataset. The separate map locator is still broken.
- **Makita Singapore:** all 45 dealer cards on the official Find a Dealer page were extracted. The official company page also supplied the address, phone and email for its owned wholesale distributor; it is recorded separately and is not counted as an independent dealer. The dealer page does not provide an authoritative network total or explicit authorization statement for every listing.
- **Makita Japan:** five named company headquarters/plant/office/distribution locations are included as non-dealer records. Aggregate branch and sales-office counts were not expanded into individual records.
- **Makita South Korea:** all pages returned 320 unique directory entries, matching the public API's declared total across 27 pages. This validates the directory pagination, not the completeness of the company's entire network.
- **Other company-country pairs:** no extraction was attempted where the existing matrix did not establish an accessible public dealer source. Prior access restrictions and unknown coverage are listed in `unavailable_combinations.csv`; these are not zero-dealer claims.

Extraction errors recorded: 0.

Deliverables: `database/dealer_intelligence.sqlite`, `exports/dealer_records.csv`, `exports/dealer_intelligence.xlsx`, `exports/coverage.csv`, `exports/unavailable_combinations.csv`, `exports/data_quality_issues.csv`, and `logs/extraction.log`.
