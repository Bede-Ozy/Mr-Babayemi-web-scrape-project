# Reconnaissance Limitations

**Review date:** 2026-12-09
**Status:** Phase 1 remains incomplete; the companion matrix records
limitations per company-country pair. The user authorized extraction from
these findings; current extraction coverage is reported in
`extraction_report.md`.

## Company-specific gaps

- **Bosch Professional:** The official global selector supplied country entry
  URLs for all 20 target markets. Australia returned 131 results for a Sydney
  query, with a Google map and radius filters; a public POST/JSON request was
  verified but its request body, nested schema and pagination were not
  characterized. Singapore's official table exposed dealer records but no
  profile, map or pagination control. Hong Kong's Traditional Chinese dealer
  table lists dealer names, addresses, phone numbers and fax numbers; its
  separate map locator raised `TypeError` (`null.toString()`) before usable
  results. Japan's map/search page loaded, but the test query returned no
  match and no record was verified. Indonesia and South Africa also exposed
  official map locators but raised the same error. Nigeria's locator showed
  Dealer and Service Center tabs and a map but raised that error; Lagos
  returned no results. Fourteen local locator workflows remain untested.
- **Hilti:** The official selector confirms all 20 localized sites. Homepage
  and navigation research was completed or attempted, but no independent
  dealer directory or dealer record was verified. This does not establish
  that directories are absent or that physical sites are company-owned.
- **Makita:** The official selector maps all 20 markets. Singapore's owned
  subsidiary/distribution role, Japan's listed branch/sales-office network,
  and Korea's direct-operated service centres are distinct from independent
  dealer records. Subsequent extraction processed the official Singapore
  dealer finder (45 listings) and South Korea dealer directory (320 listings,
  27 pages); these do not resolve coverage in the other 18 markets. The
  role/ownership of the named Indonesia and Kazakhstan contacts remains
  unknown. Local/regional pages were inaccessible in Taiwan, Malaysia, UAE
  and Australia (HTTP 403); the regional pages used for Egypt, Morocco and
  Nigeria were inaccessible or failed at transport level. Turkey's
  alternative Reis Makina destination also failed to resolve.
- **Milwaukee Tool:** The Asia regional homepage was partially accessible and
  made a general authorized-distributor reference. Its linked service-centre
  page returned 403 and ordinary browser navigation timed out. No country
  coverage or locator results were verified. Other target-market sources
  were not established in this pass.

## Evidence and interpretation limits

- A country selector or localized website does not prove a dealer network or
  accessible directory.
- A directory not found on a reviewed homepage is not evidence that none
  exists.
- A blocked or failed page does not mean the market has no dealers.
- Bosch's Google Maps requests (`gen_204`, `GetViewportInfo`) are map-provider
  traffic, not dealer data. The verified Australian dealer POST endpoint is
  documented in `api_discovery.md`; its complete payload schema and
  pagination remain unverified.
- Makita South Korea's directory declares 320 entries over 27 pages, and
  extraction matched that total. This is a directory count, not an
  independently verified company-wide network total. Other source-wide
  totals remain unverified unless explicitly stated in the extraction report.
- No complete company-wide dealer total was established for the remaining
  markets; profiles, result caps and pagination remain unverified for
  accessible sources without a complete-list signal.
- No pair is classified as having zero dealers.

## Boundaries followed

- No login, CAPTCHA, Cloudflare or bot-protection challenge was bypassed.
- No private endpoint, credential, token or authenticated service was
  accessed.
- During Phase 1, no bulk requests, data extraction, geocoding or profile
  harvesting was performed. The later bounded source extraction is recorded
  separately and did not geocode addresses.
- Any future work must follow source terms, robots instructions and rate
  limits.
