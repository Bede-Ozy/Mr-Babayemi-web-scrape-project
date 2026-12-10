import type {
  CoveragePair,
  DealerRecord,
  Overview,
  Quality,
  RecordPage,
  Run,
} from "./types";

const API_BASE = import.meta.env.VITE_API_BASE ?? "";

async function get<T>(path: string): Promise<T> {
  const response = await fetch(`${API_BASE}${path}`);
  if (!response.ok) {
    const body = await response.json().catch(() => null);
    throw new Error(body?.detail ?? `Request failed (${response.status}).`);
  }
  return (await response.json()) as T;
}

export function getRuns() {
  return get<{ runs: Run[] }>("/api/runs");
}

export function getOverview(runId: number) {
  return get<Overview>(`/api/overview?run_id=${runId}`);
}

export function getCoverage(runId: number) {
  return get<{ run_id: number; pairs: CoveragePair[] }>(
    `/api/coverage?run_id=${runId}`,
  );
}

export function getLocations(runId: number) {
  return get<{
    locations: Array<
      Pick<
        DealerRecord,
        | "record_id"
        | "dealer_name"
        | "country"
        | "company_source"
        | "latitude"
        | "longitude"
        | "business_type"
        | "source_url"
      >
    >;
  }>(`/api/locations?run_id=${runId}`);
}

export function getQuality(runId: number) {
  return get<Quality>(`/api/quality?run_id=${runId}`);
}

export function getDataDictionary() {
  return get<{
    fields: Array<{ field: string; meaning: string }>;
  }>("/api/data-dictionary");
}

export type RecordFilters = {
  company?: string;
  country?: string;
  business_type?: string;
  search?: string;
  page?: number;
  page_size?: number;
};

function toQuery(runId: number, filters: RecordFilters) {
  const params = new URLSearchParams({ run_id: String(runId) });
  for (const [key, value] of Object.entries(filters)) {
    if (value) params.set(key, String(value));
  }
  return params.toString();
}

export function getRecords(runId: number, filters: RecordFilters) {
  return get<RecordPage>(`/api/records?${toQuery(runId, filters)}`);
}

export function downloadUrl(
  format: "csv" | "xlsx",
  runId: number,
  filters: RecordFilters = {},
) {
  const { page: _page, page_size: _pageSize, ...exportFilters } = filters;
  return `${API_BASE}/api/download/${format}?${toQuery(runId, exportFilters)}`;
}

export function dealerCsvDownloadUrl(
  runId: number,
  country: string,
  companies: string[],
) {
  const params = new URLSearchParams({
    run_id: String(runId),
    country,
  });
  companies.forEach((company) => params.append("companies", company));
  return `${API_BASE}/api/download/dealer-csv?${params.toString()}`;
}

export function databaseDownloadUrl() {
  return `${API_BASE}/api/download/sqlite`;
}
