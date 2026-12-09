# API and Network Discovery

**Review date:** 2026-12-09
**Status:** No public dealer-data endpoint has been verified.

## Findings

| Company | Pages examined | Endpoint finding |
|---|---|---|
| Bosch Professional | Global dispatcher; search-indexed references to official Dealer Search | No endpoint inspected or verified. The local Dealer Search page was not loaded. |
| Hilti | Global location selector; representative localized home pages | No dealer locator request or endpoint inspected. Localized sites establish country destinations, not API availability. |
| Makita | Global Products/Support page and raw HTML | No dealer API, JSON feed or pagination request was verified. |
| Milwaukee Tool | Official Asia root | HTTP 403 / bot-verification challenge prevented page inspection. No endpoint investigation attempted beyond the public page. |

## Endpoint register

There are currently no endpoint records. Do not interpret this as evidence that
no endpoint exists. No endpoint URL, method, parameters, response format,
pagination behavior, total count, data fields or cookie/session requirement was
observed and verified.

## Safe follow-up procedure

When an official locator can be opened without bypassing controls:

1. Read applicable terms and robots guidance before automated requests.
2. Use a normal public browser session and observe only requests triggered by
   ordinary locator interactions (country selection, search, pagination).
3. Record request URL, method, public parameters, content type, response shape,
   page/cursor mechanism, total-count semantics and exposed fields.
4. Determine whether the request works without authentication, CAPTCHA
   bypasses, private tokens, or artificially retained session state.
5. Verify the endpoint against the public UI and keep request rates modest.
6. Do not persist cookies, credentials or sensitive response headers.

Stop and document an access restriction instead of attempting to circumvent
one. Treat any opaque/private endpoint as unusable unless the company
explicitly documents public access.
