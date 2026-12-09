# Preliminary Extraction Strategy

**Review date:** 2026-12-09
**Status:** Recommendations are provisional because country directories and
source schemas have not been verified. This is not authorization to begin bulk
extraction.

## Common rules

- Start with company-owned country selectors and official regional pages.
- Record source URL, access date, page/response status and business type.
- Build one source adapter per distinct locator/site behavior, not one scraper
  that assumes all countries share a schema.
- Prefer low-volume HTTPX/Requests for stable, verified public pages or APIs.
  Use Playwright only for ordinary browser interactions and JS-rendered pages.
- Respect terms, robots guidance, rate limits and access controls; stop on
  CAPTCHA, bot verification or access-denied responses.
- Store immutable raw observations separately from normalized records.
- Never infer GPS values or treat company outlets/service locations as
  independent dealers.

## Company-specific recommendations

### Bosch Professional

The global dispatcher is regional, and official indexed content refers to a
Dealer Search. First identify each target market's official Bosch Professional
site, then verify whether its locator presents dealers, ecommerce retailers,
or both. If the locator supports map/search interactions, inspect public
requests and pagination using a normal browser session. Do not assume the same
endpoint or dealer classifications across regions.

### Hilti

The official global location chooser supplies a localized domain for every
target country. First determine whether each local site exposes only Hilti-owned
stores/service centres or third-party authorized partners. Only the latter
should enter the independent dealer dataset, with separate business types.
Differentiate address/contact pages from store locators.

### Makita

Use the global Products/Support country/region selector to reach local company
sites or sales subsidiaries. Investigate local distributor/authorized dealer
directories and their coverage. The global landing page does not itself provide
a record feed. Retain the original local-language name/address fields.

### Milwaukee Tool

The official Asia site returned a bot-verification challenge/403 in this pass.
Do not automate through or bypass it. Retry only through ordinary public access
or an explicitly approved alternate official market site. If still blocked,
record the limitation and keep the affected country coverage inconclusive.

## Acceptance criteria before extraction

- Each in-scope country/company source URL is checked or explicitly marked
  inaccessible/inconclusive.
- Dealer vs distributor vs company location meanings are defined from source
  evidence.
- Pagination/search boundaries and completeness signals are known.
- Any endpoint has documented public accessibility and has been matched to UI
  results.
- A small, manually reviewed pilot and validation rules are approved before
  scheduled or bulk collection.
