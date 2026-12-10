import { useEffect, useMemo, useState } from "react";
import type { ReactNode } from "react";
import {
  Link,
  NavLink,
  Route,
  Routes,
  useLocation,
} from "react-router-dom";
import scrollama from "scrollama";
import {
  dealerCsvDownloadUrl,
  databaseDownloadUrl,
  downloadUrl,
  getCoverage,
  getDataDictionary,
  getLocations,
  getOverview,
  getQuality,
  getRecords,
  getRuns,
  type RecordFilters,
} from "./api";
import { BarChart } from "./charts/BarChart";
import { CoverageMatrix } from "./charts/CoverageMatrix";
import { DealerMap } from "./charts/DealerMap";
import type {
  CoveragePair,
  DealerRecord,
  Quality,
} from "./types";

const companyNames = [
  "Bosch Professional",
  "Hilti",
  "Makita",
  "Milwaukee Tool",
];

function useResource<T>(loader: () => Promise<T>, dependencies: unknown[]) {
  const [data, setData] = useState<T | null>(null);
  const [error, setError] = useState<string | null>(null);
  const [loading, setLoading] = useState(true);

  useEffect(() => {
    let active = true;
    setLoading(true);
    setError(null);
    loader()
      .then((result) => {
        if (active) setData(result);
      })
      .catch((reason: unknown) => {
        if (active) {
          setError(reason instanceof Error ? reason.message : "The request failed.");
        }
      })
      .finally(() => {
        if (active) setLoading(false);
      });
    return () => {
      active = false;
    };
    // Loaders are stable for each run/filter tuple supplied by the caller.
    // eslint-disable-next-line react-hooks/exhaustive-deps
  }, dependencies);

  return { data, error, loading };
}

function Loading({ label = "Loading project data…" }: { label?: string }) {
  return <p className="state-message">{label}</p>;
}

function ErrorMessage({ message }: { message: string }) {
  return (
    <div className="error-message" role="alert">
      <strong>Data could not be loaded.</strong>
      <span>{message}</span>
    </div>
  );
}

function PageIntro({
  eyebrow,
  title,
  description,
  aside,
}: {
  eyebrow: string;
  title: string;
  description: string;
  aside?: ReactNode;
}) {
  return (
    <header className="page-intro">
      <div>
        <p className="eyebrow">{eyebrow}</p>
        <h1>{title}</h1>
        <p className="intro-copy">{description}</p>
      </div>
      {aside}
    </header>
  );
}

function formatDate(value: string | null | undefined) {
  if (!value) return "Not recorded";
  const parsed = new Date(value);
  return Number.isNaN(parsed.valueOf())
    ? value
    : new Intl.DateTimeFormat("en", { dateStyle: "medium", timeZone: "UTC" }).format(parsed);
}

function statusLabel(status: string) {
  const labels: Record<string, string> = {
    source_listing_extracted: "Listing extracted",
    partial_locator_sample: "Partial locator sample",
    company_locations_only: "Company locations only",
    prior_access_limitation: "Prior access limitation",
    not_extracted: "Not extracted",
  };
  return labels[status] ?? status.replaceAll("_", " ");
}

function SiteHeader({
  runId,
}: {
  runId: number;
}) {
  return (
    <div className="site-header">
      <Link to="/" className="wordmark" aria-label="Dealer Intelligence home">
        <span className="wordmark-mark">DI</span>
        <span>
          <strong>Dealer comparison</strong>
          <small>Compare verified dealer listings by country</small>
        </span>
      </Link>
      <nav className="primary-nav" aria-label="Primary">
        <NavLink to="/" end>Dealer comparison</NavLink>
        <NavLink to="/data">Data Centre</NavLink>
      </nav>
      <span className="active-run">Latest verified data · Run {runId}</span>
    </div>
  );
}

function SiteFooter() {
  return (
    <footer className="site-footer">
      <span>Dealer listings are based on public sources and may be incomplete.</span>
      <span>Anyone with this link can access this application.</span>
    </footer>
  );
}

const dealerTypes = new Set([
  "site_listed_dealer",
  "independent_dealer",
  "distributor",
  "authorized_sales_partner",
]);

async function getAllDealerRecords(
  runId: number,
  country: string,
  company: string,
): Promise<DealerRecord[]> {
  const records: DealerRecord[] = [];
  let page = 1;
  let total = 0;
  do {
    const result = await getRecords(runId, {
      company,
      country,
      page,
      page_size: 100,
    });
    records.push(...result.records);
    total = result.total;
    page += 1;
  } while (records.length < total);
  return records.filter((record) => dealerTypes.has(record.business_type));
}

function coverageMessage(pair: CoveragePair) {
  if (pair.dealer_count > 0) {
    return pair.extraction_status === "source_listing_extracted"
      ? "Listings found in a public source; the total network may be larger."
      : "Partial listings only; this is not a complete country count.";
  }
  switch (pair.extraction_status) {
    case "not_extracted":
      return "This market has not yet been researched.";
    case "prior_access_limitation":
      return "Available sources could not be verified.";
    case "company_locations_only":
      return "Company locations were found, but no dealer listings were verified.";
    case "partial_locator_sample":
      return "A partial source sample is available, but no dealer listing is verified.";
    default:
      return "No dealer listing is verified in this run; that does not mean none exist.";
  }
}

function dealerTypeLabel(type: string) {
  if (type === "site_listed_dealer") return "Dealer listing";
  if (type === "independent_dealer") return "Independent dealer";
  if (type === "distributor") return "Distributor";
  if (type === "authorized_sales_partner") return "Authorised sales partner";
  return type;
}

