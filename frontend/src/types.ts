export type Run = {
  run_id: number;
  started_at: string;
  completed_at: string;
  status: string;
  notes: string | null;
  record_count: number;
};

export type Overview = {
  run: Run;
  record_count: number;
  dealer_record_count: number;
  company_location_count: number;
  dealer_records_by_company: Record<string, number>;
  dealer_records_by_country: Record<string, number>;
  company_locations_by_country: Record<string, number>;
  company_location_breakdown: Array<{
    company_source: string;
    country: string;
    business_type: string;
    record_count: number;
  }>;
  coverage_pair_count: number;
  coverage_status_counts: Record<string, number>;
  latest_extraction_date: string | null;
  quality_issue_count: number;
  completeness: {
    record_count: number;
    missing_name_count: number;
    missing_address_count: number;
    missing_phone_count: number;
    missing_email_count: number;
    missing_coordinate_count: number;
    valid_coordinate_count: number;
    invalid_coordinate_count: number;
    missing_source_url_count: number;
  };
};

export type CoveragePair = {
  company_source: string;
  country: string;
  matrix_status: string;
  extraction_status: string;
  clean_record_count: number;
  raw_record_count: number;
  declared_source_total: number | null;
  pages_captured: number | null;
  pages_reported: number | null;
  scope_note: string;
  limitation: string;
  source_url: string;
  dealer_count: number;
  company_location_count: number;
};

export type DealerRecord = {
  record_id: string;
  dealer_name: string | null;
  address: string | null;
  phone_number: string | null;
  country: string;
  email_address: string | null;
  latitude: number | null;
  longitude: number | null;
  company_source: string;
  source_url: string;
  extraction_date: string;
  gps_source: string | null;
  record_status: string;
  business_type: string;
  country_raw: string | null;
  source_record_id: string | null;
  fax_number: string | null;
  website: string | null;
  source_notes: string | null;
};

export type RecordPage = {
  run_id: number;
  total: number;
  page: number;
  page_size: number;
  records: DealerRecord[];
  filter_options: {
    companies: string[];
    countries: string[];
    business_types: string[];
  };
};

export type Quality = {
  run_id: number;
  record_count: number;
  missing_name_count: number;
  missing_address_count: number;
  missing_phone_count: number;
  missing_email_count: number;
  missing_coordinate_count: number;
  valid_coordinate_count: number;
  invalid_coordinate_count: number;
  missing_source_url_count: number;
  duplicate_record_ids: number;
  issues: Array<{
    severity: string;
    issue_code: string;
    company_source: string | null;
    country: string | null;
    record_id: string | null;
    details: string;
  }>;
  address_validation: string;
};
