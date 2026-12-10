from __future__ import annotations

import csv
import io
import sqlite3
from contextlib import contextmanager
from collections.abc import Iterator
from datetime import datetime, timezone
from pathlib import Path
from typing import Any
from urllib.parse import quote

from fastapi import FastAPI, HTTPException, Query
from fastapi.middleware.cors import CORSMiddleware
from fastapi.responses import FileResponse, Response
from fastapi.staticfiles import StaticFiles
from openpyxl import Workbook
from openpyxl.styles import Font, PatternFill


ROOT = Path(__file__).resolve().parents[1]
DATABASE = ROOT / "database" / "dealer_intelligence.sqlite"
FRONTEND_DIST = ROOT / "frontend" / "dist"
DEALER_TYPES = (
    "site_listed_dealer",
    "independent_dealer",
    "distributor",
    "authorized_sales_partner",
)
RECORD_COLUMNS = (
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
)
DATA_DICTIONARY = [
    {"field": "dealer_name", "meaning": "Name as published by the source."},
    {"field": "address", "meaning": "Original source address; not geocoded or standardized."},
    {"field": "phone_number", "meaning": "Published phone number, when available."},
    {"field": "country", "meaning": "Canonical in-scope country assigned during cleaning."},
    {"field": "country_raw", "meaning": "Original country or region value from the source."},
    {"field": "email_address", "meaning": "Published email address, when available."},
    {"field": "latitude / longitude", "meaning": "Coordinates only when present in or returned by the source."},
    {"field": "company_source", "meaning": "Brand or company whose official source supplied the record."},
    {"field": "business_type", "meaning": "Evidence-based classification; company locations are not dealer counts."},
    {"field": "source_url", "meaning": "Public page used to identify the record."},
    {"field": "gps_source", "meaning": "Source URL for returned coordinates, when available."},
    {"field": "extraction_date", "meaning": "Date the source record was collected (UTC)."},
    {"field": "record_status", "meaning": "Source-listing status retained for the record."},
    {"field": "record_id", "meaning": "Stable identifier used by the extraction pipeline."},
    {"field": "source_record_id", "meaning": "Source-provided identifier, when present."},
    {"field": "fax_number", "meaning": "Published fax number, when available."},
    {"field": "website", "meaning": "Dealer or location website, when available."},
    {"field": "source_notes", "meaning": "Additional source-specific context."},
]

app = FastAPI(
    title="Dealer Intelligence",
    description="Evidence-led dealer records, source coverage, and quality metrics.",
    version="1.0.0",
)
app.add_middleware(
    CORSMiddleware,
    allow_origins=["http://localhost:5173", "http://127.0.0.1:5173"],
    allow_methods=["GET"],
    allow_headers=["*"],
)


def connect() -> sqlite3.Connection:
    if not DATABASE.is_file():
        raise HTTPException(status_code=503, detail="The dealer database is unavailable.")
    uri = f"file:{quote(DATABASE.as_posix(), safe='/:')}?mode=ro"
    connection = sqlite3.connect(uri, uri=True, timeout=5)
    connection.row_factory = sqlite3.Row
    connection.execute("PRAGMA query_only = ON")
    return connection


@contextmanager
def database_connection() -> Iterator[sqlite3.Connection]:
    connection = connect()
    try:
        yield connection
    finally:
        connection.close()


def row_dicts(rows: list[sqlite3.Row]) -> list[dict[str, Any]]:
    return [dict(row) for row in rows]


def choose_run(connection: sqlite3.Connection, run_id: int | None) -> int:
    if run_id is None:
        row = connection.execute(
            """SELECT run_id FROM extraction_runs
               WHERE completed_at IS NOT NULL
               ORDER BY run_id DESC LIMIT 1"""
        ).fetchone()
    else:
        row = connection.execute(
            """SELECT run_id FROM extraction_runs
               WHERE run_id = ? AND completed_at IS NOT NULL""",
            (run_id,),
        ).fetchone()
    if row is None:
        raise HTTPException(status_code=404, detail="No completed extraction run was found.")
    return int(row["run_id"])


