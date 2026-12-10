# API and Network Discovery

**Review date:** 2026-12-10
**Status:** Bosch Australia and Nigeria and Makita South Korea public data
requests were verified through ordinary UI interaction. Run 2 also extracted
public Philippines sitemap pages and the Thailand province-based service
locator. Other endpoints remain unverified.

## Findings

| Company | Public page or interaction examined | Endpoint finding |
|---|---|---|
| Bosch Professional | Official country selector; Australia, Hong Kong, Indonesia, Japan, Nigeria and South Africa locator pages; Singapore and Hong Kong dealer tables | Australia: normal UI search returned 131 Sydney results; the page-triggered Bosch POST returned JSON. Nigeria: a valid Google Places selection enabled the official dealer POST, returning 91 Lagos results at 100 km. Its 38 city searches use a 100 km radius; source IDs, contact/address fields and business coordinates are present. No total or pagination is exposed, and some results exceed the selected radius. Singapore's static table has company/address/phone/fax columns. Hong Kong's Traditional Chinese table has dealer/address/phone/fax columns; its map locator raised `TypeError` (`null.toString()`). Japan showed a map/search UI but the test query yielded no record. Indonesia and South Africa exposed map locators but raised the same error. Google Maps `gen_204` and `GetViewportInfo` are provider traffic, not Bosch dealer data. |
| Hilti | Official 20-country selector and local homepage/navigation reviews; Nigeria distributor profile | The official Nigeria article confirms Anker Support Services Ltd. as an authorized importer/distributor and describes a Lagos showroom. No public national dealer endpoint or complete directory was verified. |
| Makita | Official global selector, Singapore Find a Dealer page, South Korea dealer directory, Philippines location sitemap and Thailand Authorized Service Point locator | South Korea: ordinary page-2 UI pagination triggered a public JSON `GET`; the response declared 320 entries and 27 pages, with 12 records per page. The page-2 response matched the visible first card. All 27 pages were retrieved at a modest interval. Singapore's dealer cards were extracted from the official page HTML. Philippines: all 219 public sitemap detail pages were retrieved and category/address fields were read from each page. Thailand: 77 province selector links from the official locator were retrieved, yielding 142 service-point cards with contact fields and coordinates from official Google Maps links. |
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

Bosch Nigeria's official locator page is
<https://www.bosch-professional.com/ng/en/dealers/>. A startup JavaScript
`TypeError` occurs, but it does not prevent searches after selecting a valid
Google Places autocomplete suggestion. The resulting page-triggered public
request is `POST https://www.bosch-professional.com/ng/en/dealers/dealers`.
The observed form fields are `longitude`, `latitude`, `radius` (metres), and
`filterParameters=regular-dealer`. The HTTP 200 JSON response has the same
top-level keys as Australia's endpoint: `results`, `defaultFilters`,
`filterCategories` and `offlineDealerLegal`. Each result contains a `dealer`
object with an ID, name, website, address/contact fields and `retailerTypes`;
the enclosing result includes `distance` and properties. A Lagos search
returned 91 results at 100 km (75 at 20 km in an earlier observed search).
The UI showed no page controls, and the payload exposed neither a nationwide
total nor pagination.

Run 3 searched 38 place-autocomplete centres at a 100 km radius: the 36 state
capitals, the Federal Capital Territory, and a separate Lagos metropolitan
centre. Centre coordinates were taken from suggestions selected in the
official locator; dealer coordinates were copied only from Bosch's response.
Overlapping results are deduplicated by Bosch source ID, while repeated search
hits and any differing payloads are retained in the raw observation. Some
returned `distance` values exceed 100 km, so the radius is not a strict
geographic boundary and these searches do not establish national completeness.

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

Hilti's official Nigeria distributor profile,
<https://www.hilti.com.ng/articles/meet-our-hilti-distributor>, identifies
Anker Support Services Ltd. as an authorized importer/distributor since 2016
and describes its Lagos showroom. It provides no full street number, phone,
email or GPS coordinates and does not enumerate all Nigerian locations.

No other dealer-data endpoint has been verified. This is not evidence that
none exists. Google Maps `gen_204` and `GetViewportInfo` requests are not
Bosch dealer-data endpoints.

## Additional public sources used in Run 2

Makita Philippines publishes location pages at
<https://clkmakita.ph/mapster-wp-location/> and lists them in
<https://clkmakita.ph/mapster-wp-location-sitemap.xml>. Its `robots.txt`
permits these location paths. The sitemap exposed 219 detail pages; all 219
were retrieved. Each page's displayed heading and category identified dealer
listings. Two records had no published address; all unavailable phone, email
and coordinate fields were left NULL. The site does not provide an
authoritative current dealer total or confirm that every listing remains
active.

Makita Thailand's official
<https://www.makita.co.th/Home/ASP> locator identifies its results as
“Authorized Service Point” locations. The public `ProvinceDD` selector
exposed 77 province links; all 77 pages were retrieved at a modest interval.
The pages yielded 142 distinct service-point records. Phone numbers were
available for all 142 and email for 118. Coordinates were present in official
store-map links for all 142 and were copied directly, without geocoding.
Ownership is not established, so these are classified as
`authorized_service_point`, not as dealers or company-owned locations. The
site's `robots.txt` returned 404; no access restriction or challenge was
encountered.

Across Run 2, all 331 recorded source requests succeeded. This includes the
prior supported Bosch and Makita sources; no request error was recorded.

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