function DealerComparisonPage({ runId }: { runId: number }) {
  const [country, setCountry] = useState("");
  const [selectedCompanies, setSelectedCompanies] = useState(companyNames);
  const coverage = useResource(() => getCoverage(runId), [runId]);
  const selectedKey = selectedCompanies.join("|");
  const dealerRecords = useResource(
    async () => {
      if (!country || selectedCompanies.length === 0) return [];
      const groups = await Promise.all(
        selectedCompanies.map((company) => getAllDealerRecords(runId, country, company)),
      );
      return groups.flat().sort((a, b) => {
        const companyOrder =
          companyNames.indexOf(a.company_source) - companyNames.indexOf(b.company_source);
        return companyOrder || (a.dealer_name ?? "").localeCompare(b.dealer_name ?? "");
      });
    },
    [runId, country, selectedKey],
  );

  if (coverage.loading) return <Loading label="Loading country coverage…" />;
  if (coverage.error) return <ErrorMessage message={coverage.error} />;
  if (!coverage.data) return null;

  const pairs = coverage.data.pairs;
  const countries = [...new Set(pairs.map((pair) => pair.country))].sort((a, b) =>
    a.localeCompare(b),
  );
  const countryPairs = pairs.filter((pair) => pair.country === country);
  const toggleCompany = (company: string) => {
    setSelectedCompanies((current) =>
      current.includes(company)
        ? current.filter((item) => item !== company)
        : companyNames.filter((item) => current.includes(item) || item === company),
    );
  };

  return (
    <>
      <PageIntro
        eyebrow="Competitive dealer comparison"
        title="Compare dealer networks by country"
        description="Choose a country, then select the businesses to compare their verified dealer and distributor listings."
        aside={
          <div className="download-group">
            <a className="button button-primary" href={downloadUrl("csv", runId)} download>
              Download CSV
            </a>
            <a className="button button-primary" href={downloadUrl("xlsx", runId)} download>
              Download Excel (.xlsx)
            </a>
            <Link className="button button-secondary" to="/data">
              Data Centre
            </Link>
          </div>
        }
      />

      <section className="panel comparison-filters" aria-label="Comparison filters">
        <label className="country-filter">
          <span>1. Choose a country</span>
          <select
            value={country}
            onChange={(event) => setCountry(event.target.value)}
            aria-label="Filter by country"
          >
            <option value="">Select a country</option>
            {countries.map((name) => <option key={name} value={name}>{name}</option>)}
          </select>
        </label>
        <fieldset className="company-filter" disabled={!country}>
          <legend>2. Choose businesses to compare</legend>
          <div className="company-options">
            {companyNames.map((company) => (
              <label key={company} className="company-option">
                <input
                  type="checkbox"
                  checked={selectedCompanies.includes(company)}
                  onChange={() => toggleCompany(company)}
                />
                <span className={`brand-dot brand-${slug(company)}`} />
                {company}
              </label>
            ))}
          </div>
        </fieldset>
      </section>

      {country && (
        <section className="comparison-results" aria-live="polite">
          <div className="comparison-counts">
            {companyNames.map((company) => {
              const pair = countryPairs.find((item) => item.company_source === company);
              const isSelected = selectedCompanies.includes(company);
              return (
                <article
                  className={`comparison-card${isSelected ? " comparison-card-selected" : ""}`}
                  key={company}
                >
                  <span className="comparison-company">
                    <i className={`brand-dot brand-${slug(company)}`} />
                    {company}
                  </span>
                  <strong>{(pair?.dealer_count ?? 0).toLocaleString()}</strong>
                  <span className="comparison-card-label">verified listings in {country}</span>
                  <p>{pair ? coverageMessage(pair) : "No coverage information is available."}</p>
                </article>
              );
            })}
          </div>

          <section className="panel dealer-list-panel">
            <div className="panel-heading">
              <div>
                <p className="eyebrow">{country}</p>
                <h2>Dealer and distributor listings</h2>
              </div>
              <div className="dealer-list-actions">
                {dealerRecords.data && (
                  <span className="unit-label">
                    {dealerRecords.data.length.toLocaleString()} listings shown
                  </span>
                )}
                {selectedCompanies.length > 0 && (
                  <a
                    className="button button-secondary"
                    href={dealerCsvDownloadUrl(runId, country, selectedCompanies)}
                  >
                    Download CSV
                  </a>
                )}
              </div>
            </div>
            <p className="comparison-caveat">
              Counts reflect verified source listings, not guaranteed complete national networks.
              Service centres and company-owned locations are excluded.
            </p>
            {!selectedCompanies.length ? (
              <p className="empty-state">Select at least one business to see its listings.</p>
            ) : dealerRecords.loading ? (
              <Loading label={`Loading dealer listings for ${country}…`} />
            ) : dealerRecords.error ? (
              <ErrorMessage message={dealerRecords.error} />
            ) : !dealerRecords.data?.length ? (
              <p className="empty-state">
                No verified dealer listings for the selected businesses in this country and run.
                Coverage may be incomplete.
              </p>
            ) : (
              <div className="table-scroll">
                <table>
                  <thead>
                    <tr>
                      <th scope="col">Business</th>
                      <th scope="col">Dealer / distributor</th>
                      <th scope="col">Address</th>
                      <th scope="col">Listing type</th>
                      <th scope="col">Source</th>
                    </tr>
                  </thead>
                  <tbody>
                    {dealerRecords.data.map((record) => (
                      <tr key={record.record_id}>
                        <td>{record.company_source}</td>
                        <td>{record.dealer_name ?? "Name not provided"}</td>
                        <td className="address-cell">{record.address ?? "Address not provided"}</td>
                        <td>{dealerTypeLabel(record.business_type)}</td>
                        <td>
                          <a href={record.source_url} target="_blank" rel="noreferrer">
                            View source ↗
                          </a>
                        </td>
                      </tr>
                    ))}
                  </tbody>
                </table>
              </div>
            )}
          </section>
        </section>
      )}
    </>
  );
}

