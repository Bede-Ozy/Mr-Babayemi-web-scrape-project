import unittest

from scripts.extract_dealers import (
    Extraction,
    breakdown,
    coordinates_from_map_url,
    is_macau_listing,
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
