# Phase 1 Reconnaissance Report

**Review date:** 2026-12-09
**Status:** Phase 1 remains incomplete. The user subsequently authorized
extraction from these findings; extraction results are recorded separately in
`extraction_report.md`.

## Scope and evidence standard

This review covers Bosch Professional, Hilti, Makita and Milwaukee Tool in the
20 countries listed in `config/target_countries.json`. The companion
`country_availability_matrix.csv` contains exactly one row per company-country
pair and records the official source URL, observed evidence and research
limitations.

An official country website or selector route does not establish a public
dealer directory. A company subsidiary, branch, sales office, store, service
centre, authorized service centre and independent dealer are separate
categories. No country is marked as having zero dealers solely because a
directory or result was not verified.

## Findings by company

| Company | Verified evidence | Unresolved |
|---|---|---|
| Bosch Professional | The official global selector links entry pages for all 20 markets. Australia returned 131 Sydney results with a Google map and radius filters; Singapore and Hong Kong expose dealer tables; Japan, Indonesia, South Africa, Hong Kong and Nigeria have local map/search pages. | Hong Kong, Indonesia, South Africa and Nigeria locators raise `TypeError` (`null.toString()`) before usable results. Japan's Tokyo query returned no match. Fourteen local locator workflows remain untested. Australia pagination and richer profiles are unresolved. |
| Hilti | The official global selector links all 20 localized country sites. Country homepage/navigation reviews were completed or attempted; Singapore navigation/footer inspection found company/contact links but no dealer/store locator link. | No independent dealer records were verified. Homepage-level research cannot establish that no directory exists, nor classify physical locations as company-owned. |
| Makita | The official selector maps all 20 markets to country or regional sites. Makita Singapore Pte Ltd is identified as a wholly owned subsidiary and wholesaler/distributor. The Japan page lists 21 branches and 129 sales offices. Korea separates `직영서비스센터` (direct-operated service centres) from `공식서비스센터` (official service centres). Kazakhstan and Indonesia pages name local entities and provide contacts. | No independent dealer directory was verified during the reconnaissance review. Subsequent extraction verified the official Singapore dealer finder and South Korea dealer directory; remaining country coverage and ownership/business roles noted in the matrix remain unresolved. |
| Milwaukee Tool | The Asia homepage was visible through ordinary public browsing and mentions authorized distributors generally; it links a service-centre finder. | The service-centre page returned 403 through public retrieval and browser navigation timed out. No bypass was attempted. Country-specific coverage for all target markets remains unverified. |

## Country entry points and coverage

- **Bosch Professional:** The global selector at <https://www.bosch-professional.com/>
  lists official country entry pages for the full 20-country scope. The URLs
  are recorded individually in the matrix. Australia, Japan, Hong Kong,
  Indonesia, South Africa and Nigeria were followed to public locator pages;
  Singapore's dealer table was also opened. Australia returned results;
  Singapore and Hong Kong expose static dealer records; Japan's test query
  did not resolve; Hong Kong, Indonesia, South Africa and Nigeria locators
  had runtime errors. The other 14 local locator workflows remain untested.
- **Hilti:** The official global selector links a localized site for each of
  the 20 markets. The inspected or attempted homepage/navigation views did not
  verify independent dealer records. Local stores, service centres and
  sales-office ownership remain unclassified unless directly stated in the
  matrix.
- **Makita:** The official country/region selector routes all 20 markets.
  Some countries share regional destinations: Egypt routes to the UAE site;
  Nigeria and Morocco route to Makita Belgium. These mappings do not prove
  country-specific dealer coverage. See the matrix for the destination and
  access outcome for each market.
- **Milwaukee Tool:** Only the Asia regional source was inspected. Its general
  authorized-distributor statement and service-centre link are not evidence
  of coverage in any particular target country.

## Classified observations

### Dealer/distributor records

- Bosch Australia's official Dealer tab displayed 131 records for a Sydney
  search. Result cards exposed business name, address, phone, distance and a
  route link. The locator's labels verify Bosch-listed dealer/partner records;
  independent ownership and country-wide completeness were not established.
- Bosch Singapore's official dealer page displayed a table with Company Name,
  Address, Phone Number and Fax Number columns. A clicked row did not open a
  separate profile; no map or pagination was visible on this page.
- Bosch Hong Kong's official Traditional Chinese dealer page displayed dealer
  names, addresses, phone numbers and fax numbers. No map, filters, profiles
  or pagination were visible in the table.
- No independent dealer records were verified for Hilti or Milwaukee during
  reconnaissance, nor for the remaining untested Bosch markets. This is not
  evidence that any of those markets has zero dealers.
- Subsequent extraction verified 45 site-listed Makita Singapore dealer cards
  and 320 Makita South Korea directory records. The extraction report
  distinguishes these from five Makita Japan company-network locations.

### Company or service locations