def filter_clauses(
    company: str | None,
    country: str | None,
    business_type: str | None,
    search: str | None,
) -> tuple[list[str], list[Any]]:
    clauses: list[str] = []
    values: list[Any] = []
    for column, value in (
        ("company_source", company),
        ("country", country),
        ("business_type", business_type),
    ):
        if value:
            clauses.append(f"{column} = ?")
            values.append(value)
    if search and search.strip():
        clauses.append(
            """(dealer_name LIKE ? OR address LIKE ? OR phone_number LIKE ?
               OR email_address LIKE ? OR source_notes LIKE ?)"""
        )
        term = f"%{search.strip()}%"
        values.extend([term] * 5)
    return clauses, values


def selected_records(
    connection: sqlite3.Connection,
    run_id: int,
    company: str | None = None,
    country: str | None = None,
    business_type: str | None = None,
    search: str | None = None,
) -> list[dict[str, Any]]:
    clauses, values = filter_clauses(company, country, business_type, search)
    where = " AND ".join(["run_id = ?"] + clauses)
    rows = connection.execute(
        f"""SELECT {", ".join(RECORD_COLUMNS)} FROM clean_records
            WHERE {where}
            ORDER BY company_source, country, dealer_name, address""",
        [run_id, *values],
    ).fetchall()
    return row_dicts(rows)


def count_by(connection: sqlite3.Connection, run_id: int, column: str) -> dict[str, int]:
    if column not in {"company_source", "country", "business_type"}:
        raise ValueError(f"Unsupported grouping column: {column}")
    return {
        row[column]: int(row["total"])
        for row in connection.execute(
            f"""SELECT {column}, COUNT(*) AS total FROM clean_records
                WHERE run_id = ? AND business_type IN ({",".join("?" for _ in DEALER_TYPES)})
                GROUP BY {column}""",
            [run_id, *DEALER_TYPES],
        )
    }


def completeness(connection: sqlite3.Connection, run_id: int) -> dict[str, int]:
    total = int(
        connection.execute(
            "SELECT COUNT(*) FROM clean_records WHERE run_id = ?", (run_id,)
        ).fetchone()[0]
    )
    fields = {
        "dealer_name": "dealer_name",
        "address": "address",
        "phone_number": "phone_number",
        "email_address": "email_address",
        "source_url": "source_url",
    }
    missing: dict[str, int] = {}
    for key, expression in fields.items():
        condition = f"({expression} IS NULL OR TRIM({expression}) = '')"
        missing[key] = int(
            connection.execute(
                f"SELECT COUNT(*) FROM clean_records WHERE run_id = ? AND {condition}",
                (run_id,),
            ).fetchone()[0]
        )
    missing_coordinates = int(
        connection.execute(
            """SELECT COUNT(*) FROM clean_records WHERE run_id = ?
               AND (latitude IS NULL OR longitude IS NULL)""",
            (run_id,),
        ).fetchone()[0]
    )
    valid_coordinates = int(
        connection.execute(
            """SELECT COUNT(*) FROM clean_records WHERE run_id = ?
               AND latitude BETWEEN -90 AND 90
               AND longitude BETWEEN -180 AND 180""",
            (run_id,),
        ).fetchone()[0]
    )
    invalid_coordinates = int(
        connection.execute(
            """SELECT COUNT(*) FROM clean_records WHERE run_id = ?
               AND ((latitude IS NOT NULL AND latitude NOT BETWEEN -90 AND 90)
                 OR (longitude IS NOT NULL AND longitude NOT BETWEEN -180 AND 180))""",
            (run_id,),
        ).fetchone()[0]
    )
    return {
        "record_count": total,
        "missing_name_count": missing["dealer_name"],
        "missing_address_count": missing["address"],
        "missing_phone_count": missing["phone_number"],
        "missing_email_count": missing["email_address"],
        "missing_coordinate_count": missing_coordinates,
        "valid_coordinate_count": valid_coordinates,
        "invalid_coordinate_count": invalid_coordinates,
        "missing_source_url_count": missing["source_url"],
    }


