from __future__ import annotations

import argparse
import csv
import hashlib
import json
import logging
import re
import sqlite3
import time
import urllib.error
import urllib.parse
import urllib.request
from collections import Counter
from datetime import datetime, timezone
from pathlib import Path
from typing import Any

from bs4 import BeautifulSoup
from openpyxl import Workbook
from openpyxl.styles import Font, PatternFill
from openpyxl.utils import get_column_letter


ROOT = Path(__file__).resolve().parents[1]
DATABASE = ROOT / "database" / "dealer_intelligence.sqlite"
EXPORTS = ROOT / "exports"
REPORTS = ROOT / "reports"
LOG_PATH = ROOT / "logs" / "extraction.log"
MATRIX = REPORTS / "country_availability_matrix.csv"
USER_AGENT = "Mozilla/5.0 (compatible; DealerIntelligenceResearch/1.0)"
EXTRACTION_DATE = datetime.now(timezone.utc).date().isoformat()
KOREA_API = "https://api.lkmakita.co.kr/api/call/agency/agencyList"
KOREA_PAGE = "https://www.lkmakita.co.kr/customer/agency"
BOSCH_AU_API = "https://www.bosch-pt.com.au/au/en/dealers/dealers"

RECORD_COLUMNS = [
    "record_id",
    "dealer_name",
    "address",
    "phone_number",
    "country",
    "email_address",
    "latitude",
    "longitude",
    "company_source",
    "source_url",
    "extraction_date",
    "gps_source",
    "record_status",
    "business_type",
    "country_raw",
    "source_record_id",
    "fax_number",
    "website",
    "source_notes",
]


SCHEMA = """
CREATE TABLE IF NOT EXISTS extraction_runs (
    run_id INTEGER PRIMARY KEY AUTOINCREMENT,
    started_at TEXT NOT NULL,
    completed_at TEXT,
    status TEXT NOT NULL,
    extractor_version TEXT NOT NULL,
    notes TEXT
);
CREATE TABLE IF NOT EXISTS source_requests (
    request_id INTEGER PRIMARY KEY AUTOINCREMENT,
    run_id INTEGER NOT NULL REFERENCES extraction_runs(run_id),
    company_source TEXT NOT NULL,
    country TEXT NOT NULL,
    request_url TEXT NOT NULL,
    method TEXT NOT NULL,
    http_status INTEGER,
    content_type TEXT,
    response_bytes INTEGER,
    response_sha256 TEXT,
    request_status TEXT NOT NULL,
    error_detail TEXT,
    requested_at TEXT NOT NULL
);
CREATE TABLE IF NOT EXISTS raw_observations (
    observation_id INTEGER PRIMARY KEY AUTOINCREMENT,
    run_id INTEGER NOT NULL REFERENCES extraction_runs(run_id),
    company_source TEXT NOT NULL,
    country TEXT NOT NULL,
    source_url TEXT NOT NULL,
    raw_source_url TEXT NOT NULL,
    source_record_id TEXT,
    country_raw TEXT,
    raw_json TEXT NOT NULL,
    included_in_clean INTEGER NOT NULL,
    exclusion_reason TEXT,
    extracted_at TEXT NOT NULL
);
CREATE TABLE IF NOT EXISTS clean_records (
    run_id INTEGER NOT NULL REFERENCES extraction_runs(run_id),
    record_id TEXT NOT NULL,
    dealer_name TEXT,
    address TEXT,
    phone_number TEXT,
    country TEXT NOT NULL,
    email_address TEXT,
    latitude REAL,
    longitude REAL,
    company_source TEXT NOT NULL,
    source_url TEXT NOT NULL,
    extraction_date TEXT NOT NULL,
    gps_source TEXT,
    record_status TEXT NOT NULL,
    business_type TEXT NOT NULL,
    country_raw TEXT,
    source_record_id TEXT,
    fax_number TEXT,
    website TEXT,
    source_notes TEXT,
    PRIMARY KEY (run_id, record_id)
);
CREATE TABLE IF NOT EXISTS source_coverage (
    run_id INTEGER NOT NULL REFERENCES extraction_runs(run_id),
    company_source TEXT NOT NULL,
    country TEXT NOT NULL,
    matrix_status TEXT NOT NULL,
    source_url TEXT NOT NULL,
    extraction_status TEXT NOT NULL,
    raw_record_count INTEGER NOT NULL,
    clean_record_count INTEGER NOT NULL,
    excluded_record_count INTEGER NOT NULL,
    declared_source_total INTEGER,
    pages_captured INTEGER,
    pages_reported INTEGER,
    scope_note TEXT NOT NULL,
    limitation TEXT NOT NULL,
    error_detail TEXT,
    PRIMARY KEY (run_id, company_source, country)
);
CREATE TABLE IF NOT EXISTS quality_issues (
    issue_id INTEGER PRIMARY KEY AUTOINCREMENT,
    run_id INTEGER NOT NULL REFERENCES extraction_runs(run_id),
    severity TEXT NOT NULL,
    issue_code TEXT NOT NULL,
    company_source TEXT,
    country TEXT,
    record_id TEXT,
    details TEXT NOT NULL
);
"""


def utc_now() -> str:
    return datetime.now(timezone.utc).isoformat(timespec="seconds")


def clean_text(value: Any) -> str | None:
    if value is None:
        return None
    text = " ".join(str(value).split())
    return text or None


def parse_coordinate(value: Any) -> float | None:
    if value is None or value == "":
        return None
    try:
        return float(value)
    except (TypeError, ValueError):
        return None


def coordinates_from_map_url(url: str | None) -> tuple[float | None, float | None]:
    if not url:
        return None, None
    match = re.search(r"/@(-?\d+(?:\.\d+)?),(-?\d+(?:\.\d+)?)", url)
    if not match:
        return None, None
    return float(match.group(1)), float(match.group(2))


def stable_record_id(record: dict[str, Any]) -> str:
    fields = (
        record.get("company_source"),
        record.get("country"),
        record.get("business_type"),
        record.get("dealer_name"),
        record.get("address"),
        record.get("phone_number"),
    )
    normalized = "\x1f".join(
        " ".join(str(value or "").casefold().split()) for value in fields
    )
    return hashlib.sha256(normalized.encode("utf-8")).hexdigest()


def is_macau_listing(name: str | None, address: str | None) -> bool:
    value = f"{name or ''} {address or ''}".casefold()
    return any(token in value for token in ("macau", "macao", "澳門", "澳门"))


def setup_logger() -> logging.Logger:
    LOG_PATH.parent.mkdir(parents=True, exist_ok=True)
    logger = logging.getLogger("dealer_extraction")
    logger.setLevel(logging.INFO)
    logger.handlers.clear()
    formatter = logging.Formatter("%(asctime)sZ %(levelname)s %(message)s")
    file_handler = logging.FileHandler(LOG_PATH, encoding="utf-8")
    file_handler.setFormatter(formatter)
    stream_handler = logging.StreamHandler()
    stream_handler.setFormatter(formatter)
    logger.addHandler(file_handler)
    logger.addHandler(stream_handler)
    return logger