function OverviewPage({ runId }: { runId: number }) {
  const overview = useResource(() => getOverview(runId), [runId]);
  const coverage = useResource(() => getCoverage(runId), [runId]);
  const locations = useResource(() => getLocations(runId), [runId]);

  if (overview.loading || coverage.loading || locations.loading) return <Loading />;
  if (overview.error) return <ErrorMessage message={overview.error} />;
  if (coverage.error) return <ErrorMessage message={coverage.error} />;
  if (locations.error) return <ErrorMessage message={locations.error} />;
  if (!overview.data || !coverage.data || !locations.data) return null;

  const data = overview.data;
  const pairs = coverage.data.pairs;
  const companyData = companyNames.map((name) => ({
    label: name,
    value: data.dealer_records_by_company[name] ?? null,
    note: "No dealer records extracted",
  }));
  const countryData = Object.entries(data.dealer_records_by_country)
    .map(([label, value]) => ({ label, value }))
    .sort((a, b) => b.value - a.value);
  const statusCounts = data.coverage_status_counts;
  const dealerCoverageCount =
    (statusCounts.source_listing_extracted ?? 0) +
    (statusCounts.partial_locator_sample ?? 0);

  return (
    <>
      <PageIntro
        eyebrow={`Overview · Run ${data.run.run_id}`}
        title="The dealer landscape, as evidenced"
        description="A source-led view of published dealer listings and company locations. Counts describe records gathered from specific public sources, not complete national networks."
        aside={<span className="date-stamp">Latest extraction · {formatDate(data.latest_extraction_date)}</span>}
      />
      <div className="evidence-banner">
        <strong>Coverage is partial.</strong>
        <span>
          {dealerCoverageCount} of {data.coverage_pair_count} company-country combinations produced dealer listings;
          unresearched and inaccessible markets remain unknown, not zero.
        </span>
        <Link to="/methodology">Read the scope notes</Link>
      </div>

      <section className="metric-row" aria-label="Run summary">
        <Metric label="Clean records" value={data.record_count} note="Dealer and company-location records" />
        <Metric label="Dealer records" value={data.dealer_record_count} note="Excludes company network locations" />
        <Metric label="Company locations" value={data.company_location_count} note="Shown separately from dealers" />
        <Metric label="With source coordinates" value={data.completeness.valid_coordinate_count} note="Mapped only when coordinates are valid" />
      </section>

      <div className="dashboard-grid">
        <section className="panel chart-panel">
          <div className="panel-heading">
            <div>
              <p className="eyebrow">Observed records</p>
              <h2>Dealer listings by company</h2>
            </div>
            <span className="unit-label">Record count</span>
          </div>
          <BarChart data={companyData} label="Dealer records by company" />
          <p className="chart-footnote">
            No listing is shown as zero dealers. “No dealer records extracted” means this run contains no dealer record for that company.
          </p>
        </section>
        <section className="panel chart-panel">
          <div className="panel-heading">
            <div>
              <p className="eyebrow">Observed records</p>
              <h2>Dealer listings by country</h2>
            </div>
            <span className="unit-label">Record count</span>
          </div>
          <BarChart data={countryData} label="Dealer records by country" />
          <p className="chart-footnote">
            Countries without extracted dealer listings are omitted here and remain visible in the coverage matrix below.
          </p>
        </section>
      </div>

      <section className="panel map-panel">
        <div className="panel-heading">
          <div>
            <p className="eyebrow">Observed geography</p>
            <h2>Locations with valid source coordinates</h2>
          </div>
          <span className="unit-label">{locations.data.locations.length} mapped records</span>
        </div>
        {locations.data.locations.length > 0 ? (
          <DealerMap points={locations.data.locations} />
        ) : (
          <p className="empty-state">No records in this run have valid coordinates.</p>
        )}
        <div className="brand-legend">
          {companyNames.map((name) => (
            <span key={name}><i className={`brand-dot brand-${slug(name)}`} />{name}</span>
          ))}
        </div>
        <div className="record-type-legend">
          <span><i className="legend-circle" />Dealer listing</span>
          <span><i className="legend-diamond" />Company location</span>
        </div>
        <p className="chart-footnote">
          Points use only latitude/longitude published or returned by the source. Company locations may appear; each point’s record type is available in the data centre.
        </p>
      </section>

      <section className="company-locations-note">
        <div>
          <p className="eyebrow">Separate category</p>
          <h2>Company network locations</h2>
          <p>These records describe company-owned or company-network locations and are not included in dealer listing counts.</p>
        </div>
        <ul>
          {data.company_location_breakdown.map((item) => (
            <li key={`${item.company_source}-${item.country}-${item.business_type}`}>
              <strong>{item.record_count}</strong>
              <span>{item.company_source} · {item.country} · {humanize(item.business_type)}</span>
            </li>
          ))}
          {data.company_location_breakdown.length === 0 && <li>No company locations in this run.</li>}
        </ul>
      </section>

      <section className="panel coverage-panel">
        <div className="panel-heading">
          <div>
            <p className="eyebrow">Research scope</p>
            <h2>Coverage across {pairs.length} combinations</h2>
          </div>
          <Link to="/data#coverage">View all evidence</Link>
        </div>
        <CoverageMatrix pairs={pairs} />
        <div className="coverage-summary">
          {Object.entries(statusCounts).map(([status, count]) => (
            <div key={status}>
              <strong>{count}</strong>
              <span>{statusLabel(status)}</span>
            </div>
          ))}
        </div>
      </section>

      <section className="panel completeness-panel">
        <div className="panel-heading">
          <div>
            <p className="eyebrow">Record completeness</p>
            <h2>Fields present in this run</h2>
          </div>
          <span className="unit-label">Of {data.completeness.record_count} clean records</span>
        </div>
        <div className="completeness-grid">
          <Completeness label="Name" missing={data.completeness.missing_name_count} total={data.completeness.record_count} />
          <Completeness label="Address" missing={data.completeness.missing_address_count} total={data.completeness.record_count} />
          <Completeness label="Phone number" missing={data.completeness.missing_phone_count} total={data.completeness.record_count} />
          <Completeness label="Email address" missing={data.completeness.missing_email_count} total={data.completeness.record_count} />
          <Completeness label="Coordinate pair" missing={data.completeness.missing_coordinate_count} total={data.completeness.record_count} />
          <Completeness label="Source URL" missing={data.completeness.missing_source_url_count} total={data.completeness.record_count} />
        </div>
        <p className="chart-footnote">
          Presence is not verification. Address text is present on all current records, but semantic address completeness has not been independently assessed.
          {data.completeness.invalid_coordinate_count} invalid coordinate pairs; automated quality issues recorded: {data.quality_issue_count}.
        </p>
      </section>
    </>
  );
}