@app.get("/api/health")
def health() -> dict[str, str]:
    with database_connection() as connection:
        connection.execute("SELECT 1").fetchone()
    return {"status": "ok"}


@app.get("/api/runs")
def runs() -> dict[str, Any]:
    with database_connection() as connection:
        rows = connection.execute(
            """SELECT r.run_id, r.started_at, r.completed_at, r.status, r.notes,
                      COUNT(DISTINCT c.record_id) AS record_count
               FROM extraction_runs r
               LEFT JOIN clean_records c ON c.run_id = r.run_id
               WHERE r.completed_at IS NOT NULL
               GROUP BY r.run_id
               ORDER BY r.run_id DESC"""
        ).fetchall()
    return {"runs": row_dicts(rows)}


@app.get("/api/overview")
def overview(run_id: int | None = None) -> dict[str, Any]:
    with database_connection() as connection:
        selected_run = choose_run(connection, run_id)
        run = dict(
            connection.execute(
                "SELECT * FROM extraction_runs WHERE run_id = ?", (selected_run,)
            ).fetchone()
        )
        all_records = int(
            connection.execute(
                "SELECT COUNT(*) FROM clean_records WHERE run_id = ?", (selected_run,)
            ).fetchone()[0]
        )
        company_locations = int(
            connection.execute(
                """SELECT COUNT(*) FROM clean_records
                   WHERE run_id = ? AND business_type LIKE 'company_%'""",
                (selected_run,),
            ).fetchone()[0]
        )
        dealer_by_company = count_by(connection, selected_run, "company_source")
        dealer_by_country = count_by(connection, selected_run, "country")
        company_by_country = {
            row["country"]: int(row["total"])
            for row in connection.execute(
                """SELECT country, COUNT(*) AS total FROM clean_records
                   WHERE run_id = ? AND business_type LIKE 'company_%'
                   GROUP BY country""",
                (selected_run,),
            )
        }
        company_location_breakdown = [
            dict(row)
            for row in connection.execute(
                """SELECT company_source, country, business_type, COUNT(*) AS record_count
                   FROM clean_records
                   WHERE run_id = ? AND business_type LIKE 'company_%'
                   GROUP BY company_source, country, business_type
                   ORDER BY company_source, country, business_type""",
                (selected_run,),
            )
        ]
        coverage_rows = connection.execute(
            """SELECT company_source, country, extraction_status, matrix_status,
                      clean_record_count, scope_note, limitation, source_url
               FROM source_coverage WHERE run_id = ?
               ORDER BY company_source, country""",
            (selected_run,),
        ).fetchall()
        coverage_status_counts: dict[str, int] = {}
        for row in coverage_rows:
            status = row["extraction_status"]
            coverage_status_counts[status] = coverage_status_counts.get(status, 0) + 1
        latest_date = connection.execute(
            "SELECT MAX(extraction_date) FROM clean_records WHERE run_id = ?",
            (selected_run,),
        ).fetchone()[0]
        quality_issue_count = int(
            connection.execute(
                "SELECT COUNT(*) FROM quality_issues WHERE run_id = ?", (selected_run,)
            ).fetchone()[0]
        )
        quality = completeness(connection, selected_run)
    return {
        "run": run,
        "record_count": all_records,
        "dealer_record_count": sum(dealer_by_company.values()),
        "company_location_count": company_locations,
        "dealer_records_by_company": dealer_by_company,
        "dealer_records_by_country": dealer_by_country,
        "company_locations_by_country": company_by_country,
        "company_location_breakdown": company_location_breakdown,
        "coverage_pair_count": len(coverage_rows),
        "coverage_status_counts": coverage_status_counts,
        "latest_extraction_date": latest_date,
        "quality_issue_count": quality_issue_count,
        "completeness": quality,
    }