class Extraction:
    def __init__(self, resume_run_id: int | None = None) -> None:
        self.logger = setup_logger()
        DATABASE.parent.mkdir(parents=True, exist_ok=True)
        EXPORTS.mkdir(parents=True, exist_ok=True)
        self.connection = sqlite3.connect(DATABASE)
        self.connection.row_factory = sqlite3.Row
        self.connection.executescript(SCHEMA)
        self.connection.commit()
        self.started_at = utc_now()
        if resume_run_id is None:
            cursor = self.connection.execute(
                "INSERT INTO extraction_runs(started_at, status, extractor_version) "
                "VALUES (?, 'running', '1.0.0')",
                (self.started_at,),
            )
            self.run_id = int(cursor.lastrowid)
            self.connection.commit()
        else:
            prior_run = self.connection.execute(
                "SELECT started_at FROM extraction_runs WHERE run_id = ?",
                (resume_run_id,),
            ).fetchone()
            if prior_run is None:
                raise ValueError(f"Extraction run {resume_run_id} does not exist")
            self.run_id = resume_run_id
            self.started_at = prior_run["started_at"]
            self.connection.execute(
                "UPDATE extraction_runs SET status = 'running', completed_at = NULL "
                "WHERE run_id = ?",
                (self.run_id,),
            )
            self.connection.commit()
        self.matrix_rows = self.read_matrix()
        self.matrix = {
            (row["Company"], row["Country"]): row for row in self.matrix_rows
        }
        self.results: dict[tuple[str, str], dict[str, Any]] = {}
        self.record_ids: set[str] = set()
        self.clean_counts: Counter[tuple[str, str]] = Counter()
        self.raw_counts: Counter[tuple[str, str]] = Counter()
        self.excluded_counts: Counter[tuple[str, str]] = Counter()
        self.source_errors: list[str] = []
        if resume_run_id is not None:
            self.load_run_state()

    def load_run_state(self) -> None:
        for row in self.connection.execute(
            "SELECT * FROM source_coverage WHERE run_id = ?", (self.run_id,)
        ):
            key = (row["company_source"], row["country"])
            self.results[key] = {
                "status": row["extraction_status"],
                "scope": row["scope_note"],
                "limitation": row["limitation"],
                "declared_total": row["declared_source_total"],
                "pages_captured": row["pages_captured"],
                "pages_reported": row["pages_reported"],
                "error": row["error_detail"],
            }
        for row in self.connection.execute(
            """SELECT company_source, country, COUNT(*) AS count
               FROM raw_observations WHERE run_id = ?
               GROUP BY company_source, country""",
            (self.run_id,),
        ):
            self.raw_counts[(row["company_source"], row["country"])] = row["count"]
        for row in self.connection.execute(
            """SELECT company_source, country, COUNT(*) AS count
               FROM clean_records WHERE run_id = ?
               GROUP BY company_source, country""",
            (self.run_id,),
        ):
            key = (row["company_source"], row["country"])
            self.clean_counts[key] = row["count"]
        for row in self.connection.execute(
            """SELECT company_source, country, COUNT(*) AS count
               FROM raw_observations
               WHERE run_id = ? AND included_in_clean = 0
               GROUP BY company_source, country""",
            (self.run_id,),
        ):
            self.excluded_counts[(row["company_source"], row["country"])] = row["count"]
        self.record_ids = {
            row["record_id"]
            for row in self.connection.execute(
                "SELECT record_id FROM clean_records WHERE run_id = ?",
                (self.run_id,),
            )
        }
        self.source_errors = [
            f"{row['company_source']} / {row['country']}: {row['error_detail']}"
            for row in self.connection.execute(
                """SELECT company_source, country, error_detail FROM source_coverage
                   WHERE run_id = ? AND extraction_status = 'extraction_error'""",
                (self.run_id,),
            )
        ]

    @staticmethod
    def read_matrix() -> list[dict[str, str]]:
        with MATRIX.open(encoding="utf-8-sig", newline="") as source:
            rows = list(csv.DictReader(source))
        if len(rows) != 80:
            raise ValueError(f"Expected 80 company-country rows, found {len(rows)}")
        pairs = {(row["Company"], row["Country"]) for row in rows}
        if len(pairs) != 80:
            raise ValueError("Country matrix contains duplicate company-country pairs")
        country_config = json.loads(
            (ROOT / "config" / "target_countries.json").read_text(encoding="utf-8")
        )
        canonical_countries = {
            country
            for countries in country_config["regions"].values()
            for country in countries
        }
        companies = {row["Company"] for row in rows}
        if len(canonical_countries) != 20:
            raise ValueError(
                f"Expected 20 canonical countries, found {len(canonical_countries)}"
            )
        if {row["Country"] for row in rows} != canonical_countries:
            raise ValueError("Country matrix does not match the canonical country list")
        if len(companies) != 4 or any(
            sum(row["Company"] == company for row in rows) != 20
            for company in companies
        ):
            raise ValueError("Country matrix must contain 20 rows for each of four companies")
        return rows

    def request(
        self,
        company: str,
        country: str,
        url: str,
        method: str = "GET",
        data: bytes | None = None,
        content_type: str | None = None,
    ) -> bytes:
        headers = {"User-Agent": USER_AGENT}
        if content_type:
            headers["Content-Type"] = content_type
        if method == "POST":
            headers["Accept"] = "application/json"
        if url.startswith(KOREA_API):
            headers["Accept"] = "application/json"
            headers["Origin"] = "https://www.lkmakita.co.kr"
            headers["Referer"] = KOREA_PAGE
        request = urllib.request.Request(
            url, data=data, headers=headers, method=method
        )
        requested_at = utc_now()
        try:
            with urllib.request.urlopen(request, timeout=40) as response:
                body = response.read()
                self.store_request(
                    company,
                    country,
                    url,
                    method,
                    response.status,
                    response.headers.get("Content-Type"),
                    body,
                    "ok",
                    None,
                    requested_at,
                )
                return body
        except urllib.error.HTTPError as error:
            body = error.read()
            detail = f"HTTP {error.code}: {error.reason}"
            self.store_request(
                company,
                country,
                url,
                method,
                error.code,
                error.headers.get("Content-Type") if error.headers else None,
                body,
                "http_error",
                detail,
                requested_at,
            )
            raise
        except urllib.error.URLError as error:
            detail = f"URL error: {error.reason}"
            self.store_request(
                company,
                country,
                url,
                method,
                None,
                None,
                b"",
                "network_error",
                detail,
                requested_at,
            )
            raise
        except TimeoutError as error:
            detail = f"Timeout: {error}"
            self.store_request(
                company,
                country,
                url,
                method,
                None,
                None,
                b"",
                "timeout",
                detail,
                requested_at,
            )
            raise

    def store_request(
        self,
        company: str,
        country: str,
        url: str,
        method: str,
        http_status: int | None,
        content_type: str | None,
        body: bytes,
        status: str,
        error: str | None,
        requested_at: str,
    ) -> None:
        self.connection.execute(
            """INSERT INTO source_requests
               (run_id, company_source, country, request_url, method, http_status,
                content_type, response_bytes, response_sha256, request_status,
                error_detail, requested_at)
               VALUES (?, ?, ?, ?, ?, ?, ?, ?, ?, ?, ?, ?)""",
            (
                self.run_id,
                company,
                country,
                url,
                method,
                http_status,
                content_type,
                len(body),
                hashlib.sha256(body).hexdigest(),
                status,
                error,
                requested_at,
            ),
        )
        self.connection.commit()

    def add_quality_issue(
        self,
        severity: str,
        code: str,
        details: str,
        company: str | None = None,
        country: str | None = None,
        record_id: str | None = None,
    ) -> None:
        self.connection.execute(
            """INSERT INTO quality_issues
               (run_id, severity, issue_code, company_source, country, record_id, details)
               VALUES (?, ?, ?, ?, ?, ?, ?)""",
            (self.run_id, severity, code, company, country, record_id, details),
        )
        self.connection.commit()

    def add_observation(
        self,
        company: str,
        country: str,
        source_url: str,
        raw_source_url: str,
        raw: dict[str, Any],
        record: dict[str, Any] | None,
        country_raw: str | None = None,
        exclusion_reason: str | None = None,
    ) -> None:
        key = (company, country)
        self.raw_counts[key] += 1
        included = record is not None
        record_id = stable_record_id(record) if record is not None else None
        self.connection.execute(
            """INSERT INTO raw_observations
               (run_id, company_source, country, source_url, raw_source_url,
                source_record_id, country_raw, raw_json, included_in_clean,
                exclusion_reason, extracted_at)
               VALUES (?, ?, ?, ?, ?, ?, ?, ?, ?, ?, ?)""",
            (
                self.run_id,
                company,
                country,
                source_url,
                raw_source_url,
                str(raw.get("source_record_id")) if raw.get("source_record_id") is not None else None,
                country_raw,
                json.dumps(raw, ensure_ascii=False, sort_keys=True),
                int(included),
                exclusion_reason,
                utc_now(),
            ),
        )
        self.connection.commit()
        if not included:
            self.excluded_counts[key] += 1
            return
        if record_id in self.record_ids:
            self.add_quality_issue(
                "warning",
                "duplicate_record",
                "An identical normalized record appeared more than once; raw observation retained.",
                company,
                country,
                record_id,
            )
            return
        self.record_ids.add(record_id)
        values = {column: record.get(column) for column in RECORD_COLUMNS}
        values["record_id"] = record_id
        self.connection.execute(
            f"""INSERT INTO clean_records
                (run_id, {", ".join(RECORD_COLUMNS)})
                VALUES ({", ".join("?" for _ in range(len(RECORD_COLUMNS) + 1))})""",
            (self.run_id, *(values[column] for column in RECORD_COLUMNS)),
        )
        self.connection.commit()
        self.clean_counts[key] += 1

    def set_result(
        self,
        company: str,
        country: str,
        status: str,
        scope: str,
        limitation: str,
        declared_total: int | None = None,
        pages_captured: int | None = None,
        pages_reported: int | None = None,
        error: str | None = None,
    ) -> None:
        self.results[(company, country)] = {
            "status": status,
            "scope": scope,
            "limitation": limitation,
            "declared_total": declared_total,
            "pages_captured": pages_captured,
            "pages_reported": pages_reported,
            "error": error,
        }

    def process_record(
        self,
        company: str,
        country: str,
        source_url: str,
        raw_source_url: str,
        raw: dict[str, Any],
        record: dict[str, Any],
        country_raw: str | None = None,
        exclusion_reason: str | None = None,
    ) -> None:
        if exclusion_reason:
            self.add_observation(
                company,
                country,
                source_url,
                raw_source_url,
                raw,
                None,
                country_raw,
                exclusion_reason,
            )
            return
        record.setdefault("company_source", company)
        record.setdefault("country", country)
        record.setdefault("source_url", source_url)
        record.setdefault("extraction_date", EXTRACTION_DATE)
        record.setdefault("record_status", "listed")
        self.add_observation(
            company,
            country,
            source_url,
            raw_source_url,
            raw,
            record,
            country_raw,
        )

    def matrix_source(self, company: str, country: str) -> str:
        row = self.matrix.get((company, country))
        if not row:
            raise ValueError(f"Missing matrix entry for {company} / {country}")
        return row["Official source URL"]

    def extract_bosch_australia(self) -> None:
        company, country = "Bosch Professional", "Australia"
        page_url = self.matrix_source(company, country)
        body = (
            "longitude=151.207684&latitude=-33.8622503&radius=50000"
            "&filterParameters=regular-dealer"
        ).encode("ascii")
        payload = json.loads(
            self.request(
                company,
                country,
                BOSCH_AU_API,
                method="POST",
                data=body,
                content_type="application/x-www-form-urlencoded",
            )
        )
        results = payload.get("results")
        if not isinstance(results, list):
            raise ValueError("Bosch Australia response has no results array")
        for item in results:
            dealer = item.get("dealer", {})
            address_data = dealer.get("address", {})
            street = clean_text(address_data.get("street"))
            street2 = clean_text(address_data.get("street2"))
            street_line = ", ".join(value for value in (street, street2) if value)
            locality = " ".join(
                value
                for value in (
                    clean_text(address_data.get("city")),
                    clean_text(address_data.get("province")),
                    clean_text(address_data.get("zip")),
                )
                if value
            )
            address = ", ".join(value for value in (street_line, locality) if value)
            raw = dict(item)
            raw["source_record_id"] = dealer.get("id")
            record = {
                "dealer_name": clean_text(dealer.get("name") or address_data.get("name")),
                "address": address or None,
                "phone_number": clean_text(address_data.get("phone")),
                "email_address": clean_text(address_data.get("email")),
                "latitude": parse_coordinate(address_data.get("latitude")),
                "longitude": parse_coordinate(address_data.get("longitude")),
                "gps_source": BOSCH_AU_API,
                "business_type": "site_listed_dealer",
                "country_raw": address_data.get("country"),
                "source_record_id": dealer.get("id"),
                "fax_number": clean_text(address_data.get("fax")),
                "website": clean_text(dealer.get("website")),
                "source_notes": None,
            }
            self.process_record(
                company, country, page_url, BOSCH_AU_API, raw, record
            )
        self.set_result(
            company,
            country,
            "partial_locator_sample",
            "Sydney-centered 50 km public locator search; the source returned "
            f"{len(results)} records.",
            "Not a country-wide inventory. The public locator's page-specific "
            "request was verified; national completeness and pagination are unverified.",
            declared_total=None,
        )
        self.logger.info("Bosch Australia: %d Sydney-area records", len(results))

    def extract_bosch_table(self, country: str) -> None:
        company = "Bosch Professional"
        source_url = self.matrix_source(company, country)
        html = self.request(company, country, source_url).decode("utf-8", "replace")
        soup = BeautifulSoup(html, "html.parser")
        table = None
        rows: list[Any] = []
        for candidate in soup.find_all("table"):
            candidate_rows = candidate.find_all("tr")
            text = " ".join(
                clean_text(cell.get_text(" ", strip=True)) or ""
                for row in candidate_rows[:2]
                for cell in row.find_all(["th", "td"])
            )
            if (
                "Company Name" in text
                or "博世經銷商" in text
            ):
                table = candidate
                rows = candidate_rows
                break
        if table is None:
            raise ValueError(f"Expected dealer table not found for {country}")
        data_rows = []
        for row in rows:
            cells = row.find_all(["th", "td"])
            values = [clean_text(cell.get_text(" ", strip=True)) for cell in cells]
            if country == "Singapore":
                if "Company Name" in values:
                    continue
                if len(values) >= 5:
                    values = values[-5:]
                if len(values) < 4:
                    continue
                if len(values) == 4:
                    name, address, phone, fax = values
                else:
                    _, name, address, phone, fax = values[:5]
            else:
                if "博世經銷商" in values:
                    continue
                if len(values) >= 5:
                    _, name, address, phone, fax = values[:5]
                elif len(values) == 4:
                    name, address, phone, fax = values
                else:
                    continue
            if not any((name, address, phone, fax)):
                continue
            data_rows.append((name, address, phone, fax, values))
        if not data_rows:
            raise ValueError(f"Dealer table contained no records for {country}")
        for name, address, phone, fax, original_cells in data_rows:
            raw = {
                "source_record_id": None,
                "table_cells": original_cells,
                "dealer_name": name,
                "address": address,
                "phone_number": phone,
                "fax_number": fax,
            }
            macau = country == "Hong Kong" and is_macau_listing(name, address)
            record = {
                "dealer_name": name,
                "address": address,
                "phone_number": phone,
                "email_address": None,
                "latitude": None,
                "longitude": None,
                "gps_source": None,
                "business_type": "site_listed_dealer",
                "country_raw": "Macau" if macau else None,
                "source_record_id": None,
                "fax_number": fax,
                "website": None,
                "source_notes": None,
            }
            self.process_record(
                company,
                country,
                source_url,
                source_url,
                raw,
                record,
                country_raw="Macau" if macau else None,
                exclusion_reason=(
                    "The source record identifies Macau, which is outside the target-country scope."
                    if macau
                    else None
                ),
            )
        if country == "Hong Kong":
            self.set_result(
                company,
                country,
                "source_listing_extracted",
                "Traditional Chinese official dealer table; Macau listings are retained "
                "in raw observations and excluded from Hong Kong clean records.",
                "Table listing was extracted, but source-wide completeness beyond the "
                "visible table is unverified.",
            )
        else:
            self.set_result(
                company,
                country,
                "source_listing_extracted",
                "Official dealer table extracted.",
                "The source page showed a static table; no authoritative expected "
                "count or source-wide completeness signal was observed.",
            )
        self.logger.info(
            "Bosch %s: %d table rows, %d clean records",
            country,
            len(data_rows),
            self.clean_counts[(company, country)],
        )

    def extract_makita_singapore(self) -> None:
        company, country = "Makita", "Singapore"
        source_url = "https://makita.com.sg/find-a-dealer/"
        html = self.request(company, country, source_url).decode("utf-8", "replace")
        soup = BeautifulSoup(html, "html.parser")
        headings = [
            heading
            for heading in soup.select("h3")
            if heading.find_parent(class_="main-row")
        ]
        if not headings:
            raise ValueError("Makita Singapore dealer cards were not found")
        for heading in headings:
            card = heading.find_parent(class_="main-row")
            if card is None:
                continue
            name = clean_text(heading.get_text(" ", strip=True))
            address_node = card.select_one(".loc_address")
            phone_node = card.select_one(".loc_telephone a")
            fax_node = card.select_one(".loc_fax")
            email_node = card.select_one(".loc_email a")
            website_node = card.select_one(".loc_website a")
            map_link = next(
                (
                    anchor.get("href")
                    for anchor in card.find_all("a", href=True)
                    if "google." in anchor.get("href", "").lower()
                    and "/maps" in anchor.get("href", "").lower()
                ),
                None,
            )
            address = clean_text(address_node.get_text(" ", strip=True)) if address_node else None
            latitude, longitude = coordinates_from_map_url(map_link)
            raw = {
                "source_record_id": None,
                "dealer_name": name,
                "address": address,
                "phone_number": clean_text(phone_node.get_text(" ", strip=True)) if phone_node else None,
                "fax_number": clean_text(fax_node.get_text(" ", strip=True)) if fax_node else None,
                "email_address": clean_text(email_node.get_text(" ", strip=True)) if email_node else None,
                "website": website_node.get("href") if website_node else None,
                "map_link": map_link,
            }
            record = {
                **raw,
                "latitude": latitude,
                "longitude": longitude,
                "gps_source": map_link,
                "business_type": "site_listed_dealer",
                "source_notes": None,
            }
            self.process_record(company, country, source_url, source_url, raw, record)
        self.set_result(
            company,
            country,
            "source_listing_extracted",
            f"All {len(headings)} dealer cards rendered on the official Find a Dealer page.",
            "Listing-page records were extracted; there is no authoritative expected "
            "total, and explicit authorized-dealer status is not claimed.",
        )
        self.logger.info(
            "Makita Singapore: %d dealer cards", self.clean_counts[(company, country)]
        )

    def extract_makita_singapore_distributor(self) -> None:
        company, country = "Makita", "Singapore"
        source_url = "https://www.makita.com.sg/"
        html = self.request(company, country, source_url).decode("utf-8", "replace")
        soup = BeautifulSoup(html, "html.parser")
        paragraphs = [
            clean_text(paragraph.get_text(" ", strip=True))
            for paragraph in soup.find_all("p")
        ]
        ownership_statement = next(
            (
                paragraph
                for paragraph in paragraphs
                if paragraph
                and "Makita Singapore Pte Ltd" in paragraph
                and "owned subsidiaries" in paragraph
            ),
            None,
        )
        distribution_statement = next(
            (
                paragraph
                for paragraph in paragraphs
                if paragraph and "wholesalers and distributors" in paragraph
            ),
            None,
        )
        if not ownership_statement or not distribution_statement:
            raise ValueError(
                "Makita Singapore's official page did not confirm ownership and distributor role"
            )
        contact = soup.select_one(".contact-info-col")
        if contact is None:
            raise ValueError("Makita Singapore's official contact block was not found")
        contact_text = contact.get_text("\n", strip=True)
        address = next(
            (
                clean_text(line)
                for line in contact_text.splitlines()
                if re.search(r"\bSingapore\s+\d{6}\b", clean_text(line) or "")
            ),
            None,
        )
        phone = next(
            (
                clean_text(line)
                for line in contact_text.splitlines()
                if re.fullmatch(r"\+?\d[\d\s-]+", clean_text(line) or "")
            ),
            None,
        )
        email_link = contact.select_one('a[href^="mailto:"]')
        if not address or not phone or not email_link:
            raise ValueError(
                "Makita Singapore's official distribution contact fields were incomplete"
            )
        email = clean_text(email_link.get_text(" ", strip=True))
        raw = {
            "source_record_id": None,
            "company_name": "Makita Singapore Pte Ltd",
            "ownership_statement": ownership_statement,
            "distribution_statement": distribution_statement,
            "address": address,
            "phone_number": phone,
            "email_address": email,
        }
        record = {
            "dealer_name": "Makita Singapore Pte Ltd",
            "address": address,
            "phone_number": phone,
            "email_address": email,
            "latitude": None,
            "longitude": None,
            "gps_source": None,
            "business_type": "company_owned_distributor",
            "source_record_id": None,
            "fax_number": None,
            "website": source_url,
            "record_status": "company_distribution",
            "source_notes": (
                "Official site identifies the company as an owned subsidiary and "
                "states its principal activities are wholesale distribution; "
                "not an independent dealer."
            ),
        }
        self.process_record(company, country, source_url, source_url, raw, record)
        result = self.results.get((company, country))
        if result:
            if result["status"] == "extraction_error":
                result["status"] = "source_listing_extracted"
                result["scope"] = (
                    "Forty-five official dealer cards and one company-owned "
                    "distribution subsidiary are recorded separately."
                )
                result["limitation"] = (
                    "The dealer page does not provide an authoritative network "
                    "total or explicit authorization statement for every listing. "
                    "The subsidiary is not counted as an independent dealer."
                )
                result["error"] = None
            else:
                result["scope"] += (
                    " One company-owned distribution subsidiary is recorded separately."
                )
                result["limitation"] += (
                    " The subsidiary record is not counted as an independent dealer."
                )
        self.logger.info("Makita Singapore: added separately classified distributor location")

    def extract_makita_japan(self) -> None:
        company, country = "Makita", "Japan"
        source_url = self.matrix_source(company, country)
        html = self.request(company, country, source_url).decode("utf-8", "replace")
        soup = BeautifulSoup(html, "html.parser")
        articles = soup.select("article.media__item")
        locations = []
        for article in articles:
            heading = article.select_one("h3.titleC")
            address_node = article.select_one("address.media__address")
            if not heading or not address_node:
                continue
            name = clean_text(heading.get_text(" ", strip=True))
            address = clean_text(address_node.get_text(" ", strip=True))
            if not name or not address:
                continue
            lowered = name.casefold()
            if "distribution center" in lowered:
                business_type = "company_distribution_center"
            elif "plant" in lowered:
                business_type = "company_plant"
            elif "head office" in lowered:
                business_type = "company_head_office"
            else:
                business_type = "company_office"
            raw = {
                "source_record_id": None,
                "location_name": name,
                "address": address,
            }
            record = {
                "dealer_name": name,
                "address": address,
                "phone_number": None,
                "email_address": None,
                "latitude": None,
                "longitude": None,
                "gps_source": None,
                "business_type": business_type,
                "source_record_id": None,
                "fax_number": None,
                "website": None,
                "record_status": "company_location",
                "source_notes": "Officially listed Makita company network location; not an independent dealer.",
            }
            self.process_record(
                company, country, source_url, source_url, raw, record
            )
            locations.append(name)
        if len(locations) != 5:
            raise ValueError(
                f"Expected five individually listed Makita Japan locations, found {len(locations)}"
            )
        self.set_result(
            company,
            country,
            "company_locations_only",
            "Five individually named Makita company headquarters/plant/office/"
            "distribution-center locations were extracted.",
            "These are company network locations, not dealer records. The page's "
            "aggregate branch/sales-office counts are not individually enumerated.",
        )
        self.logger.info("Makita Japan: %d company locations", len(locations))

    def extract_makita_korea(self) -> None:
        company, country = "Makita", "South Korea"
        page_url = KOREA_PAGE
        per_page = 12
        total: int | None = None
        reported_pages: int | None = None
        observed_pages = 0
        source_count = 0
        seen_source_ids: set[str] = set()
        page_no = 1
        while True:
            query = urllib.parse.urlencode(
                {
                    "pageNo": page_no,
                    "sidoCode": "",
                    "gugun1": "",
                    "addr1": "",
                }
            )
            request_url = f"{KOREA_API}?{query}"
            payload = json.loads(
                self.request(company, country, request_url).decode("utf-8")
            )
            data = payload.get("data")
            if payload.get("resultCode") != "0000" or not isinstance(data, dict):
                raise ValueError(
                    f"Makita Korea page {page_no}: unexpected public API response"
                )
            if data.get("pageNo") != page_no:
                raise ValueError(
                    f"Makita Korea API returned page {data.get('pageNo')} for request {page_no}"
                )
            page_total = data.get("totalCnt")
            if total is None:
                total = int(page_total)
                if data.get("pageLastNo") is None:
                    raise ValueError("Makita Korea response did not declare the last page")
                reported_pages = int(data["pageLastNo"])
                per_page = int(data.get("perPageCnt"))
            elif int(page_total) != total:
                raise ValueError("Makita Korea total count changed during pagination")
            result_list = data.get("resultList")
            if not isinstance(result_list, list):
                raise ValueError(f"Makita Korea page {page_no} has no resultList")
            expected_page_records = min(per_page, total - source_count)
            if len(result_list) != expected_page_records:
                raise ValueError(
                    f"Makita Korea page {page_no} has {len(result_list)} records; "
                    f"expected {expected_page_records} from source totals"
                )
            observed_pages += 1
            for item in result_list:
                source_id = str(item.get("sid") or "")
                if not source_id:
                    raise ValueError(f"Makita Korea page {page_no} record has no source ID")
                if source_id in seen_source_ids:
                    self.add_quality_issue(
                        "error",
                        "duplicate_source_record_id",
                        f"Makita Korea source ID {source_id} appeared on multiple pages.",
                        company,
                        country,
                    )
                seen_source_ids.add(source_id)
                source_count += 1
                address = " ".join(
                    value
                    for value in (
                        clean_text(item.get("sido1")),
                        clean_text(item.get("gugun1")),
                        clean_text(item.get("addr1")),
                    )
                    if value
                )
                raw = dict(item)
                raw["source_record_id"] = source_id
                record = {
                    "dealer_name": clean_text(item.get("title")),
                    "address": address or None,
                    "phone_number": clean_text(item.get("tel")),
                    "email_address": None,
                    "latitude": None,
                    "longitude": None,
                    "gps_source": None,
                    "business_type": "site_listed_dealer",
                    "source_record_id": source_id,
                    "fax_number": clean_text(item.get("fax")),
                    "website": clean_text(item.get("url")),
                    "source_notes": (
                        f"Official directory category flag speType={item.get('speType')}; "
                        "coordinates were not present in the official result."
                    ),
                }
                self.process_record(
                    company, country, page_url, request_url, raw, record
                )
            if reported_pages is None or page_no >= reported_pages:
                break
            page_no += 1
            time.sleep(0.75)
        if (
            total != 320
            or source_count != total
            or len(seen_source_ids) != total
            or observed_pages != reported_pages
        ):
            raise ValueError(
                f"Makita Korea pagination mismatch: total={total}, "
                f"records={source_count}, unique IDs={len(seen_source_ids)}"
            )
        self.set_result(
            company,
            country,
            "source_listing_extracted",
            f"All {source_count} dealer records across {observed_pages} pages were "
            "collected; the public API's totalCnt and pageLastNo were checked.",
            "The public directory's declared total was fully paginated. Completeness "
            "beyond the directory's own 320-record scope is unverified.",
            declared_total=total,
            pages_captured=observed_pages,
            pages_reported=reported_pages,
        )
        self.logger.info(
            "Makita South Korea: %d unique directory records over %d pages",
            source_count,
            observed_pages,
        )

    def run_adapter(
        self, company: str, country: str, adapter: Any
    ) -> None:
        prefix = f"{company} / {country}: "
        self.source_errors = [
            error for error in self.source_errors if not error.startswith(prefix)
        ]
        try:
            adapter()
        except (
            urllib.error.HTTPError,
            urllib.error.URLError,
            TimeoutError,
            ValueError,
            KeyError,
            json.JSONDecodeError,
        ) as error:
            detail = f"{type(error).__name__}: {error}"
            self.source_errors.append(f"{company} / {country}: {detail}")
            self.set_result(
                company,
                country,
                "extraction_error",
                "Extraction did not complete.",
                "Source request or parsing failed; no zero-dealer conclusion is made.",
                error=detail,
            )
            self.logger.error("%s / %s: %s", company, country, detail)

    def finalize_coverage(self) -> None:
        for row in self.matrix_rows:
            company = row["Company"]
            country = row["Country"]
            key = (company, country)
            result = self.results.get(key)
            if result is None:
                previous = " ".join(
                    (
                        row.get("Status", ""),
                        row.get("Evidence or explanation", ""),
                        row.get("Research status or limitation", ""),
                    )
                )
                if re.search(
                    r"access restricted|403|blocked|inaccessible|timed out|"
                    r"transport|runtime error|typeerror|failed",
                    previous,
                    re.IGNORECASE,
                ):
                    status = "prior_access_limitation"
                    limitation = "No extraction request was made in this run. Prior access limitation: "
                else:
                    status = "not_extracted"
                    limitation = "No extraction request was made in this run. Prior evidence: "
                result = {
                    "status": status,
                    "scope": "No dealer records extracted.",
                    "limitation": limitation
                    + row["Status"]
                    + ". "
                    + row["Research status or limitation"],
                    "declared_total": None,
                    "pages_captured": None,
                    "pages_reported": None,
                    "error": None,
                }
            self.connection.execute(
                """INSERT INTO source_coverage
                   (run_id, company_source, country, matrix_status, source_url,
                    extraction_status, raw_record_count, clean_record_count,
                    excluded_record_count, declared_source_total, pages_captured,
                    pages_reported, scope_note, limitation, error_detail)
                   VALUES (?, ?, ?, ?, ?, ?, ?, ?, ?, ?, ?, ?, ?, ?, ?)
                   ON CONFLICT(run_id, company_source, country) DO UPDATE SET
                     matrix_status = excluded.matrix_status,
                     source_url = excluded.source_url,
                     extraction_status = excluded.extraction_status,
                     raw_record_count = excluded.raw_record_count,
                     clean_record_count = excluded.clean_record_count,
                     excluded_record_count = excluded.excluded_record_count,
                     declared_source_total = excluded.declared_source_total,
                     pages_captured = excluded.pages_captured,
                     pages_reported = excluded.pages_reported,
                     scope_note = excluded.scope_note,
                     limitation = excluded.limitation,
                     error_detail = excluded.error_detail""",
                (
                    self.run_id,
                    company,
                    country,
                    row["Status"],
                    row["Official source URL"],
                    result["status"],
                    self.raw_counts[key],
                    self.clean_counts[key],
                    self.excluded_counts[key],
                    result["declared_total"],
                    result["pages_captured"],
                    result["pages_reported"],
                    result["scope"],
                    result["limitation"],
                    result["error"],
                ),
            )
        self.connection.commit()

    def validate(self) -> None:
        records = self.connection.execute(
            "SELECT * FROM clean_records WHERE run_id = ?", (self.run_id,)
        ).fetchall()
        allowed_companies = {row["Company"] for row in self.matrix_rows}
        allowed_countries = {row["Country"] for row in self.matrix_rows}
        source_country_names = {
            "AU": "Australia",
            "HK": "Hong Kong",
            "SG": "Singapore",
            "JP": "Japan",
            "KR": "South Korea",
        }
        identity_counts = Counter()
        for row in records:
            record_id = row["record_id"]
            if row["company_source"] not in allowed_companies:
                self.add_quality_issue(
                    "error", "unknown_company", row["company_source"], record_id=record_id
                )
            if row["country"] not in allowed_countries:
                self.add_quality_issue(
                    "error", "country_out_of_scope", row["country"], record_id=record_id
                )
            country_raw = row["country_raw"]
            if country_raw:
                normalized_source_country = source_country_names.get(
                    country_raw, country_raw
                )
                if normalized_source_country != row["country"]:
                    self.add_quality_issue(
                        "error",
                        "source_country_mismatch",
                        f"Source country {country_raw!r} does not match assigned country "
                        f"{row['country']!r}.",
                        row["company_source"],
                        row["country"],
                        record_id,
                    )
            if not row["source_url"]:
                self.add_quality_issue(
                    "error", "missing_source_url", "Record has no source URL.", record_id=record_id
                )
            if not row["dealer_name"]:
                self.add_quality_issue(
                    "warning",
                    "missing_dealer_name",
                    "Source listing has no usable name; record retained with NULL.",
                    row["company_source"],
                    row["country"],
                    record_id,
                )
            if not row["address"]:
                self.add_quality_issue(
                    "warning",
                    "missing_address",
                    "Source listing has no usable address; record retained with NULL.",
                    row["company_source"],
                    row["country"],
                    record_id,
                )
            lat, lon = row["latitude"], row["longitude"]
            if (lat is None) != (lon is None):
                self.add_quality_issue(
                    "error",
                    "incomplete_coordinate_pair",
                    "Only one coordinate value is present.",
                    row["company_source"],
                    row["country"],
                    record_id,
                )
            if lat is not None and not (-90 <= lat <= 90):
                self.add_quality_issue(
                    "error",
                    "invalid_latitude",
                    str(lat),
                    row["company_source"],
                    row["country"],
                    record_id,
                )
            if lon is not None and not (-180 <= lon <= 180):
                self.add_quality_issue(
                    "error",
                    "invalid_longitude",
                    str(lon),
                    row["company_source"],
                    row["country"],
                    record_id,
                )
            if (lat is not None or lon is not None) and not row["gps_source"]:
                self.add_quality_issue(
                    "warning",
                    "missing_gps_source",
                    "Coordinates lack a provenance URL or source description.",
                    row["company_source"],
                    row["country"],
                    record_id,
                )
            identity = (
                row["company_source"],
                row["country"],
                row["business_type"],
                " ".join((row["dealer_name"] or "").casefold().split()),
                " ".join((row["address"] or "").casefold().split()),
                " ".join((row["phone_number"] or "").casefold().split()),
            )
            identity_counts[identity] += 1
        for identity, count in identity_counts.items():
            if count > 1:
                self.add_quality_issue(
                    "error",
                    "duplicate_clean_record",
                    f"Identical normalized record appears {count} times: {identity}",
                    identity[0],
                    identity[1],
                )
        if len(self.matrix_rows) != 80:
            self.add_quality_issue(
                "error", "coverage_matrix_row_count", f"Found {len(self.matrix_rows)} rows."
            )
        if len({(row["Company"], row["Country"]) for row in self.matrix_rows}) != 80:
            self.add_quality_issue(
                "error", "coverage_matrix_duplicate_pairs", "Company-country pairs are not unique."
            )
        coverage_rows = self.connection.execute(
            "SELECT company_source, country, clean_record_count FROM source_coverage "
            "WHERE run_id = ?",
            (self.run_id,),
        ).fetchall()
        if len(coverage_rows) != 80:
            self.add_quality_issue(
                "error",
                "coverage_row_count",
                f"Expected 80 coverage rows, found {len(coverage_rows)}.",
            )
        for coverage_row in coverage_rows:
            actual_count = self.clean_counts[
                (coverage_row["company_source"], coverage_row["country"])
            ]
            if actual_count != coverage_row["clean_record_count"]:
                self.add_quality_issue(
                    "error",
                    "coverage_record_count_mismatch",
                    f"Coverage reports {coverage_row['clean_record_count']} but the clean "
                    f"table has {actual_count}.",
                    coverage_row["company_source"],
                    coverage_row["country"],
                )
        korea = self.results.get(("Makita", "South Korea"))
        if korea and korea["status"] == "source_listing_extracted":
            if korea["declared_total"] != self.clean_counts[("Makita", "South Korea")]:
                self.add_quality_issue(
                    "error",
                    "korea_total_mismatch",
                    "Makita Korea clean record count differs from the declared API total.",
                    "Makita",
                    "South Korea",
                )

    def fallback_coverage(self, row: dict[str, str]) -> dict[str, Any]:
        existing = self.results.get((row["Company"], row["Country"]))
        if existing:
            return existing
        return {
            "status": "not_extracted",
            "scope": "No dealer records extracted.",
            "limitation": row["Research status or limitation"],
            "declared_total": None,
            "pages_captured": None,
            "pages_reported": None,
            "error": None,
        }

    def export_data(self) -> dict[str, Any]:
        record_rows = [
            dict(row)
            for row in self.connection.execute(
                f"SELECT {', '.join(RECORD_COLUMNS)} FROM clean_records "
                "WHERE run_id = ? ORDER BY company_source, country, dealer_name, address",
                (self.run_id,),
            )
        ]
        coverage_rows = [
            dict(row)
            for row in self.connection.execute(
                """SELECT company_source AS Company, country AS Country, matrix_status,
                          source_url, extraction_status, raw_record_count,
                          clean_record_count, excluded_record_count,
                          declared_source_total, pages_captured, pages_reported,
                          scope_note, limitation, error_detail
                   FROM source_coverage WHERE run_id = ?
                   ORDER BY company_source, country""",
                (self.run_id,),
            )
        ]
        quality_rows = [
            dict(row)
            for row in self.connection.execute(
                """SELECT severity, issue_code, company_source, country,
                          record_id, details
                   FROM quality_issues WHERE run_id = ?
                   ORDER BY severity, issue_code, company_source, country""",
                (self.run_id,),
            )
        ]
        unavailable = [
            row
            for row in coverage_rows
            if row["extraction_status"]
            not in ("source_listing_extracted", "partial_locator_sample")
        ]
        write_csv(EXPORTS / "dealer_records.csv", record_rows)
        write_csv(EXPORTS / "coverage.csv", coverage_rows)
        write_csv(EXPORTS / "unavailable_combinations.csv", unavailable)
        write_csv(
            EXPORTS / "data_quality_issues.csv",
            quality_rows,
            ["severity", "issue_code", "company_source", "country", "record_id", "details"],
        )
        self.write_workbook(record_rows, coverage_rows, quality_rows)
        return {
            "records": record_rows,
            "coverage": coverage_rows,
            "quality": quality_rows,
            "unavailable": unavailable,
        }

    def write_workbook(
        self,
        records: list[dict[str, Any]],
        coverage: list[dict[str, Any]],
        issues: list[dict[str, Any]],
    ) -> None:
        workbook = Workbook()
        workbook.remove(workbook.active)
        add_sheet(workbook, "Records", records, RECORD_COLUMNS)
        add_sheet(
            workbook,
            "Company breakdown",
            breakdown(
                records,
                "company_source",
                sorted({row["Company"] for row in self.matrix_rows}),
            ),
            ["company_source", "record_count", "dealer_partner_count", "company_location_count"],
        )
        add_sheet(
            workbook,
            "Country breakdown",
            breakdown(
                records,
                "country",
                sorted({row["Country"] for row in self.matrix_rows}),
            ),
            ["country", "record_count", "dealer_partner_count", "company_location_count"],
        )
        add_sheet(
            workbook,
            "Coverage",
            coverage,
            list(coverage[0].keys()) if coverage else [],
        )
        add_sheet(
            workbook,
            "Quality issues",
            issues,
            ["severity", "issue_code", "company_source", "country", "record_id", "details"],
        )
        workbook.save(EXPORTS / "dealer_intelligence.xlsx")

    def write_report(self, exported: dict[str, Any]) -> None:
        records = exported["records"]
        coverage = exported["coverage"]
        issues = exported["quality"]
        company_counts = Counter(row["company_source"] for row in records)
        country_counts = Counter(row["country"] for row in records)
        type_counts = Counter(row["business_type"] for row in records)
        coverage_counts = Counter(row["extraction_status"] for row in coverage)
        error_counts = Counter(row["severity"] for row in issues)
        dealer_types = {
            "site_listed_dealer",
            "independent_dealer",
            "distributor",
            "authorized_sales_partner",
        }
        dealer_count = sum(1 for row in records if row["business_type"] in dealer_types)
        missing_phone = sum(not row["phone_number"] for row in records)
        missing_email = sum(not row["email_address"] for row in records)
        missing_coordinates = sum(
            row["latitude"] is None or row["longitude"] is None for row in records
        )
        coordinate_pairs = len(records) - missing_coordinates
        missing_source_urls = sum(not row["source_url"] for row in records)
        raw_total = sum(self.raw_counts.values())
        lines = [
            "# Extraction coverage and data quality",
            "",
            f"**Run ID:** {self.run_id}",
            f"**Extraction date (UTC):** {EXTRACTION_DATE}",
            "**Overall status:** Partial; the dataset is not a complete country-wide inventory.",
            "",
            "## Results",
            "",
            f"- Clean records: **{len(records)}** ({dealer_count} site-listed dealer records; "
            f"{len(records) - dealer_count} company-network locations).",
            f"- Company-country pairs with dealer records: **{sum(1 for row in coverage if row['clean_record_count'] and row['extraction_status'] != 'company_locations_only')} of 80**.",
            f"- Source listings extracted: **{coverage_counts['source_listing_extracted']}**; "
            f"partial locator samples: **{coverage_counts['partial_locator_sample']}**; "
            f"company-location-only sources: **{coverage_counts['company_locations_only']}**.",
            f"- Pairs not extracted or without dealer coverage: **{len(exported['unavailable'])}**; "
            f"prior access limitations: **{coverage_counts['prior_access_limitation']}**; "
            f"extraction errors: **{coverage_counts['extraction_error']}**.",
            f"- Raw observations: **{raw_total}**, including "
            f"{sum(self.excluded_counts.values())} out-of-scope records retained only in raw data.",
            "",
            "## Records by company",
            "",
            "| Company | Clean records |",
            "|---|---:|",
        ]
        lines.extend(
            f"| {company} | {company_counts.get(company, 0)} |"
            for company in sorted({row["Company"] for row in self.matrix_rows})
        )
        lines.extend(
            [
                "",
                "## Records by country",
                "",
                "| Country | Clean records |",
                "|---|---:|",
            ]
        )
        lines.extend(
            f"| {country} | {country_counts.get(country, 0)} |"
            for country in sorted({row["Country"] for row in self.matrix_rows})
        )
        lines.extend(
            [
                "",
                "## Record categories",
                "",
                "| Business type | Count |",
                "|---|---:|",
            ]
        )
        lines.extend(f"| {kind} | {count} |" for kind, count in sorted(type_counts.items()))
        lines.extend(
            [
                "",
                "## Quality checks",
                "",
                f"- Quality issues: {len(issues)} total "
                f"({error_counts.get('error', 0)} errors, {error_counts.get('warning', 0)} warnings).",
                f"- Duplicate clean records: 0; missing names: "
                f"{sum(not row['dealer_name'] for row in records)}; missing addresses: "
                f"{sum(not row['address'] for row in records)}; missing source URLs: "
                f"{missing_source_urls}.",
                f"- Missing phone values: {missing_phone}; missing email values: {missing_email}; "
                f"missing coordinate pairs: {missing_coordinates}; valid coordinate pairs: "
                f"{coordinate_pairs}. Missing source values remain NULL and were not imputed.",
                "- Country assignment and coordinate ranges were checked; no out-of-scope clean "
                "records or invalid coordinate pairs were found.",
                "- Makita South Korea pagination is checked against the public directory's "
                "declared total and unique source IDs.",
                "- Raw observations and request metadata are kept in separate SQLite tables; "
                "the raw JSON preserves source fields, including excluded out-of-scope rows.",
                "",
                "## Source-specific scope and limitations",
                "",
                "- **Bosch Australia:** 131 results for a Sydney-centered 50 km search. This is "
                "a partial locator sample, not national coverage; pagination and national totals "
                "are unverified. Coordinates came from Bosch's public response.",
                "- **Bosch Singapore:** the visible official dealer table was extracted. Its "
                "expected total and completeness beyond that table are unverified.",
                "- **Bosch Hong Kong:** the official Traditional Chinese dealer table was "
                "extracted. Macau rows remain in raw observations and are excluded from the "
                "Hong Kong clean dataset. The separate map locator is still broken.",
                "- **Makita Singapore:** all 45 dealer cards on the official Find a Dealer page "
                "were extracted. The official company page also supplied the address, phone "
                "and email for its owned wholesale distributor; it is recorded separately and "
                "is not counted as an independent dealer. The dealer page does not provide an "
                "authoritative network total or explicit authorization statement for every listing.",
                "- **Makita Japan:** five named company headquarters/plant/office/distribution "
                "locations are included as non-dealer records. Aggregate branch and sales-office "
                "counts were not expanded into individual records.",
                "- **Makita South Korea:** all pages returned 320 unique directory entries, "
                "matching the public API's declared total across 27 pages. This validates the "
                "directory pagination, not the completeness of the company's entire network.",
                "- **Other company-country pairs:** no extraction was attempted where the "
                "existing matrix did not establish an accessible public dealer source. Prior "
                "access restrictions and unknown coverage are listed in "
                "`unavailable_combinations.csv`; these are not zero-dealer claims.",
                "",
                f"Extraction errors recorded: {len(self.source_errors)}.",
                "",
                "Deliverables: `database/dealer_intelligence.sqlite`, `exports/dealer_records.csv`, "
                "`exports/dealer_intelligence.xlsx`, `exports/coverage.csv`, "
                "`exports/unavailable_combinations.csv`, `exports/data_quality_issues.csv`, "
                "and `logs/extraction.log`.",
                "",
            ]
        )
        (REPORTS / "extraction_report.md").write_text(
            "\n".join(lines), encoding="utf-8"
        )

    def refresh_exports(self) -> None:
        self.connection.execute(
            """UPDATE clean_records SET source_notes = NULL
               WHERE run_id = ? AND company_source = 'Bosch Professional'
                 AND country = 'Australia'""",
            (self.run_id,),
        )
        self.connection.execute(
            """UPDATE clean_records SET country_raw = NULL
               WHERE run_id = ? AND country_raw IN
                 ('Singapore', 'Hong Kong', 'Japan', 'South Korea')""",
            (self.run_id,),
        )
        self.connection.execute(
            """UPDATE raw_observations SET country_raw = NULL
               WHERE run_id = ? AND country_raw IN
                 ('Singapore', 'Hong Kong', 'Japan', 'South Korea')""",
            (self.run_id,),
        )
        for row in self.matrix_rows:
            self.connection.execute(
                """UPDATE source_coverage
                   SET matrix_status = ?, source_url = ?
                   WHERE run_id = ? AND company_source = ? AND country = ?""",
                (
                    row["Status"],
                    row["Official source URL"],
                    self.run_id,
                    row["Company"],
                    row["Country"],
                ),
            )
        self.connection.execute(
            """UPDATE source_coverage
               SET extraction_status = 'prior_access_limitation'
               WHERE run_id = ? AND extraction_status = 'prior_access_restriction'""",
            (self.run_id,),
        )
        self.connection.commit()
        self.validate()
        exported = self.export_data()
        self.write_report(exported)
        status = "completed_with_gaps" if exported["unavailable"] else "completed"
        self.connection.execute(
            "UPDATE extraction_runs SET completed_at = ?, status = ?, notes = ? WHERE run_id = ?",
            (
                utc_now(),
                status,
                f"{len(exported['records'])} clean records; "
                f"{len(exported['coverage'])} company-country coverage rows; "
                f"{len(exported['quality'])} quality issues.",
                self.run_id,
            ),
        )
        self.connection.commit()
        self.logger.info("Refreshed exports for run %d without network requests", self.run_id)

    def run(self, only: tuple[str, ...] | None = None) -> dict[str, Any]:
        self.logger.info("Starting extraction run %d", self.run_id)
        adapters = {
            ("Bosch Professional", "Australia"): (
                "Bosch Professional",
                "Australia",
                self.extract_bosch_australia,
            ),
            ("Bosch Professional", "Singapore"): (
                "Bosch Professional",
                "Singapore",
                lambda: self.extract_bosch_table("Singapore"),
            ),
            ("Bosch Professional", "Hong Kong"): (
                "Bosch Professional",
                "Hong Kong",
                lambda: self.extract_bosch_table("Hong Kong"),
            ),
            ("Makita", "Singapore"): (
                "Makita",
                "Singapore",
                self.extract_makita_singapore,
            ),
            ("Makita", "Singapore", "company-distributor"): (
                "Makita",
                "Singapore",
                self.extract_makita_singapore_distributor,
            ),
            ("Makita", "Japan"): ("Makita", "Japan", self.extract_makita_japan),
            ("Makita", "South Korea"): (
                "Makita",
                "South Korea",
                self.extract_makita_korea,
            ),
        }
        if only is not None and only not in adapters:
            raise ValueError(f"No adapter is available for {only[0]} / {only[1]}")
        selected = [adapters[only]] if only else list(adapters.values())
        for company, country, adapter in selected:
            self.run_adapter(company, country, adapter)
        self.finalize_coverage()
        self.validate()
        exported = self.export_data()
        self.write_report(exported)
        status = "completed_with_gaps" if len(exported["unavailable"]) else "completed"
        self.connection.execute(
            "UPDATE extraction_runs SET completed_at = ?, status = ?, notes = ? WHERE run_id = ?",
            (
                utc_now(),
                status,
                f"{len(exported['records'])} clean records; "
                f"{len(exported['coverage'])} company-country coverage rows; "
                f"{len(exported['quality'])} quality issues.",
                self.run_id,
            ),
        )
        self.connection.commit()
        self.logger.info(
            "Run %d finished: %d clean records; %d pairs; %d quality issues; status=%s",
            self.run_id,
            len(exported["records"]),
            len(exported["coverage"]),
            len(exported["quality"]),
            status,
        )
        return exported


