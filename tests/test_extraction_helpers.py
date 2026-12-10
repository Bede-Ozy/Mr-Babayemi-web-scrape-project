import unittest

from scripts.extract_dealers import (
    Extraction,
    breakdown,
    coordinates_from_google_query,
    coordinates_from_map_url,
    is_macau_listing,
    normalize_source_country,
    parse_bosch_nigeria_result,
    parse_hilti_nigeria_distributor,
    parse_makita_philippines_location,
    parse_makita_thailand_locations,
    stable_record_id,
)


class ExtractionHelperTests(unittest.TestCase):
    def test_map_link_coordinates_are_parsed_without_geocoding(self) -> None:
        self.assertEqual(
            coordinates_from_map_url(
                "https://www.google.com/maps/place/X/@1.4431617,103.8160302,15z"
            ),
            (1.4431617, 103.8160302),
        )
        self.assertEqual(coordinates_from_map_url("https://maps.google.com/"), (None, None))
        self.assertEqual(
            coordinates_from_google_query(
                "http://maps.google.com/maps?z=20&t=m&q=+13.859052+100.625143"
            ),
            (13.859052, 100.625143),
        )
        self.assertEqual(coordinates_from_google_query("https://maps.google.com/"), (None, None))

    def test_thailand_service_point_fields_come_from_locator_card(self) -> None:
        html = """
        <div class="card">
          <div class="card-header">Bang Khen</div>
          <div class="card-body">
            <h4 class="card-title">Chumpholohakit 888 Company Limited</h4>
            <p class="card-text font-weight-bold">367 Ramintra Road, Bangkok 10220</p>
            <a href="mailto:chumphol@example.test">chumphol@example.test</a>
            <p class="card-text font-weight-bold my-0">Mobile: 091 396 5566</p>
          </div>
          <div class="card-footer">
            <a href="http://maps.google.com/maps?z=20&t=m&q=+13.859052+100.625143">Go</a>
          </div>
        </div>
        """
        locations = parse_makita_thailand_locations(html)
        self.assertEqual(len(locations), 1)
        self.assertEqual(locations[0]["dealer_name"], "Chumpholohakit 888 Company Limited")
        self.assertEqual(locations[0]["address"], "367 Ramintra Road, Bangkok 10220")
        self.assertEqual(locations[0]["phone_number"], "091 396 5566")
        self.assertEqual(locations[0]["email_address"], "chumphol@example.test")
        self.assertEqual(
            coordinates_from_google_query(locations[0]["map_url"]),
            (13.859052, 100.625143),
        )

    def test_philippines_location_category_and_missing_fields_are_preserved(self) -> None:
        html = """
        <main class="site-main mapster-wp-location-single-page">
          <h1>PACIFIC HARDWARE ENTERPRISES</h1>
          <h2>DEALERS</h2>
          <div class="post_content">
            <h4>Gov. Lim Avenue, Zamboanga City, Zamboanga Sibugay</h4>
          </div>
        </main>
        """
        record = parse_makita_philippines_location(
            html,
            "https://clkmakita.ph/mapster-wp-location/pacific-hardware-enterprises/",
        )
        self.assertIsNotNone(record)
        self.assertEqual(record["business_type"], "site_listed_dealer")
        self.assertEqual(record["address"], "Gov. Lim Avenue, Zamboanga City, Zamboanga Sibugay")
        self.assertIsNone(record["phone_number"])
        self.assertIsNone(record["email_address"])
        self.assertEqual(record["source_record_id"], "pacific-hardware-enterprises")

    def test_bosch_nigeria_locator_record_preserves_public_fields(self) -> None:
        record = parse_bosch_nigeria_result(
            {
                "distance": 845,
                "properties": {"regular-dealer": True},
                "dealer": {
                    "id": "C185617",
                    "name": "TOTAL AFRICAN DISTRIBUTION (GIBADI)",
                    "retailerTypes": ["regular_dealer"],
                    "address": {
                        "street": "DAILY TIMES COMPLEX, ALONG LATEEF JAKANDE ROAD, AGIDINGBI IKEJA",
                        "zip": "100001",
                        "city": "LAGOS",
                        "country": "NG",
                        "latitude": 6.620173,
                        "longitude": 3.351171,
                        "email": "ola@gibadi.com",
                    },
                },
            }
        )
        self.assertIsNotNone(record)
        self.assertEqual(record["source_record_id"], "C185617")
        self.assertEqual(record["business_type"], "site_listed_dealer")
        self.assertEqual(
            record["address"],
            "DAILY TIMES COMPLEX, ALONG LATEEF JAKANDE ROAD, AGIDINGBI IKEJA, LAGOS 100001",
        )
        self.assertEqual(record["country_raw"], "NG")
        self.assertEqual(record["email_address"], "ola@gibadi.com")
        self.assertEqual(record["latitude"], 6.620173)
        self.assertEqual(record["longitude"], 3.351171)
        self.assertIsNone(record["phone_number"])

    def test_bosch_nigeria_rejects_non_dealer_results(self) -> None:
        self.assertIsNone(
            parse_bosch_nigeria_result(
                {
                    "properties": {"service-center": True},
                    "dealer": {
                        "id": "S1",
                        "name": "Service location",
                        "retailerTypes": ["service_center"],
                        "address": {"country": "NG"},
                    },
                }
            )
        )

    def test_source_iso_country_code_is_normalized_for_validation(self) -> None:
        self.assertEqual(normalize_source_country("NG"), "Nigeria")
        self.assertEqual(normalize_source_country("ng"), "Nigeria")
        self.assertEqual(normalize_source_country("Nigeria"), "Nigeria")

    def test_hilti_nigeria_distributor_is_distinguished_from_dealer_outlet(self) -> None:
        profile = parse_hilti_nigeria_distributor(
            """
            <h1>ANKER SUPPORT SERVICES</h1>
            <p>Anker Support Services Ltd. have been an authorized importer and
            distributor of Hilti products since 2016.</p>
            <p>Since 2017, they have got a large showroom in Adeola Odeku Street,
            Victoria Island, Lagos (next to GT bank); a large stock of standard
            items.</p>
            """
        )
        self.assertIsNotNone(profile)
        self.assertEqual(profile["dealer_name"], "Anker Support Services Ltd.")
        self.assertEqual(profile["business_type"], "distributor")
        self.assertEqual(
            profile["address"],
            "Adeola Odeku Street, Victoria Island, Lagos (next to GT bank)",
        )

    def test_macau_rows_are_recognized_from_original_language_text(self) -> None:
        self.assertTrue(is_macau_listing("Dealer (Macau)", "澳門"))
        self.assertFalse(is_macau_listing("Hong Kong dealer", "香港"))

    def test_record_id_is_stable_and_country_sensitive(self) -> None:
        record = {
            "company_source": "Makita",
            "country": "Singapore",
            "business_type": "site_listed_dealer",
            "dealer_name": "Example Dealer",
            "address": "1 Example Road",
            "phone_number": "1234",
        }
        self.assertEqual(stable_record_id(record), stable_record_id(dict(record)))
        self.assertNotEqual(
            stable_record_id(record),
            stable_record_id({**record, "country": "Malaysia"}),
        )

    def test_matrix_has_exact_canonical_scope(self) -> None:
        rows = Extraction.read_matrix()
        self.assertEqual(len(rows), 80)
        self.assertEqual(len({row["Company"] for row in rows}), 4)
        self.assertEqual(len({row["Country"] for row in rows}), 20)

    def test_company_distributor_is_not_counted_as_a_dealer(self) -> None:
        rows = breakdown(
            [
                {
                    "company_source": "Makita",
                    "business_type": "company_owned_distributor",
                }
            ],
            "company_source",
            ["Makita", "Hilti"],
        )
        by_company = {row["company_source"]: row for row in rows}
        self.assertEqual(by_company["Makita"]["dealer_partner_count"], 0)
        self.assertEqual(by_company["Makita"]["company_location_count"], 1)
        self.assertEqual(by_company["Hilti"]["record_count"], 0)


if __name__ == "__main__":
    unittest.main()