@app.get("/api/coverage")
def coverage(run_id: int | None = None) -> dict[str, Any]:
    with database_connection() as connection:
        selected_run = choose_run(connection, run_id)
        rows = connection.execute(
            """SELECT sc.company_source, sc.country, sc.matrix_status,
                      sc.extraction_status, sc.clean_record_count, sc.raw_record_count,
                      sc.declared_source_total, sc.pages_captured, sc.pages_reported,
                      sc.scope_note, sc.limitation, sc.source_url,
                      SUM(CASE WHEN cr.business_type IN
                          ('site_listed_dealer', 'independent_dealer', 'distributor',
                           'authorized_sales_partner') THEN 1 ELSE 0 END) AS dealer_count,
                      SUM(CASE WHEN cr.business_type LIKE 'company_%' THEN 1 ELSE 0 END)
                          AS company_location_count
               FROM source_coverage sc
               LEFT JOIN clean_records cr
                 ON cr.run_id = sc.run_id
                AND cr.company_source = sc.company_source
                AND cr.country = sc.country
               WHERE sc.run_id = ?
               GROUP BY sc.run_id, sc.company_source, sc.country
               ORDER BY sc.company_source, sc.country""",
            (selected_run,),
        ).fetchall()
    return {"run_id": selected_run, "pairs": row_dicts(rows)}


@app.get("/api/records")
def records(
    run_id: int | None = None,
    company: str | None = None,
    country: str | None = None,
    business_type: str | None = None,
    search: str | None = Query(default=None, max_length=200),
    page: int = Query(default=1, ge=1),
    page_size: int = Query(default=25, ge=1, le=100),
) -> dict[str, Any]:
    with database_connection() as connection:
        selected_run = choose_run(connection, run_id)
        clauses, values = filter_clauses(company, country, business_type, search)
        where = " AND ".join(["run_id = ?"] + clauses)
        total = int(
            connection.execute(
                f"SELECT COUNT(*) FROM clean_records WHERE {where}",
                [selected_run, *values],
            ).fetchone()[0]
        )
        rows = connection.execute(
            f"""SELECT {", ".join(RECORD_COLUMNS)} FROM clean_records
                WHERE {where}
                ORDER BY company_source, country, dealer_name, address
                LIMIT ? OFFSET ?""",
            [selected_run, *values, page_size, (page - 1) * page_size],
        ).fetchall()
        filter_options = {
            "companies": [
                row[0]
                for row in connection.execute(
                    """SELECT DISTINCT company_source FROM source_coverage
                       WHERE run_id = ? ORDER BY company_source""",
                    (selected_run,),
                )
            ],
            "countries": [
                row[0]
                for row in connection.execute(
                    """SELECT DISTINCT country FROM source_coverage
                       WHERE run_id = ? ORDER BY country""",
                    (selected_run,),
                )
            ],
            "business_types": [
                row[0]
                for row in connection.execute(
                    """SELECT DISTINCT business_type FROM clean_records
                       WHERE run_id = ? ORDER BY business_type""",
                    (selected_run,),
                )
            ],
        }
    return {
        "run_id": selected_run,
        "total": total,
        "page": page,
        "page_size": page_size,
        "records": row_dicts(rows),
        "filter_options": filter_options,
    }