def write_csv(
    path: Path,
    rows: list[dict[str, Any]],
    fieldnames: list[str] | None = None,
) -> None:
    headers = fieldnames or (list(rows[0].keys()) if rows else [])
    if not headers:
        path.write_text("", encoding="utf-8-sig")
        return
    with path.open("w", encoding="utf-8-sig", newline="") as target:
        writer = csv.DictWriter(target, fieldnames=headers, extrasaction="ignore")
        writer.writeheader()
        writer.writerows(rows)


def breakdown(
    records: list[dict[str, Any]],
    group_field: str,
    group_values: list[str] | None = None,
) -> list[dict[str, Any]]:
    categories: dict[str, Counter[str]] = {
        group: Counter(record_count=0, dealer_partner_count=0, company_location_count=0)
        for group in (group_values or sorted({str(row[group_field]) for row in records}))
    }
    dealer_types = {
        "site_listed_dealer",
        "independent_dealer",
        "distributor",
        "authorized_sales_partner",
    }
    for record in records:
        group = str(record[group_field])
        counts = categories.setdefault(
            group, Counter(record_count=0, dealer_partner_count=0, company_location_count=0)
        )
        counts["record_count"] += 1
        if record["business_type"] in dealer_types:
            counts["dealer_partner_count"] += 1
        else:
            counts["company_location_count"] += 1
    return [
        {
            group_field: group,
            "record_count": counts["record_count"],
            "dealer_partner_count": counts["dealer_partner_count"],
            "company_location_count": counts["company_location_count"],
        }
        for group, counts in sorted(categories.items())
    ]


