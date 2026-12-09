# Phase 1 Reconnaissance Report

**Review date:** 2026-12-09
**Status:** Initial findings only; Phase 1 is not complete.

## Scope and evidence standard

The review is limited to the four official company starting points and the 20
target markets. A country website, a company store, a service centre and an
independent dealer are different evidence types. A local website or office
does not prove a public dealer directory exists. A page that could not be
accessed does not prove that the company has no local presence.

The companion `country_availability_matrix.csv` has one record for each
country/company combination. Statuses report what was verified in this
reconnaissance pass, not total commercial coverage.

## Websites investigated

| Company | Official entry point | Verified observation |
|---|---|---|
| Bosch Professional | <https://www.bosch-professional.com/> | Global dispatcher explains the professional power-tools business and offers regional location choices. Search-indexed official pages refer to a Bosch Professional Dealer Search, but no target-country locator page or behavior was verified in this pass. |
| Hilti | <https://www.hilti.group/en> | Official global location selector lists country-specific destinations. All 20 target markets were found in that selector. Representative local home pages were retrieved for Australia, Singapore, Turkey, UAE and South Africa; those home-page snapshots did not establish an independent dealer listing. |
| Makita | <https://www.makita.biz/product/> | Official Products/Support page instructs visitors to select a Country/Region for local products/services and says sales subsidiaries can help. The accessible page did not expose a verified 20-country dealer list or dealer profile data. |
| Milwaukee Tool | <https://www.milwaukeetool.asia/> | Public retrieval returned HTTP 403; integrated browser showed Cloudflare “Performing security verification.” No attempt was made to bypass this restriction. |

## Country coverage

### Confirmed

- Hilti's global location chooser lists each of the 20 target countries and
  links to a localized domain. This confirms localized web destinations only;
  it does not confirm a dealer/distributor directory or a record count.
- Bosch's global selector is region-based and the brand's official indexed
  material refers to a local Dealer Search. Country-level coverage for the
  target set remains unresolved.
- Makita's global selector provides a country/region path, but the available
  extraction did not establish per-country dealer pages.

### Unverified

- For Bosch, Makita and Milwaukee, country-level dealer/distributor availability
  remains inconclusive in this pass.
- For Hilti, local web presence is verified, but a directory of independent
  dealers is not. Any Hilti-owned stores, sales offices or service sites would
  need separate classification.
- No company-country pair is classified as having zero dealers. The lack of a
  verified public directory is not evidence of zero records.

## Locator and page behavior inspected

- The root Bosch dispatcher was retrieved in text and raw HTML forms; it
  exposes regional choices. A retailer/dealer search is referenced by official
  indexed Bosch content. The local dealer-search UI, maps, profiles and
  pagination were not successfully opened.
- Hilti's global country selector was retrieved, and representative local
  pages were inspected. Those page snapshots primarily contained product,
  support and service content. No independent reseller locator or public
  dealer profile schema was confirmed.
- Makita's global Products/Support text and raw page were inspected. It is a
  country/region-selection landing page; no directory records, filters or
  pagination were extracted.
- Milwaukee Tool Asia was blocked by the site's security verification. No
  dynamic behavior was inspected.
- No Playwright response/XHR/fetch capture was completed. No embedded map
  requests or API responses were verified. No endpoint is promoted as usable.

## Fields observed

No dealer profile fields were verified from a dealer profile. The target schema
therefore remains a project requirement, not an observed source schema:
`dealer_name`, `address`, `phone_number`, `country`, `email_address`,
`latitude`, `longitude`, `company_source`, `source_url`, `extraction_date`,
`gps_source`, `record_status`.

## Technical approaches and results

| Approach | Result |
|---|---|
| Public text retrieval of official entry points | Worked for Bosch, Hilti Group, Makita Global and several Hilti local home pages. |
| Raw HTML retrieval | Worked for Bosch dispatcher and Makita Global page; supports discovery of page structure but was not sufficient to establish locator behavior. |
| Integrated browser navigation | Milwaukee loaded a Cloudflare verification screen. Several other official homepages returned browser load errors even when text retrieval worked. |
| Search-indexed official content | Bosch dealer-search terminology was visible in indexed results; exact target-country pages were not verified. |
| Live network/API inspection | Not completed. No endpoint, method, parameters, pagination, counts or response fields were confirmed. |

## Initial method recommendations

- Use each company's official country selector first, then inspect locally
  selected pages in a browser. Keep country-specific source adapters separate
  if URL, language or directory behavior differs.
- Prefer a documented public directory or a public browser-visible endpoint
  only after confirming its terms, unauthenticated accessibility, request
  parameters, pagination and record types.
- Use Playwright for locator interactions and JS-rendered content when allowed;
  use Requests/HTTPX only for verified public endpoints/pages, with conservative
  rates.
- Keep company-owned sites and service centres distinct from independent
  dealers/distributors. Do not infer a total from an incomplete search radius.
- Do not use or reverse-engineer private endpoints, bypass CAPTCHAs/bot checks,
  or treat access-denied pages as empty data.

## What remains before Phase 1 can be marked complete

See `PROJECT_STATUS.md` and `HANDOFF.md`. At minimum, inspect official
country/regional pages and directory behavior for all company-country pairs,
or document a specific unresolved access limitation with evidence. Update the
matrix and the other four required Phase 1 outputs before starting extraction.
