# Project Brief

## Client and objective

The client represents Bosch Professional. The project will collect, clean,
validate, organise and analyse publicly accessible dealer/distributor
information for Bosch Professional and three competitors: Hilti, Makita and
Milwaukee Tool.

## Geographic scope

Only the following 20 markets are in scope:

- Asia: China, Hong Kong, Taiwan, Kazakhstan, Indonesia, Malaysia, Philippines,
  Singapore, Thailand, Vietnam, South Korea, Japan.
- Middle East: Turkey, UAE.
- Africa: South Africa, Egypt, Nigeria, Morocco.
- Oceania: Australia, New Zealand.

`config/target_countries.json` is the canonical country list. Do not expand
research globally.

## Expected product

1. **Overview dashboard:** database-driven KPIs, company and country comparisons,
   coverage, geographic distribution, contact/GPS availability, completeness
   and quality indicators. No fabricated or sample figures presented as real.
2. **Competitive storytelling:** three Bosch-vs-competitor stories using React,
   D3.js and Scrollama. Visuals and observations must be evidence-based.
3. **Data centre:** browse/search/filter records and download validated data as
   CSV, XLSX and SQLite, with a data dictionary and quality summary.
4. **Methodology:** sources, scope, collection and cleaning methods, validation,
   field meanings, limitations and latest extraction date.

The product has no authentication. State clearly that anyone who obtains the
deployment URL can access it; do not describe an unlisted URL as private or
secure.

## Standardised dealer record

Core fields: `dealer_name`, `address`, `phone_number`, `country`,
`email_address`, `latitude`, `longitude`. Traceability/validation fields:
`company_source`, `source_url`, `extraction_date`, `gps_source`,
`record_status`. Preserve original addresses, phone formats and source country
values where useful. Missing GPS stays NULL. Never infer coordinates from an
address during reconnaissance.

Business type must distinguish independent dealers, distributors,
company-owned stores, sales offices, service centres and authorised service
partners when evidence supports classification.

## Data quality

Validate missing fields, duplicates, country assignments, coordinate ranges,
pagination, request/page failures, unexpectedly low counts, source URL
availability and extraction dates. Compare counts only where an authoritative
expected count exists. Otherwise report completeness as unverified. Keep raw
and cleaned data separate and do not overwrite source observations.

## Phases and current authorization

1. Reconnaissance: incomplete; retain its recorded gaps and do not restart it.
2. Extraction and SQLite: Run 1 is complete with partial source coverage.
3. Client-facing application: authorized using the existing Run 1 records and
   coverage; do not wait for all 80 company-country pairs to yield records.
4. Testing, deployment preparation, and later extraction-run integration.

The application must preserve the existing database and raw observations,
read records by completed extraction run, and present unknown or inaccessible
markets as unknown rather than as zero dealers. Future extraction runs must be
selectable without overwriting Run 1.

## Phase 1 deliverables

- `reports/reconnaissance_report.md`
- `reports/country_availability_matrix.csv` (all 20 countries x all 4 companies)
- `reports/api_discovery.md`
- `reports/extraction_strategy.md`
- `reports/reconnaissance_limitations.md`

Keep all findings dated and distinguish direct observation from assumptions.
Respect site terms, robots instructions, rate limits and access restrictions.
Do not bypass authentication, CAPTCHA, bot checks or other controls. Do not use
private or unauthorised endpoints.
