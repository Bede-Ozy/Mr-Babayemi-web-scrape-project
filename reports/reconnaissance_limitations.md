# Reconnaissance Limitations

**Review date:** 2026-12-10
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
  official map locators but raised the same error. Nigeria initially showed
  the same startup error and a search with no selected place suggestion did
  not produce usable records. Follow-up testing selected a valid autocomplete
  result and successfully used the public dealer request; its national
  completeness remains unverified. Fourteen local locator workflows remain
  untested.
- **Hilti:** The official selector confirms all 20 localized sites. Homepage
  and navigation research was completed or attempted. A Nigeria article
  identifies Anker Support Services Ltd. as an authorized importer/distributor
  and describes a Lagos showroom; it is not a nationwide dealer directory.
  This does not establish that other markets have no directories or that
  physical sites are company-owned.
- **Makita:** The official selector maps all 20 markets. Singapore's owned
  subsidiary/distribution role, Japan's listed branch/sales-office network,
  and Korea's direct-operated service centres are distinct from independent
  dealer records. Run 2 extracted dealer pages in the Philippines and
  Authorized Service Point locations in Thailand in addition to the Singapore
  dealer finder and South Korea directory. These sources do not resolve
  coverage in other markets. The role/ownership of the named Indonesia and
  Kazakhstan contacts remains unknown. Local/regional pages were inaccessible
  in Taiwan, Malaysia, UAE and Australia (HTTP 403); the regional pages used
  for Egypt, Morocco and Nigeria were inaccessible or failed at transport
  level. Turkey's alternative Reis Makina destination also failed to resolve.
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
  traffic, not dealer data. The Australia and Nigeria public dealer POST
  endpoints are documented in `api_discovery.md`. Nigeria has no observed
  nationwide total or pagination; its results include some entries with
  source-reported distances beyond the selected radius.
- Makita South Korea's directory declares 320 entries over 27 pages, and
  extraction matched that total. This is a directory count, not an
  independently verified company-wide network total. Other source-wide
  totals remain unverified unless explicitly stated in the extraction report.
- No complete company-wide dealer total was established for the remaining
  markets; profiles, result caps and pagination remain unverified for
  accessible sources without a complete-list signal.
- No pair is classified as having zero dealers.

## Extraction follow-up (2026-12-10)

- Run 2 retrieved all 219 Makita Philippines location detail pages exposed by
  the public sitemap. They were classified as site-listed dealers from the
  official page category; two records have no published address. The sitemap
  is not an authoritative active-dealer total.
- Run 2 checked all 77 province links exposed by the Makita Thailand
  Authorized Service Point locator and extracted 142 service locations.
  Official map-link coordinates were used without geocoding. Ownership is
  unverified, so these records are not dealer counts.
- All 331 Run 2 source requests succeeded. The 23 earlier access-limitations
  remain unresolved; successful extraction in the Philippines and Thailand
  does not resolve other markets or establish a complete national network.
- The Run 2 database contains no Nigeria clean records, raw observations or
  source requests; Nigeria was explicitly not attempted, so Run 2's zero is
  not a failed extraction or evidence of no dealers. No earlier ~30-record
  Nigerian dataset was found in the inspected project files, logs or database.
- The Bosch Nigeria locator returns results after a valid place-autocomplete
  suggestion is selected. A 100 km Lagos query returned 91 results; an earlier
  20 km query returned 75. Follow-up extraction uses overlapping searches
  centred on the 36 state capitals, FCT and Lagos metropolitan centre. The
  public locator supplies no national total or pagination, and results outside
  the selected radius prevent a completeness claim.
- Hilti's official profile verifies Anker Support Services Ltd. as an
  authorized importer/distributor and describes a Lagos showroom. It does not
  give a complete street number or contact/GPS fields, and does not enumerate
  the national network. Makita's Nigeria route failed at transport level;
  Milwaukee's reviewed source was regional and its service-centre page
  returned 403. No restrictions were bypassed.

## Boundaries followed

- No login, CAPTCHA, Cloudflare or bot-protection challenge was bypassed.
- No private endpoint, credential, token or authenticated service was
  accessed.
- During Phase 1, no bulk requests, data extraction, geocoding or profile
  harvesting was performed. The later bounded source extraction is recorded
  separately and did not geocode addresses.
- Any future work must follow source terms, robots instructions and rate
  limits.