function Metric({ label, value, note }: { label: string; value: number; note: string }) {
  return (
    <div className="metric">
      <span className="metric-label">{label}</span>
      <strong>{value.toLocaleString()}</strong>
      <span className="metric-note">{note}</span>
    </div>
  );
}

function Completeness({ label, missing, total }: { label: string; missing: number; total: number }) {
  const present = total - missing;
  const percent = total ? (present / total) * 100 : 0;
  return (
    <div className="completeness-item">
      <div><span>{label}</span><strong>{present} / {total}</strong></div>
      <div className="progress-track" role="img" aria-label={`${label}: ${present} of ${total} present`}>
        <span style={{ width: `${percent}%` }} />
      </div>
      <small>{missing} missing</small>
    </div>
  );
}

function slug(value: string) {
  return value.toLowerCase().replaceAll(/[^a-z0-9]+/g, "-").replace(/-$/, "");
}

function StoriesPage({ runId }: { runId: number }) {
  const overview = useResource(() => getOverview(runId), [runId]);
  const coverage = useResource(() => getCoverage(runId), [runId]);
  const [active, setActive] = useState("bosch-hilti");

  useEffect(() => {
    const scroller = scrollama();
    scroller
      .setup({ step: ".story-step", offset: 0.58 })
      .onStepEnter(({ element }) => {
        setActive((element as HTMLElement).id);
      });
    return () => scroller.destroy();
  }, [runId]);

  if (overview.loading || coverage.loading) return <Loading />;
  if (overview.error) return <ErrorMessage message={overview.error} />;
  if (coverage.error) return <ErrorMessage message={coverage.error} />;
  if (!overview.data || !coverage.data) return null;
  const data = overview.data;
  const pairs = coverage.data.pairs;
  const storyDefinitions = [
    { id: "bosch-hilti", competitor: "Hilti", title: "Bosch Professional vs Hilti" },
    { id: "bosch-makita", competitor: "Makita", title: "Bosch Professional vs Makita" },
    { id: "bosch-milwaukee", competitor: "Milwaukee Tool", title: "Bosch Professional vs Milwaukee Tool" },
  ];

  return (
    <>
      <PageIntro
        eyebrow="Competitive comparison · Scroll-led"
        title="Compare the evidence, not the gaps"
        description="Three separate comparisons use only records and source findings in the selected extraction run. Missing listings are described as unknown, never as proof of an absent dealer network."
      />
      <div className="story-disclosure">
        Run {runId} includes {data.dealer_record_count} dealer records and {data.company_location_count} company-location records.
        Source scope differs by country and brand; raw counts are not market-share estimates.
      </div>
      <div className="story-layout">
        <aside className="story-rail" aria-label="Story sections">
          <p className="eyebrow">In this story</p>
          {storyDefinitions.map((story, index) => (
            <a key={story.id} className={active === story.id ? "active" : ""} href={`#${story.id}`}>
              <span>0{index + 1}</span>{story.competitor}
            </a>
          ))}
        </aside>
        <div className="story-main">
          {storyDefinitions.map((story) => {
            const boschCount = data.dealer_records_by_company["Bosch Professional"] ?? null;
            const competitorCount = data.dealer_records_by_company[story.competitor] ?? null;
            const boschCountries = pairs
              .filter((pair) => pair.company_source === "Bosch Professional" && pair.dealer_count > 0)
              .map((pair) => pair.country);
            const competitorPairs = pairs.filter(
              (pair) => pair.company_source === story.competitor && pair.dealer_count > 0,
            );
            const content = storyCopy(story.competitor, boschCountries, competitorPairs);
            return (
              <section
                key={story.id}
                id={story.id}
                className={`story-step ${active === story.id ? "story-active" : ""}`}
                data-step={story.id}
              >
                <p className="eyebrow">{content.kicker}</p>
                <h2>{story.title}</h2>
                <p className="story-lede">{content.lede}</p>
                <div className="story-chart panel">
                  <BarChart
                    label="Observed dealer records; source scope differs"
                    data={[
                      { label: "Bosch Professional", value: boschCount, note: "Not extracted" },
                      { label: story.competitor, value: competitorCount, note: "No dealer records extracted" },
                    ]}
                  />
                  <p className="chart-footnote">
                    These are records returned by known sources in this run; absent records are unknown, not a network total of zero.
                  </p>
                </div>
                <div className="story-evidence">
                  <div>
                    <span className="evidence-label">Bosch evidence</span>
                    <strong>{boschCountries.length ? `${boschCountries.length} source markets` : "No dealer listings extracted"}</strong>
                    <p>{content.bosch}</p>
                  </div>
                  <div>
                    <span className="evidence-label">{story.competitor} evidence</span>
                    <strong>{competitorPairs.length ? `${competitorPairs.length} source markets` : "No dealer listings extracted"}</strong>
                    <p>{content.competitor}</p>
                  </div>
                </div>
                <p className="story-caveat">{content.caveat}</p>
              </section>
            );
          })}
        </div>
      </div>
    </>
  );
}

