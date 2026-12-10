# Nigeria Dealer Investigation

**Review and extraction date:** 2026-12-10  
**Database run:** Run 3

## Client summary

Run 2's Nigeria zero meant Nigeria was **not processed** in that run. It did
not mean Bosch or its competitors had no dealers. The reported earlier scrape
of approximately 30 Nigerian records could not be located in the project
files, extraction logs, database, or available history, so those records
cannot be compared or verified.

The official Bosch Professional locator has now returned **189 distinct
Bosch-listed regular-dealer records** from 38 searches. Hilti's official
Nigeria profile separately verifies **Anker Support Services Ltd.** as an
authorized importer/distributor and describes a Lagos showroom. These results
are useful evidence of channel presence, but they are **not a complete
national census**.

## Verified Nigeria records

| Company | Verified records | Classification | Important limitation |
|---|---:|---|---|
| Bosch Professional | 189 | Site-listed regular dealers | Partial locator sample; no national total or pagination |
| Hilti | 1 | Authorized importer/distributor | One company profile and Lagos showroom, not a national outlet list |
| Makita | 0 verified | Unknown | Official selector routed Nigeria to Makita Belgium, which failed at transport level |
| Milwaukee Tool | 0 verified | Unknown | Only a regional source was verified; its service-centre page returned HTTP 403 |

Zero verified records for Makita or Milwaukee here means no qualifying public
Nigeria listing was verified in this investigation. It is not a finding that
either company has no Nigerian dealers.

## Bosch locator method and coverage

Source: [Bosch Professional Nigeria dealer locator](https://www.bosch-professional.com/ng/en/dealers/). The page-triggered public request was
`POST https://www.bosch-professional.com/ng/en/dealers/dealers`.

- A JavaScript startup error appears on the page, but it does not prevent
  searching after selecting a valid place-autocomplete suggestion. The
  earlier failed attempt did not establish that the directory was empty.
- The extraction used 38 place-autocomplete centres: all 36 state capitals,
  the Federal Capital Territory, and a separate Lagos metropolitan centre.
  Each request used the locator's 100 km radius and its
  `regular-dealer` filter. Requests were spaced by 0.75 seconds.
- The 38 successful searches returned 680 result hits. Overlap between
  searches produced 491 repeated source-ID hits; these were deduplicated to
  189 distinct Bosch records. Each record retains Bosch's source ID, returned
  address/contact/coordinate values, and the search hits that found it.
- The locator returned 159 hits with a reported distance greater than the
  selected 100 km radius. This is the locator's own response behavior; the
  results were not silently discarded or treated as a strict geographic
  boundary.
- A separate Lagos test returned 75 results at 20 km and 91 at 100 km. These
  counts illustrate why one search radius or one city cannot be treated as a
  national total.

The records' source-reported city labels are concentrated in Lagos (78),
Port Harcourt (21), Abuja (14), Kano (8) and Ibadan (6), with listings also
returned for other cities. These labels describe the Bosch records, not
complete coverage of each city or state.

### Bosch record quality

- All 189 records have a source ID, address, and Bosch-provided latitude and
  longitude. Coordinates were copied from Bosch's public response; no
  geocoding was used.
- 1 record has a phone number; 72 have an email address. The remaining fields
  are NULL where Bosch did not publish a value.
- The API identifies the results as `regular_dealer`; the project classifies
  them as `site_listed_dealer`. This does not prove that each business is
  independently owned or establish a broader authorization status.
- Search parameters, source requests, response hashes, raw locator records,
  overlap hits, and clean records are retained in the database.

## Other Nigerian channel and service evidence

- **Hilti:** [Hilti's official distributor profile](https://www.hilti.com.ng/articles/meet-our-hilti-distributor)
  identifies Anker Support Services Ltd. as an authorized importer and
  distributor since 2016, and describes a showroom on Adeola Odeku Street,
  Victoria Island, Lagos (next to GT Bank). The profile gives no street
  number, phone, email, or GPS coordinates. It also mentions sales
  representatives in Abuja and Port Harcourt, but does not verify physical
  dealer outlets there; those were not counted as separate records.
- **Bosch service centre:** Bosch's locator page separately lists MDS
  Logistics Ltd. as a Bosch Service Centre at 2, Soji Adepegba Street, off
  Allen Avenue, Ikeja, Lagos. It is a service location, not a dealer record;
  its ownership relationship to Bosch is unverified, so it is kept separate
  from the 189 dealer count.
- **Makita and Milwaukee:** No Nigeria-specific public dealer list was
  verified. The Makita Nigeria route to Belgium failed at transport level.
  Milwaukee's reviewed source was regional, and the service-centre page
  returned 403. The candidate sites `cwoermann.com` and `mamtus.com` could
  not be retrieved at transport level; search-engine CAPTCHA challenges were
  not bypassed. Unverified suggestions were not added as dealer records.

## Why the earlier count remains unresolved

The current Run 1 and Run 2 database contents had no Nigeria clean records,
raw observations, or source requests. Run 2's coverage row says the pair was
not attempted. No earlier Nigerian scrape file or source evidence supporting
the approximately 30-record claim was found, so no missing-record comparison
is possible. The reported count may have come from a different, narrower
search or another dataset, but that cannot be confirmed without the original
file or source list.

The client-mentioned estimate of roughly 100 dealers was not used as a target
or expected total. Bosch exposes no nationwide total or pagination, and the
38 searches remain a partial sample; actual company-network completeness is
unverified.

## Record access and next step

The full cleaned records are in
[`exports/dealer_records.csv`](../exports/dealer_records.csv) and the raw
observations and run history are in
[`database/dealer_intelligence.sqlite`](../database/dealer_intelligence.sqlite).
Filter the export by `country = Nigeria`; use `company_source` and
`business_type` to distinguish Bosch-listed dealers from Hilti's distributor.

Continue the 80-pair extraction in a fresh run, preserving Runs 1–3. Keep the
Nigeria locator marked partial, and do not describe the 189 Bosch records as
the complete national network. Future client-facing screens should prioritize
dealer/distributor comparisons by country, keep service centres separate, and
explain missing or partial coverage in plain language.