@app.get("/api/locations")
def locations(
    run_id: int | None = None,
    company: str | None = None,
    country: str | None = None,
) -> dict[str, Any]:
    clauses = ["run_id = ?", "latitude BETWEEN -90 AND 90", "longitude BETWEEN -180 AND 180"]
    values: list[Any] = []
    if company:
        clauses.append("company_source = ?")
        values.append(company)
    if country:
        clauses.append("country = ?")
        values.append(country)
    with database_connection() as connection:
        selected_run = choose_run(connection, run_id)
        rows = connection.execute(
            f"""SELECT record_id, dealer_name, country, company_source,
                       latitude, longitude, business_type, source_url
                FROM clean_records WHERE {' AND '.join(clauses)}
                ORDER BY company_source, country, dealer_name""",
            [selected_run, *values],
        ).fetchall()
    return {"run_id": selected_run, "locations": row_dicts(rows)}


@app.get("/api/quality")
def quality(run_id: int | None = None) -> dict[str, Any]:
    with database_connection() as connection:
        selected_run = choose_run(connection, run_id)
        metrics = completeness(connection, selected_run)
        issues = connection.execute(
            """SELECT severity, issue_code, company_source, country, record_id, details
               FROM quality_issues WHERE run_id = ?
               ORDER BY severity, issue_code, company_source, country""",
            (selected_run,),
        ).fetchall()
        duplicates = int(
            connection.execute(
                """SELECT COUNT(*) FROM (
                       SELECT record_id FROM clean_records WHERE run_id = ?
                       GROUP BY record_id HAVING COUNT(*) > 1
                   )""",
                (selected_run,),
            ).fetchone()[0]
        )
    return {
        "run_id": selected_run,
        **metrics,
        "duplicate_record_ids": duplicates,
        "issues": row_dicts(issues),
        "address_validation": "Presence checked; semantic address completeness is not independently verified.",
    }


@app.get("/api/data-dictionary")
def data_dictionary() -> dict[str, Any]:
    return {"fields": DATA_DICTIONARY}


def export_params(
    run_id: int | None,
    company: str | None,
    country: str | None,
    business_type: str | None,
    search: str | None,
) -> tuple[int, list[dict[str, Any]]]:
    with database_connection() as connection:
        selected_run = choose_run(connection, run_id)
        data = selected_records(
            connection, selected_run, company, country, business_type, search
        )
    return selected_run, data


def spreadsheet_safe(value: Any) -> Any:
    if isinstance(value, str) and value.lstrip().startswith(("=", "+", "-", "@")):
        return "'" + value
    return value


def export_filename(
    extension: str,
    company: str | None = None,
    country: str | None = None,
    business_type: str | None = None,
    search: str | None = None,
) -> str:
    stamp = datetime.now(timezone.utc).date().isoformat()
    filtered = any(
        bool(value and value.strip())
        for value in (company, country, business_type, search)
    )
    prefix = "dealer_intelligence_filtered" if filtered else "dealer_intelligence_export"
    return f"{prefix}_{stamp}.{extension}"


@app.get("/api/download/csv")
def download_csv(
    run_id: int | None = None,
    company: str | None = None,
    country: str | None = None,
    business_type: str | None = None,
    search: str | None = Query(default=None, max_length=200),
) -> Response:
    _, data = export_params(run_id, company, country, business_type, search)
    filename = export_filename("csv", company, country, business_type, search)
    stream = io.StringIO(newline="")
    writer = csv.DictWriter(stream, fieldnames=RECORD_COLUMNS, extrasaction="ignore")
    writer.writeheader()
    for row in data:
        writer.writerow({key: spreadsheet_safe(row.get(key)) for key in RECORD_COLUMNS})
    return Response(
        stream.getvalue(),
        media_type="text/csv; charset=utf-8",
        headers={
            "Content-Disposition": f'attachment; filename="{filename}"'
        },
    )