function storyCopy(
  competitor: string,
  boschCountries: string[],
  competitorPairs: CoveragePair[],
) {
  if (competitor === "Hilti") {
    return {
      kicker: "Comparison 01 · Source availability",
      lede: "The current evidence base has Bosch listings from three markets. Hilti country sites were reviewed at homepage level, but no independent dealer listings were verified or extracted.",
      bosch: "Australia is a Sydney-radius locator sample; Singapore and Hong Kong are visible official dealer tables. The market-level counts do not represent a complete Bosch network.",
      competitor: "No Hilti dealer records were extracted in this run. This reflects the research performed, not a finding that Hilti has no dealers.",
      caveat: "A numerical dealer-network comparison is unsupported. Hilti’s subpages and physical-location ownership were not established by the homepage review.",
    };
  }
  if (competitor === "Makita") {
    const markets = competitorPairs.map((pair) => pair.country).join(", ");
    return {
      kicker: "Comparison 02 · Uneven directory scope",
      lede: "Both brands have dealer records, but their sources cover different geographies and have different completeness signals.",
      bosch: `${boschCountries.join(", ")} are represented. Bosch Australia contains a 50 km Sydney sample; Singapore and Hong Kong are visible table listings.`,
      competitor: `${markets || "No dealer source markets"} are represented. South Korea’s 320 entries cover all 27 public directory pages; Singapore contributes 45 dealer cards. Six company locations are excluded from the dealer total.`,
      caveat: "The observed counts (Bosch 215; Makita 365 dealer records) must not be interpreted as national totals or market-share comparisons. Country mix, source scope, and directory coverage are not equivalent.",
    };
  }
  return {
    kicker: "Comparison 03 · Coverage gap",
    lede: "Bosch records are available from three source markets in this run. Milwaukee Tool has no extracted dealer listings in the saved dataset.",
    bosch: "The available 215 records combine a partial Sydney locator sample and table listings from Singapore and Hong Kong.",
    competitor: "No Milwaukee dealer records were extracted. The regional site was only partly accessible and the service-centre destination returned 403 or timed out in ordinary browsing.",
    caveat: "The data cannot support a dealer-count comparison. Milwaukee coverage is unknown; no blocked source was bypassed and no zero-dealer claim is made.",
  };
}

