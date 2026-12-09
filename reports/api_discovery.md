# API and Network Discovery

**Review date:** 2026-12-09
**Status:** Public Bosch Australia and Makita South Korea dealer-data requests
have been verified through ordinary UI interaction and used for bounded
extraction. Other endpoints remain unverified.

## Findings

| Company | Public page or interaction examined | Endpoint finding |
|---|---|---|
| Bosch Professional | Official country selector; Australia, Hong Kong, Indonesia, Japan, Nigeria and South Africa locator pages; Singapore and Hong Kong dealer tables | Australia: normal UI search returned 131 Sydney results. The page-triggered public `POST https://www.bosch-pt.com.au/au/en/dealers/dealers` returned HTTP 200 JSON with top-level keys `results`, `defaultFilters`, `filterCategories` and `offlineDealerLegal`. UI result fields included business name, address, phone, distance and route link; radius filters were 5/25/50/100 km. Request body, nested payload schema and pagination were not characterized. Singapore's static table has company/address/phone/fax columns. Hong Kong's Traditional Chinese table has dealer/address/phone/fax columns; its map locator raised `TypeError` (`null.toString()`). Japan showed a map/search UI but the test query yielded no record. Indonesia and South Africa exposed map locators but raised the same error, as did Nigeria. Google Maps `gen_204` and `GetViewportInfo` are provider traffic, not Bosch dealer data. |
| Hilti | Official 20-country selector and local homepage/navigation reviews | No dealer locator request or endpoint was verified. |
| Makita | Official global selector, Singapore Find a Dealer page, South Korea dealer directory | South Korea: ordinary page-2 UI pagination triggered a public JSON `GET`; the response declared 320 entries and 27 pages, with 12 records per page. The page-2 response matched the visible first card. All 27 pages were retrieved at a modest interval. Singapore's dealer cards were extracted from the official page HTML. |
| Milwaukee Tool | Asia regional homepage and linked service-centre page | The regional homepage was partially accessible; the service-centre page returned 403 and normal browser navigation timed out. No endpoint was inspected or bypassed. |

## Endpoint register

Bosch Australia's page-triggered
`POST https://www.bosch-pt.com.au/au/en/dealers/dealers`, HTTP 200, JSON.
The response's observed top-level keys are `results`, `defaultFilters`,
`filterCategories` and `offlineDealerLegal`. The endpoint was observed after
ordinary interaction with the public locator and matched the UI search, which
displayed 131 Sydney results. The request body, nested result schema, total
count semantics, pagination and use outside the UI were not verified. A single
UI-equivalent Sydney-centered 50 km query was used to collect the 131 displayed
records; it is not a nationwide inventory and no broader request pattern was
inferred.

Makita South Korea's official public dealer page,
<https://www.lkmakita.co.kr/customer/agency>, was also inspected through
ordinary browser interaction. Clicking page 2 caused the browser to request
`GET https://api.lkmakita.co.kr/api/call/agency/agencyList?pageNo=2&sidoCode=&gugun1=&addr1=`
and returned HTTP 200 JSON. Its `resultList` contained 12 objects; the first
object matched the visible `강원TOOL` card. The response fields included
`status`, `resultCode`, `resultMsg`, `data` and `responseDateTime`; `data`
included `totalCnt`, `pageNo`, `perPageCnt`, `pageLastNo`, `pageNumList`,
`numberOfElements` and `resultList`. Dealer fields included `sid`, `title`,
`tel`, `fax`, `sido1`, `gugun1`, `addr1`, `addr2`, `url` and `speType`.
The listing declares 320 entries across 27 pages (12 per page except the
last). All 27 pages were retrieved and yielded 320 unique source IDs,
matching the declared total. Requests were spaced by 0.75 seconds. No
coordinates were present; the UI's Naver links are address-search links, not
coordinates.

No other dealer-data endpoint has been verified. This is not evidence that
none exists. Google Maps `gen_204` and `GetViewportInfo` requests are not
Bosch dealer-data endpoints.

## Safe follow-up procedure

If an official locator becomes accessible without bypassing controls:

1. Review applicable terms and robots guidance.
2. Use normal public browser interactions only and observe requests caused by
   ordinary search, country selection and pagination.
3. Record only public request details needed to describe accessibility,
   response shape, pagination and exposed fields.
4. Verify any endpoint against visible results in the public locator.
5. Keep request rates modest and do not persist cookies, credentials or
   sensitive headers.

Stop and document access restrictions rather than circumventing them. Do not
probe private services or treat map-provider traffic as dealer data.
