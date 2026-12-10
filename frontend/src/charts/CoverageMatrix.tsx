import { useEffect, useRef } from "react";
import * as d3 from "d3";
import type { CoveragePair } from "../types";

const statuses = {
  source_listing_extracted: { color: "#246c57", label: "Source listing extracted" },
  partial_locator_sample: { color: "#bd8a2e", label: "Partial locator sample" },
  company_locations_only: { color: "#536e88", label: "Company locations only" },
  prior_access_limitation: { color: "#a14b42", label: "Prior access limitation" },
  not_extracted: { color: "#c5ced5", label: "Not extracted" },
};

export function CoverageMatrix({ pairs }: { pairs: CoveragePair[] }) {
  const svgRef = useRef<SVGSVGElement>(null);

  useEffect(() => {
    if (!svgRef.current) return;
    const svg = d3.select(svgRef.current);
    svg.selectAll("*").remove();
    const companies = Array.from(new Set(pairs.map((item) => item.company_source)));
    const countries = Array.from(new Set(pairs.map((item) => item.country)));
    const left = 150;
    const top = 100;
    const width = Math.max(720, left + countries.length * 38 + 12);
    const height = top + companies.length * 44 + 12;
    const x = d3.scaleBand(countries, [left, width]).padding(0.12);
    const y = d3.scaleBand(companies, [top, height]).padding(0.25);
    const cellWidth = x.bandwidth();
    const cellHeight = y.bandwidth();
    svg.attr("viewBox", `0 0 ${width} ${height}`).attr("role", "img");
    svg.append("title").text("Research status for each company and country");
    svg
      .append("g")
      .selectAll("text")
      .data(countries)
      .join("text")
      .attr("class", "coverage-country")
      .attr("transform", (country) => `translate(${(x(country) ?? 0) + cellWidth / 2},${top - 8}) rotate(-48)`)
      .attr("text-anchor", "start")
      .text((country) => country);
    svg
      .append("g")
      .selectAll("text")
      .data(companies)
      .join("text")
      .attr("class", "coverage-company")
      .attr("x", left - 12)
      .attr("y", (company) => (y(company) ?? 0) + cellHeight / 2)
      .attr("text-anchor", "end")
      .attr("dominant-baseline", "middle")
      .text((company) => company);
    svg
      .append("g")
      .selectAll<SVGRectElement, CoveragePair>("rect")
      .data(pairs, (pair: CoveragePair) => `${pair.company_source}-${pair.country}`)
      .join("rect")
      .attr("x", (pair) => x(pair.country) ?? 0)
      .attr("y", (pair) => y(pair.company_source) ?? 0)
      .attr("width", cellWidth)
      .attr("height", cellHeight)
      .attr("rx", 2)
      .attr("fill", (pair) => statuses[pair.extraction_status as keyof typeof statuses]?.color ?? "#c5ced5")
      .append("title")
      .text((pair) => `${pair.company_source} · ${pair.country}: ${pair.matrix_status}. ${pair.scope_note}`);
  }, [pairs]);

  return (
    <div className="coverage-matrix-wrap">
      <svg ref={svgRef} className="coverage-matrix" aria-label="Research status matrix" />
      <ul className="coverage-legend" aria-label="Coverage status legend">
        {Object.entries(statuses).map(([key, item]) => (
          <li key={key}>
            <span style={{ backgroundColor: item.color }} />
            {item.label}
          </li>
        ))}
      </ul>
    </div>
  );
}