function DataPage({ runId }: { runId: number }) {
  const [filters, setFilters] = useState<RecordFilters>({ page: 1 });
  const [selected, setSelected] = useState<DealerRecord | null>(null);
  const [showDictionary, setShowDictionary] = useState(false);
  const [showQuality, setShowQuality] = useState(false);
  const [debouncedSearch, setDebouncedSearch] = useState("");

  useEffect(() => {
    const timer = window.setTimeout(() => setDebouncedSearch(filters.search ?? ""), 250);
    return () => window.clearTimeout(timer);
  }, [filters.search]);

  const activeFilters = useMemo(
    () => ({ ...filters, search: debouncedSearch, page: filters.page ?? 1 }),
    [filters, debouncedSearch],
  );
  const records = useResource(
    () => getRecords(runId, activeFilters),
    [runId, activeFilters.company, activeFilters.country, activeFilters.business_type, activeFilters.search, activeFilters.page],
  );
  const quality = useResource(() => getQuality(runId), [runId]);
  const dictionary = useResource(() => getDataDictionary(), []);

  if (records.loading && !records.data) return <Loading />;
  if (records.error) return <ErrorMessage message={records.error} />;
  if (!records.data) return null;
  const result = records.data;
  const downloadFilters: RecordFilters = {
    company: filters.company,
    country: filters.country,
    business_type: filters.business_type,
    search: filters.search?.trim() || undefined,
  };
  const hasActiveFilters = Boolean(
    downloadFilters.company ||
      downloadFilters.country ||
      downloadFilters.business_type ||
      downloadFilters.search,
  );
  const from = result.total ? (result.page - 1) * result.page_size + 1 : 0;
  const to = Math.min(result.page * result.page_size, result.total);

  return (
    <>
      <PageIntro
        eyebrow={`Data centre · Run ${runId}`}
        title="Explore the underlying records"
        description="Search and filter the cleaned records while retaining source links, record type, and extraction metadata. Missing source fields remain blank."
        aside={<span className="date-stamp">Latest completed data · Run {runId}</span>}
      />
      <section className="panel filters-panel">
        <div className="filter-grid">
          <label>
            <span>Search records</span>
            <input
              type="search"
              placeholder="Name, address, phone, email"
              value={filters.search ?? ""}
              onChange={(event) => setFilters({ ...filters, search: event.target.value, page: 1 })}
            />
          </label>
          <label>
            <span>Company</span>
            <select value={filters.company ?? ""} onChange={(event) => setFilters({ ...filters, company: event.target.value, page: 1 })}>
              <option value="">All companies</option>
              {result.filter_options.companies.map((name) => <option key={name}>{name}</option>)}
            </select>
          </label>
          <label>
            <span>Country</span>
            <select value={filters.country ?? ""} onChange={(event) => setFilters({ ...filters, country: event.target.value, page: 1 })}>
              <option value="">All countries</option>
              {result.filter_options.countries.map((name) => <option key={name}>{name}</option>)}
            </select>
          </label>
          <label>
            <span>Record type</span>
            <select value={filters.business_type ?? ""} onChange={(event) => setFilters({ ...filters, business_type: event.target.value, page: 1 })}>
              <option value="">All record types</option>
              {result.filter_options.business_types.map((name) => <option key={name} value={name}>{humanize(name)}</option>)}
            </select>
          </label>
        </div>
        <div className="filter-summary">
          <span>{result.total.toLocaleString()} matching records · showing {from}–{to}</span>
          <div>
            <button type="button" className="text-button" onClick={() => setShowQuality(!showQuality)}>Data quality</button>
            <button type="button" className="text-button" onClick={() => setShowDictionary(!showDictionary)}>Data dictionary</button>
          </div>
        </div>
        {showQuality && <QualityPanel resource={quality} />}
        {showDictionary && <DictionaryPanel resource={dictionary} />}
      </section>

      <section className="panel download-section" aria-label="Download Data">
        <div className="panel-heading">
          <div>
            <p className="eyebrow">Export dataset</p>
            <h2>Download Data</h2>
          </div>
          <span className="unit-label">Includes contact, coordinate, source URL, and tracking fields</span>
        </div>
        <div className="download-options">
          <div className="download-card">
            <h3>Filtered selection</h3>
            <p>
              {hasActiveFilters
                ? `Exports the ${result.total.toLocaleString()} matching records for your active search and filter selections.`
                : `No filters active — exports all ${result.total.toLocaleString()} cleaned records in Run ${runId}.`}
            </p>
            <div className="download-group">
              <a className="button button-primary" href={downloadUrl("csv", runId, downloadFilters)} download>
                Download filtered CSV
              </a>
              <a className="button button-primary" href={downloadUrl("xlsx", runId, downloadFilters)} download>
                Download filtered Excel (.xlsx)
              </a>
            </div>
          </div>
          <div className="download-card">
            <h3>Complete cleaned dataset</h3>
            <p>
              Exports every cleaned record from Run {runId} regardless of active filters, keeping missing source fields blank.
            </p>
            <div className="download-group">
              <a className="button button-secondary" href={downloadUrl("csv", runId)} download>
                Download complete CSV
              </a>
              <a className="button button-secondary" href={downloadUrl("xlsx", runId)} download>
                Download complete Excel (.xlsx)
              </a>
              <a className="button button-secondary" href={databaseDownloadUrl()} download>
                Download SQLite
              </a>
            </div>
          </div>
        </div>
      </section>

      <section className="panel records-panel">
        <div className="table-scroll">
          <table>
            <thead>
              <tr>
                <th scope="col">Dealer / location</th>
                <th scope="col">Company</th>
                <th scope="col">Country</th>
                <th scope="col">Record type</th>
                <th scope="col">Address</th>
                <th scope="col">Phone</th>
                <th scope="col">Source</th>
              </tr>
            </thead>
            <tbody>
              {result.records.map((record) => (
                <tr key={record.record_id}>
                  <td><button className="record-link" type="button" onClick={() => setSelected(record)}>{record.dealer_name ?? "Unnamed source record"}</button></td>
                  <td>{record.company_source}</td>
                  <td>{record.country}</td>
                  <td><span className={`type-badge ${record.business_type.startsWith("company_") ? "company-type" : ""}`}>{humanize(record.business_type)}</span></td>
                  <td className="address-cell">{record.address ?? "Not provided"}</td>
                  <td>{record.phone_number ?? "Not provided"}</td>
                  <td><a href={record.source_url} target="_blank" rel="noreferrer">Open source ↗</a></td>
                </tr>
              ))}
              {result.records.length === 0 && (
                <tr><td colSpan={7} className="empty-state">No records match these filters. This does not imply that no dealers exist in the market.</td></tr>
              )}
            </tbody>
          </table>
        </div>
        <div className="pagination">
          <button type="button" disabled={result.page <= 1} onClick={() => setFilters({ ...filters, page: result.page - 1 })}>Previous</button>
          <span>Page {result.page} of {Math.max(1, Math.ceil(result.total / result.page_size))}</span>
          <button type="button" disabled={to >= result.total} onClick={() => setFilters({ ...filters, page: result.page + 1 })}>Next</button>
        </div>
      </section>

      <section id="coverage" className="panel data-coverage">
        <div className="panel-heading">
          <div><p className="eyebrow">Coverage register</p><h2>Unknown is not zero</h2></div>
          <Link to="/methodology">How to read these statuses</Link>
        </div>
        <CoverageTable runId={runId} />
      </section>

      {selected && <RecordDialog record={selected} onClose={() => setSelected(null)} />}
    </>
  );
}