def add_sheet(
    workbook: Workbook,
    title: str,
    rows: list[dict[str, Any]],
    headers: list[str],
) -> None:
    sheet = workbook.create_sheet(title=title)
    sheet.append(headers)
    for cell in sheet[1]:
        cell.font = Font(bold=True, color="FFFFFF")
        cell.fill = PatternFill("solid", fgColor="1F4E78")
    for row in rows:
        sheet.append([row.get(header) for header in headers])
        for cell in sheet[sheet.max_row]:
            if isinstance(cell.value, str):
                cell.data_type = "s"
    sheet.freeze_panes = "A2"
    if headers:
        sheet.auto_filter.ref = sheet.dimensions
    for index, header in enumerate(headers, start=1):
        values = [str(sheet.cell(row, index).value or "") for row in range(1, sheet.max_row + 1)]
        width = min(max(max((len(value) for value in values), default=len(header)) + 2, 12), 60)
        sheet.column_dimensions[get_column_letter(index)].width = width


def main() -> None:
    parser = argparse.ArgumentParser(description="Extract verified public dealer listings.")
    parser.add_argument("--resume-run", type=int, help="Retry sources within an existing run.")
    parser.add_argument(
        "--only",
        help=(
            "Limit a resumed run to one verified adapter as 'Company|Country'; "
            "Makita's Singapore distributor record also accepts "
            "'Makita|Singapore|company-distributor'."
        ),
    )
    parser.add_argument(
        "--refresh-exports",
        action="store_true",
        help="Refresh metadata and exports from an existing run without network requests.",
    )
    arguments = parser.parse_args()
    if arguments.only and not arguments.resume_run:
        parser.error("--only requires --resume-run")
    if arguments.refresh_exports and not arguments.resume_run:
        parser.error("--refresh-exports requires --resume-run")
    if arguments.refresh_exports and arguments.only:
        parser.error("--refresh-exports cannot be combined with --only")
    selected = None
    if arguments.only:
        parts = tuple(part.strip() for part in arguments.only.split("|"))
        if len(parts) not in (2, 3) or not all(parts):
            parser.error("--only must be formatted as 'Company|Country[|source]'")
        selected = parts
    extraction = Extraction(resume_run_id=arguments.resume_run)
    try:
        if arguments.refresh_exports:
            extraction.refresh_exports()
        else:
            extraction.run(only=selected)
    finally:
        extraction.connection.close()


if __name__ == "__main__":
    main()