- Bosch Nigeria displays a separate Service Center tab. Its footer lists a
  “Bosch Service Centre” at MDS Logistics Ltd in Ikeja, Lagos; the operator's
  ownership relationship to Bosch was not established.
- Makita Singapore Pte Ltd is explicitly described as a wholly owned
  subsidiary and wholesaler/distributor; it is not an independent dealer.
- Makita Japan's listed branches and sales offices are company-network
  locations, not verified independent dealer records.
- Makita Korea explicitly labels one category `직영서비스센터` (direct-operated
  service centres) and a separate category `공식서비스센터` (official service
  centres). The latter's ownership is not established.

### Country websites without verified dealer information

Hilti's localized websites were confirmed through the official selector, but
the inspected homepage/navigation evidence did not establish independent
dealer information. During reconnaissance, Makita's reviewed pages established
some company/contact/service facts but no independent dealer listing; later
extraction verified directories in Singapore and South Korea. Other country
conclusions are limited to pages reviewed and are not negative claims about
the existence of additional directories.

## Locator behavior and network discovery

- **Bosch Nigeria:** The official page visibly exposes Dealer and Service
  Center tabs, a location field and a Google map. A JavaScript
  `TypeError` (`null.toString()`) occurred; a Lagos search returned no dealer
  results. No result profiles, filter behavior or pagination were observed.
- **Bosch Indonesia and South Africa:** Each official local page links to a
  map-based Dealer Search with separate Dealer and Service Center tabs. Both
  pages raise `TypeError` (`null.toString()`) on initialization, before
  usable dealer results are shown.
- **Bosch Australia:** The official local page links
  <https://www.bosch-pt.com.au/au/en/dl/dealerlocator/dealersearch/>. A normal
  Sydney search returned 131 results and a map. Result cards showed name,
  address, phone, distance and a route link. The radius filter offered 5, 25,
  50 and 100 km. Selecting a result displayed a map-focused detail view, not
  a separate rich profile. No pagination control was observed in the reviewed
  view.
- **Bosch Singapore:** The official dealer list at
  <https://www.bosch-pt.com.sg/sg/en/dealerlist/> contains a static table with
  Company Name, Address, Phone Number and Fax Number. Its linked Service
  locator was not tested.
- **Bosch Hong Kong:** The official Traditional Chinese dealer list at
  <https://www.bosch-pt.com.hk/hk/zh/dealerlist/> exposes dealer names,
  addresses, phone numbers and fax numbers. Its separately linked map locator
  redirected to `/hk/zh/dealers/`, displayed a map and Dealer tab, then raised
  `TypeError` (`null.toString()`) before usable results.
- **Bosch Japan:** The official Japanese locator loads a map and search field
  for postal code, municipality or retailer name. A Tokyo text query returned
  a no-match message; a postal-code suggestion appeared but was not selected,
  so dealer results were not verified.
- **Bosch network traffic:** Ordinary locator use showed Google Maps traffic,
  including `gen_204` and `GetViewportInfo`. These are map-related requests,
  not dealer-data endpoints. A page-triggered Bosch Australia XHR/fetch
  response is documented in `api_discovery.md`.
- **Hilti:** No public dealer-data endpoint or dealer profile schema was
  confirmed.
- **Makita South Korea:** Subsequent normal UI pagination exposed a public
  dealer-list JSON request; the verified endpoint, fields, page count and
  extraction scope are documented in `api_discovery.md`.
- **Milwaukee Tool:** The service-centre destination was inaccessible through
  ordinary browsing, so its locator behavior was not inspected.

At reconnaissance time, Bosch Australia's visible results exposed business
name, address, phone, distance and route link; the Singapore table exposed
company name, address, phone and fax. The later extraction schema and source
field completeness are documented separately; the project record schema is
`dealer_name`, `address`, `phone_number`, `country`, `email_address`,
`latitude`, `longitude`, `company_source`, `source_url`, `extraction_date`,
`gps_source` and `record_status`.

## Access limitations and boundaries

- Runtime errors in the Bosch Indonesia, South Africa and Nigeria locators
  prevented confirmation of records. Fifteen Bosch local locator workflows
  remain untested. Australia's
  pagination/richer profile behavior and Japan's usable search results remain
  unresolved.
- Several Makita destinations returned HTTP 403 or transport-level failures;
  exact outcomes are recorded in the matrix. No repeated retries or
  access-control bypasses were made.
- Milwaukee's service-centre page returned 403 and browser navigation timed
  out. No CAPTCHA, Cloudflare or bot check was bypassed.
- During Phase 1, no bulk extraction, database, backend API or frontend work
  was performed. The later extraction implementation and its limits are
  recorded in `extraction_report.md`.

## Phase 1 exit status

The matrix and reports preserve unresolved country-specific locator and
accessibility gaps, so Phase 1 remains **in progress** and is not claimed
complete. At the user's direction, extraction began using the available
evidence; see `extraction_report.md`, `PROJECT_STATUS.md` and `HANDOFF.md` for
the current extraction status and remaining work.
