import csv
import hashlib
import io
import sqlite3
import unittest
from pathlib import Path

import httpx
from openpyxl import load_workbook

from backend.main import DATABASE, app, spreadsheet_safe


class DealerApiTests(unittest.IsolatedAsyncioTestCase):
    async def asyncSetUp(self) -> None:
        self.client = httpx.AsyncClient(
            transport=httpx.ASGITransport(app=app),
            base_url="http://testserver",
        )
        self.database = Path(DATABASE)

    async def asyncTearDown(self) -> None:
        await self.client.aclose()

    async def test_overview_uses_real_run_totals_and_separates_locations(self) -> None:
        response = await self.client.get("/api/overview?run_id=1")
        self.assertEqual(response.status_code, 200)
        data = response.json()
        self.assertEqual(data["record_count"], 586)
        self.assertEqual(data["dealer_record_count"], 580)
        self.assertEqual(data["company_location_count"], 6)
        self.assertEqual(data["coverage_pair_count"], 80)
        self.assertNotIn("Hilti", data["dealer_records_by_company"])

    async def test_latest_run_exposes_verified_nigeria_channel_records(self) -> None:
        overview = await self.client.get("/api/overview")
        self.assertEqual(overview.status_code, 200)
        self.assertEqual(overview.json()["record_count"], 1137)
        self.assertEqual(overview.json()["dealer_record_count"], 989)
        self.assertEqual(overview.json()["coverage_pair_count"], 80)

        bosch = await self.client.get(
            "/api/records",
            params={
                "company": "Bosch Professional",
                "country": "Nigeria",
                "business_type": "site_listed_dealer",
            },
        )
        self.assertEqual(bosch.status_code, 200)
        self.assertEqual(bosch.json()["total"], 189)

        hilti = await self.client.get(
            "/api/records",
            params={
                "company": "Hilti",
                "country": "Nigeria",
                "business_type": "distributor",
            },
        )
        self.assertEqual(hilti.status_code, 200)
        self.assertEqual(hilti.json()["total"], 1)

    async def test_filters_and_search_are_parameterized_and_paginated(self) -> None:
        response = await self.client.get(
            "/api/records",
            params={
                "run_id": 1,
                "company": "Makita",
                "country": "Singapore",
                "business_type": "site_listed_dealer",
                "page_size": 10,
            },
        )
        self.assertEqual(response.status_code, 200)
        data = response.json()
        self.assertEqual(data["total"], 45)
        self.assertEqual(len(data["records"]), 10)
        self.assertTrue(all(row["country"] == "Singapore" for row in data["records"]))
        injection = await self.client.get(
            "/api/records",
            params={"run_id": 1, "company": "' OR 1=1 --"},
        )
        self.assertEqual(injection.status_code, 200)
        self.assertEqual(injection.json()["total"], 0)

    async def test_coverage_keeps_missing_dealer_evidence_unknown(self) -> None:
        response = await self.client.get("/api/coverage?run_id=1")
        self.assertEqual(response.status_code, 200)
        pairs = response.json()["pairs"]
        self.assertEqual(len(pairs), 80)
        hilti = next(
            row for row in pairs
            if row["company_source"] == "Hilti" and row["country"] == "Singapore"
        )
        self.assertEqual(hilti["extraction_status"], "not_extracted")
        self.assertEqual(hilti["dealer_count"], 0)
        self.assertIn("No extraction request", hilti["limitation"])
        japan = next(
            row for row in pairs
            if row["company_source"] == "Makita" and row["country"] == "Japan"
        )
        self.assertEqual(japan["extraction_status"], "company_locations_only")
        self.assertEqual(japan["dealer_count"], 0)
        self.assertEqual(japan["company_location_count"], 5)

    async def test_map_endpoint_returns_only_valid_source_coordinates(self) -> None:
        response = await self.client.get("/api/locations?run_id=1")
        self.assertEqual(response.status_code, 200)
        locations = response.json()["locations"]
        self.assertEqual(len(locations), 173)
        self.assertTrue(
            all(
                -90 <= point["latitude"] <= 90
                and -180 <= point["longitude"] <= 180
                for point in locations
            )
        )

    async def test_filtered_downloads_and_database_download(self) -> None:
        params = {
            "run_id": 1,
            "company": "Makita",
            "country": "South Korea",
        }
        csv_response = await self.client.get("/api/download/csv", params=params)
        self.assertEqual(csv_response.status_code, 200)
        self.assertRegex(
            csv_response.headers["content-disposition"],
            r'attachment; filename="dealer_intelligence_filtered_\d{4}-\d{2}-\d{2}\.csv"',
        )
        parsed = list(csv.DictReader(io.StringIO(csv_response.text)))
        self.assertEqual(len(parsed), 320)
        self.assertTrue(all(row["country"] == "South Korea" for row in parsed))
        complete_csv = await self.client.get("/api/download/csv", params={"run_id": 1})
        self.assertRegex(
            complete_csv.headers["content-disposition"],
            r'attachment; filename="dealer_intelligence_export_\d{4}-\d{2}-\d{2}\.csv"',
        )
        self.assertEqual(len(list(csv.DictReader(io.StringIO(complete_csv.text)))), 586)

        xlsx_response = await self.client.get("/api/download/xlsx", params=params)
        self.assertEqual(xlsx_response.status_code, 200)
        self.assertRegex(
            xlsx_response.headers["content-disposition"],
            r'attachment; filename="dealer_intelligence_filtered_\d{4}-\d{2}-\d{2}\.xlsx"',
        )
        workbook = load_workbook(io.BytesIO(xlsx_response.content), read_only=True)
        self.assertEqual(workbook.sheetnames, ["Records", "Data dictionary"])
        self.assertEqual(workbook["Records"].max_row, 321)

        complete_xlsx = await self.client.get("/api/download/xlsx")
        self.assertEqual(complete_xlsx.status_code, 200)
        self.assertRegex(
            complete_xlsx.headers["content-disposition"],
            r'attachment; filename="dealer_intelligence_export_\d{4}-\d{2}-\d{2}\.xlsx"',
        )
        complete_wb = load_workbook(io.BytesIO(complete_xlsx.content), read_only=True)
        self.assertEqual(complete_wb["Records"].max_row, 1138)

        search_csv = await self.client.get(
            "/api/download/csv",
            params={"country": "Nigeria", "search": "Anker"},
        )
        self.assertEqual(search_csv.status_code, 200)
        search_rows = list(csv.DictReader(io.StringIO(search_csv.text)))
        self.assertEqual(len(search_rows), 1)
        self.assertEqual(search_rows[0]["company_source"], "Hilti")
        self.assertEqual(search_rows[0]["email_address"], "")
        self.assertEqual(search_rows[0]["latitude"], "")
        self.assertIn("record_id", search_rows[0])
        self.assertIn("extraction_date", search_rows[0])
        self.assertIn("source_url", search_rows[0])

        database_response = await self.client.get("/api/download/sqlite")
        self.assertEqual(database_response.status_code, 200)
        snapshot = sqlite3.connect(":memory:")
        snapshot.deserialize(database_response.content)
        self.assertEqual(
            snapshot.execute("SELECT COUNT(*) FROM clean_records WHERE run_id=1").fetchone()[0],
            586,
        )
        snapshot.close()

    async def test_dealer_csv_download_honours_selected_businesses_and_excludes_other_locations(self) -> None:
        response = await self.client.get(
            "/api/download/dealer-csv",
            params=[
                ("run_id", "3"),
                ("country", "Nigeria"),
                ("companies", "Bosch Professional"),
                ("companies", "Hilti"),
            ],
        )
        self.assertEqual(response.status_code, 200)
        self.assertIn("text/csv", response.headers["content-type"])
        records = list(csv.DictReader(io.StringIO(response.text)))
        self.assertEqual(len(records), 190)
        self.assertEqual({row["company_source"] for row in records}, {"Bosch Professional", "Hilti"})
        self.assertTrue(all(row["country"] == "Nigeria" for row in records))
        self.assertTrue(
            all(
                row["business_type"]
                in {
                    "site_listed_dealer",
                    "independent_dealer",
                    "distributor",
                    "authorized_sales_partner",
                }
                for row in records
            )
        )

    async def test_production_frontend_routes_are_served(self) -> None:
        homepage = await self.client.get("/")
        self.assertEqual(homepage.status_code, 200)
        self.assertIn("Dealer Intelligence", homepage.text)
        story_route = await self.client.get("/stories")
        self.assertEqual(story_route.status_code, 200)
        self.assertIn("Dealer Intelligence", story_route.text)

    async def test_api_is_read_only_and_quality_reports_missing_values(self) -> None:
        before = hashlib.sha256(self.database.read_bytes()).digest()
        response = await self.client.get("/api/quality?run_id=1")
        self.assertEqual(response.status_code, 200)
        data = response.json()
        self.assertEqual(data["record_count"], 586)
        self.assertEqual(data["missing_phone_count"], 16)
        self.assertEqual(data["missing_email_count"], 581)
        self.assertEqual(data["missing_coordinate_count"], 413)
        self.assertEqual(data["duplicate_record_ids"], 0)
        after = hashlib.sha256(self.database.read_bytes()).digest()
        self.assertEqual(before, after)

    async def test_unknown_run_returns_not_found(self) -> None:
        response = await self.client.get("/api/overview?run_id=999")
        self.assertEqual(response.status_code, 404)

    def test_spreadsheet_exports_treat_formula_like_source_text_as_text(self) -> None:
        self.assertEqual(spreadsheet_safe("=1+1"), "'=1+1")
        self.assertEqual(spreadsheet_safe(" ordinary name "), " ordinary name ")


if __name__ == "__main__":
    unittest.main()
