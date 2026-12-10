# Extraction coverage and data quality

**Run ID:** 3
**Extraction date (UTC):** 2026-12-10
**Overall status:** Partial; the dataset is not a complete country-wide inventory.

## Results

- Clean records: **1137** (989 dealer/distributor records; 142 authorized service-point records; 6 other non-dealer records).
- Company-country pairs with dealer/distributor records: **8 of 80**; additional pairs with service-location records: **1**.
- Source listings extracted: **6**; partial locator samples: **3**; company-location-only sources: **1**.
- Pairs not extracted or without dealer coverage: **72**; prior access limitations: **22**; extraction errors: **0**.
- Raw observations: **1139**, including 2 out-of-scope records retained only in raw data.

## Records by company

| Company | Clean records |
|---|---:|
| Bosch Professional | 404 |
| Hilti | 1 |
| Makita | 732 |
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
| Nigeria | 190 |
| Philippines | 219 |
| Singapore | 106 |
| South Africa | 0 |
| South Korea | 320 |
| Taiwan | 0 |
| Thailand | 142 |
| Turkey | 0 |
| UAE | 0 |
| Vietnam | 0 |

## Record categories

| Business type | Count |
|---|---:|
| authorized_service_point | 142 |
| company_distribution_center | 2 |
| company_head_office | 1 |
| company_office | 1 |
| company_owned_distributor | 1 |
| company_plant | 1 |
| distributor | 1 |
| site_listed_dealer | 988 |

## Quality checks

- Quality issues: 3 total (0 errors, 3 warnings).
- Duplicate clean records: 0; missing names: 0; missing addresses: 2; missing source URLs: 0.
- Missing phone values: 424; missing email values: 942; missing coordinate pairs: 633; valid coordinate pairs: 504. Missing source values remain NULL and were not imputed.
- Country assignment and coordinate ranges were checked; no out-of-scope clean records or invalid coordinate pairs were found.
- Makita South Korea pagination is checked against the public directory's declared total and unique source IDs.
- Raw observations and request metadata are kept in separate SQLite tables; the raw JSON preserves source fields, including excluded out-of-scope rows.

## Source-specific scope and limitations

- **Bosch Australia:** 131 results for a Sydney-centered 50 km search. This is a partial locator sample, not national coverage; pagination and national totals are unverified. Coordinates came from Bosch's public response.
- **Bosch Nigeria:** 189 distinct source IDs from 38 successful 100 km place searches covering the 36 state capitals, FCT and Lagos metropolitan centre. The API returned 680 hits, including 491 overlaps and 159 hits with reported distances beyond 100 km. It publishes no national total or pagination; this is a partial sample, not a country-wide inventory.
- **Hilti Nigeria:** one official profile for Anker Support Services Ltd., an authorized importer/distributor with a described Lagos showroom. This is not a nationwide outlet directory; street number, phone, email and GPS are not published in the profile.
- **Bosch Singapore:** the visible official dealer table was extracted. Its expected total and completeness beyond that table are unverified.
- **Bosch Hong Kong:** the official Traditional Chinese dealer table was extracted. Macau rows remain in raw observations and are excluded from the Hong Kong clean dataset. The separate map locator is still broken.
- **Makita Singapore:** all 45 dealer cards on the official Find a Dealer page were extracted. The official company page also supplied the address, phone and email for its owned wholesale distributor; it is recorded separately and is not counted as an independent dealer. The dealer page does not provide an authoritative network total or explicit authorization statement for every listing.
- **Makita Philippines:** 219 dealer records were retrieved from 219 of 219 public sitemap detail pages. The sitemap is not an authoritative active-dealer total; unavailable contact fields and coordinates remain NULL.
- **Makita Thailand:** 142 Authorized Service Point records were retrieved from 77 of 77 province pages. These are service locations with unverified ownership, not dealer records; coordinates were retained only when explicitly present in official map links.
- **Makita Japan:** five named company headquarters/plant/office/distribution locations are included as non-dealer records. Aggregate branch and sales-office counts were not expanded into individual records.
- **Makita South Korea:** all pages returned 320 unique directory entries, matching the public API's declared total across 27 pages. This validates the directory pagination, not the completeness of the company's entire network.
- **Other company-country pairs:** no extraction was attempted where the existing matrix did not establish an accessible public dealer source. Prior access restrictions and unknown coverage are listed in `unavailable_combinations.csv`; these are not zero-dealer claims.

Extraction errors recorded: 0.

Deliverables: `database/dealer_intelligence.sqlite`, `exports/dealer_records.csv`, `exports/dealer_intelligence.xlsx`, `exports/coverage.csv`, `exports/unavailable_combinations.csv`, `exports/data_quality_issues.csv`, and `logs/extraction.log`.