@app.get("/api/download/dealer-csv")
def download_dealer_csv(
    run_id: int | None = None,
    country: str | None = None,
    companies: list[str] | None = Query(default=None),
) -> Response:
    with database_connection() as connection:
        selected_run = choose_run(connection, run_id)
        clauses = [
            "run_id = ?",
            f"business_type IN ({','.join('?' for _ in DEALER_TYPES)})",
        ]
        values: list[Any] = [selected_run, *DEALER_TYPES]
        if country:
            clauses.append("country = ?")
            values.append(country)
        if companies:
            clauses.append(
                f"company_source IN ({','.join('?' for _ in companies)})"
            )
            values.extend(companies)
        rows = connection.execute(
            f"""SELECT {", ".join(RECORD_COLUMNS)} FROM clean_records
                WHERE {" AND ".join(clauses)}
                ORDER BY company_source, country, dealer_name, address""",
            values,
        ).fetchall()
    stream = io.StringIO(newline="")
    writer = csv.DictWriter(stream, fieldnames=RECORD_COLUMNS, extrasaction="ignore")
    writer.writeheader()
    for row in row_dicts(rows):
        writer.writerow({key: spreadsheet_safe(row.get(key)) for key in RECORD_COLUMNS})
    return Response(
        stream.getvalue(),
        media_type="text/csv; charset=utf-8",
        headers={
            "Content-Disposition": f'attachment; filename="dealer-listings-run-{selected_run}.csv"'
        },
    )


@app.get("/api/download/xlsx")
def download_xlsx(
    run_id: int | None = None,
    company: str | None = None,
    country: str | None = None,
    business_type: str | None = None,
    search: str | None = Query(default=None, max_length=200),
) -> Response:
    _, data = export_params(run_id, company, country, business_type, search)
    filename = export_filename("xlsx", company, country, business_type, search)
    workbook = Workbook()
    sheet = workbook.active
    sheet.title = "Records"
    sheet.append(list(RECORD_COLUMNS))
    for cell in sheet[1]:
        cell.font = Font(bold=True, color="FFFFFF")
        cell.fill = PatternFill("solid", fgColor="17324D")
    for row in data:
        sheet.append([spreadsheet_safe(row.get(column)) for column in RECORD_COLUMNS])
    sheet.freeze_panes = "A2"
    sheet.auto_filter.ref = sheet.dimensions
    dictionary = workbook.create_sheet("Data dictionary")
    dictionary.append(["Field", "Meaning"])
    for row in DATA_DICTIONARY:
        dictionary.append([row["field"], row["meaning"]])
    for cell in dictionary[1]:
        cell.font = Font(bold=True, color="FFFFFF")
        cell.fill = PatternFill("solid", fgColor="17324D")
    output = io.BytesIO()
    workbook.save(output)
    return Response(
        output.getvalue(),
        media_type="application/vnd.openxmlformats-officedocument.spreadsheetml.sheet",
        headers={
            "Content-Disposition": f'attachment; filename="{filename}"'
        },
    )


@app.get("/api/download/sqlite")
def download_sqlite() -> Response:
    snapshot = sqlite3.connect(":memory:")
    try:
        with database_connection() as source:
            source.backup(snapshot)
        content = snapshot.serialize()
    finally:
        snapshot.close()
    return Response(
        content,
        media_type="application/vnd.sqlite3",
        headers={"Content-Disposition": 'attachment; filename="dealer_intelligence.sqlite"'},
    )


if FRONTEND_DIST.is_dir():
    app.mount(
        "/assets",
        StaticFiles(directory=FRONTEND_DIST / "assets", check_dir=False),
        name="frontend-assets",
    )

    @app.get("/{path:path}", include_in_schema=False)
    def frontend(path: str) -> FileResponse:
        target = (FRONTEND_DIST / path).resolve()
        if target != FRONTEND_DIST.resolve() and FRONTEND_DIST.resolve() not in target.parents:
            raise HTTPException(status_code=404, detail="Not found.")
        file_path = target if target.is_file() else FRONTEND_DIST / "index.html"
        if not file_path.is_file():
            raise HTTPException(status_code=404, detail="Frontend build not found.")
        return FileResponse(file_path)
