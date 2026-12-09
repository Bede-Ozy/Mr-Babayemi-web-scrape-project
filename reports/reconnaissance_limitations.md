# Reconnaissance Limitations

**Review date:** 2026-12-09

## Observed access limitations

- Milwaukee Tool Asia returned HTTP 403 through public text retrieval and
  displayed a Cloudflare security-verification page in the browser. The
  restriction was not bypassed.
- The integrated browser reported load errors on Bosch, Hilti Group and Makita
  entry pages, although text retrieval succeeded for the official pages. This
  prevents claiming that their interactive browser behavior was tested.

## Scope and evidence gaps

- This was an initial review, not a complete page-by-page audit of 80
  company-country pairs.
- Only Hilti's global selector confirmed individual country website links for
  all 20 countries. A subset of Hilti local home pages was read, not all 20.
- Bosch's global page established regional choices; target-specific country
  site URLs and dealer locator workflows remain unverified.
- Makita's global page established a country/region selection path; the
  target-country destinations and local directory availability remain
  unverified.
- Milwaukee's target-country presence and directory availability remain
  unverified because the supplied regional domain was restricted.
- Dealer profile fields, company/dealer categories, search filters, result
  caps, pagination, map behavior, coordinates and contact fields were not
  verified from profiles.
- No browser network capture was completed. No public API/JSON endpoint,
  parameters, totals or session requirements are known.
- No authoritative expected dealer counts were found or checked.

## Interpretation limits

- An official country website does not prove a third-party dealer network.
- A failed browser load or blocked page does not prove that a directory is
  absent.
- A directory that cannot be found in this pass does not imply zero dealers.
- Search results are discovery aids; source claims require confirmation on the
  official destination.
- The availability matrix records verified discovery status and uncertainty,
  not comprehensive market coverage.

## Legal/technical boundaries followed

- No login, CAPTCHA, Cloudflare or bot-protection challenge was bypassed.
- No private endpoint, credential, token or authenticated service was accessed.
- No bulk requests, data extraction, geocoding or profile harvesting was
  performed.
- Respect each source's terms, robots instructions and rate limits during
  follow-up.