function CoverageTable({ runId }: { runId: number }) {
  const coverage = useResource(() => getCoverage(runId), [runId]);
  if (coverage.loading) return <Loading label="Loading coverage register…" />;
  if (coverage.error) return <ErrorMessage message={coverage.error} />;
  return (
    <div className="table-scroll">
      <table>
        <thead><tr><th>Company</th><th>Country</th><th>Status</th><th>Evidence / limitation</th><th>Source</th></tr></thead>
        <tbody>
          {coverage.data?.pairs.map((pair) => (
            <tr key={`${pair.company_source}-${pair.country}`}>
              <td>{pair.company_source}</td>
              <td>{pair.country}</td>
              <td><span className={`status-badge status-${pair.extraction_status}`}>{statusLabel(pair.extraction_status)}</span></td>
              <td>{pair.scope_note} {pair.limitation}</td>
              <td><a href={pair.source_url} target="_blank" rel="noreferrer">Source ↗</a></td>
            </tr>
          ))}
        </tbody>
      </table>
    </div>
  );
}

function QualityPanel({ resource }: { resource: ReturnType<typeof useResource<Quality>> }) {
  if (resource.loading) return <Loading label="Loading quality information…" />;
  if (resource.error) return <ErrorMessage message={resource.error} />;
  if (!resource.data) return null;
  const item = resource.data;
  return (
    <div className="inline-panel">
      <h3>Current-run quality checks</h3>
      <p>{item.duplicate_record_ids} duplicate record IDs · {item.issues.length} recorded quality issues · {item.missing_name_count} missing names · {item.missing_address_count} missing addresses · {item.invalid_coordinate_count} invalid coordinate pairs · {item.missing_source_url_count} missing source URLs.</p>
      <p>{item.address_validation}</p>
      <p>Missing values are retained as null; absent contact or coordinate fields were not imputed.</p>
      {item.issues.map((issue, index) => <p key={`${issue.issue_code}-${index}`}><strong>{issue.severity} · {issue.issue_code}</strong> {issue.details}</p>)}
    </div>
  );
}

function DictionaryPanel({ resource }: { resource: ReturnType<typeof useResource<{ fields: Array<{ field: string; meaning: string }> }>> }) {
  if (resource.loading) return <Loading label="Loading data dictionary…" />;
  if (resource.error) return <ErrorMessage message={resource.error} />;
  return (
    <div className="inline-panel">
      <h3>Data dictionary</h3>
      <dl className="dictionary-list">
        {resource.data?.fields.map((field) => <div key={field.field}><dt>{field.field}</dt><dd>{field.meaning}</dd></div>)}
      </dl>
    </div>
  );
}

function RecordDialog({ record, onClose }: { record: DealerRecord; onClose: () => void }) {
  useEffect(() => {
    function onKey(event: KeyboardEvent) {
      if (event.key === "Escape") onClose();
    }
    window.addEventListener("keydown", onKey);
    return () => window.removeEventListener("keydown", onKey);
  }, [onClose]);

  const fields: Array<[string, string | number | null]> = [
    ["Company", record.company_source],
    ["Country", record.country],
    ["Record type", humanize(record.business_type)],
    ["Address", record.address],
    ["Phone", record.phone_number],
    ["Email", record.email_address],
    ["Fax", record.fax_number],
    ["Website", record.website],
    ["Latitude", record.latitude],
    ["Longitude", record.longitude],
    ["Coordinates source", record.gps_source],
    ["Country as published", record.country_raw],
    ["Source record ID", record.source_record_id],
    ["Record status", record.record_status],
    ["Extraction date", record.extraction_date],
    ["Source notes", record.source_notes],
  ];
  return (
    <div className="dialog-backdrop" role="presentation" onMouseDown={(event) => { if (event.target === event.currentTarget) onClose(); }}>
      <section className="record-dialog" role="dialog" aria-modal="true" aria-labelledby="record-title">
        <div className="dialog-heading">
          <div><p className="eyebrow">Source record</p><h2 id="record-title">{record.dealer_name ?? "Unnamed source record"}</h2></div>
          <button type="button" className="close-button" onClick={onClose} aria-label="Close record details">×</button>
        </div>
        <dl className="record-detail-list">
          {fields.map(([label, value]) => <div key={label}><dt>{label}</dt><dd>{value ?? "Not provided"}</dd></div>)}
        </dl>
        <a className="button button-primary" href={record.source_url} target="_blank" rel="noreferrer">Open official source ↗</a>
      </section>
    </div>
  );
}

function humanize(value: string) {
  return value.replaceAll("_", " ").replace(/\b\w/g, (letter) => letter.toUpperCase());
}

function MethodologyPage({ runId }: { runId: number }) {
  const overview = useResource(() => getOverview(runId), [runId]);
  const coverage = useResource(() => getCoverage(runId), [runId]);
  if (overview.loading || coverage.loading) return <Loading />;
  if (overview.error) return <ErrorMessage message={overview.error} />;
  if (coverage.error) return <ErrorMessage message={coverage.error} />;
  if (!overview.data || !coverage.data) return null;

  const extractedPairs = coverage.data.pairs.filter(
    (pair) => pair.dealer_count > 0 || pair.company_location_count > 0,
  );
  const sourcePairs = coverage.data.pairs.filter((pair) => pair.dealer_count > 0);
  return (
    <>
      <PageIntro
        eyebrow="Methodology · Evidence notes"
        title="How to interpret this dataset"
        description="A transparent account of source scope, extraction methods, quality checks, and what the current evidence does—and does not—support."
      />
      <section className="method-lead panel">
        <span className="eyebrow">Run {runId} · {formatDate(overview.data.latest_extraction_date)}</span>
        <h2>{overview.data.record_count.toLocaleString()} clean records from a partial collection</h2>
        <p>
          The current run includes {overview.data.dealer_record_count.toLocaleString()} dealer listings and {overview.data.company_location_count} separately classified company locations. It does not represent a complete country-wide inventory.
        </p>
      </section>
      <div className="method-grid">
        <section className="panel method-section">
          <p className="eyebrow">01 · Sources</p>
          <h2>Official public listings</h2>
          <p>Records were collected from official company locator pages, tables, or public directories identified through normal public-site use. No authentication, CAPTCHA, bot check, or access restriction was bypassed.</p>
          <ul>
            <li>Bosch Professional Australia: a 50 km Sydney locator search; national completeness and pagination are unverified.</li>
            <li>Bosch Professional Singapore and Hong Kong: visible official dealer tables; no authoritative total was available.</li>
            <li>Makita Singapore: 45 dealer cards; a wholly owned distributor is kept as a separate company-location record.</li>
            <li>Makita South Korea: 320 unique entries across 27 public directory pages, matching that directory’s declared total.</li>
            <li>Makita Japan: five named company locations; these are not dealer listings.</li>
          </ul>
          <p>Source links are retained per record and in the coverage register.</p>
        </section>
        <section className="panel method-section">
          <p className="eyebrow">02 · Cleaning</p>
          <h2>Raw observations stay separate</h2>
          <p>The SQLite database stores raw source observations separately from normalized records, with source request metadata, extraction runs, per-country coverage, and quality issues.</p>
          <p>Original-language names and addresses are retained. Missing phone, email, and GPS values remain null. Coordinates are used only when supplied by the source; addresses are not geocoded.</p>
          <p>Company-operated stores, offices, plants, and owned distributors are not counted as independent dealer listings.</p>
        </section>
        <section className="panel method-section">
          <p className="eyebrow">03 · Validation</p>
          <h2>Checks applied to the current run</h2>
          <ul>
            <li>Unique record IDs, required names and addresses, source URLs, country scope, and coordinate ranges.</li>
            <li>South Korea pagination and source-declared total reconciled to 320 entries.</li>
            <li>{overview.data.quality_issue_count} quality issues are recorded for Run {runId}.</li>
            <li>Field presence is measured, but a present address is not proof of postal validity or completeness.</li>
          </ul>
          <Link to="/data">Inspect quality details in the data centre →</Link>
        </section>
        <section className="panel method-section">
          <p className="eyebrow">04 · Coverage</p>
          <h2>Unknown does not mean none</h2>
          <p>All {coverage.data.pairs.length} in-scope company-country combinations are shown. Statuses distinguish extracted listings, partial samples, company locations only, prior access limitations, and markets not extracted.</p>
          <p>No dealer record in a market is not a zero-dealer assertion. Coverage remains incomplete where no authoritative total or accessible directory was verified.</p>
          <Link to="/data#coverage">Review the complete 80-pair register →</Link>
        </section>
      </div>
      <section className="panel sources-panel">
        <div className="panel-heading">
          <div><p className="eyebrow">Source register</p><h2>Markets contributing records</h2></div>
          <span className="unit-label">{sourcePairs.length} dealer listing pairs</span>
        </div>
        <div className="source-list">
          {extractedPairs.map((pair) => (
            <article key={`${pair.company_source}-${pair.country}`}>
              <span>{pair.company_source} · {pair.country}</span>
              <p>{pair.scope_note}</p>
              <a href={pair.source_url} target="_blank" rel="noreferrer">{pair.source_url} ↗</a>
            </article>
          ))}
        </div>
      </section>
      <p className="security-note">This application requires no login. Anyone who obtains the deployed URL can access the data.</p>
    </>
  );
}

function NotFound() {
  return <section className="panel not-found"><p className="eyebrow">404</p><h1>Page not found</h1><Link to="/">Return to overview</Link></section>;
}

export default function App() {
  const [runId, setRunId] = useState<number | null>(null);
  const [error, setError] = useState<string | null>(null);
  const location = useLocation();

  useEffect(() => {
    getRuns()
      .then(({ runs: available }) => {
        setRunId(available[0]?.run_id ?? null);
      })
      .catch((reason: unknown) => {
        setError(reason instanceof Error ? reason.message : "The API could not be reached.");
      });
  }, []);

  useEffect(() => {
    window.scrollTo({ top: 0, behavior: "instant" });
  }, [location.pathname]);

  if (error) {
    return <main className="app-shell"><ErrorMessage message={error} /><p className="api-hint">Start the FastAPI service, then reload this page.</p></main>;
  }
  if (runId === null) return <main className="app-shell"><Loading label="Connecting to the dealer database…" /></main>;

  return (
    <div className="app-shell">
      <SiteHeader runId={runId} />
      <main className="main-content">
        <Routes>
          <Route path="/" element={<DealerComparisonPage runId={runId} />} />
          <Route path="/overview" element={<OverviewPage runId={runId} />} />
          <Route path="/stories" element={<StoriesPage runId={runId} />} />
          <Route path="/data" element={<DataPage runId={runId} />} />
          <Route path="/methodology" element={<MethodologyPage runId={runId} />} />
          <Route path="*" element={<NotFound />} />
        </Routes>
      </main>
      <SiteFooter />
    </div>
  );
}
