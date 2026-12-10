import { useEffect, useRef } from "react";
import * as d3 from "d3";

export type BarDatum = {
  label: string;
  value: number | null;
  note?: string;
};

type Props = {
  data: BarDatum[];
  label?: string;
};

export function BarChart({ data, label = "Records" }: Props) {
  const svgRef = useRef<SVGSVGElement>(null);

  useEffect(() => {
    if (!svgRef.current) return;
    const svg = d3.select(svgRef.current);
    svg.selectAll("*").remove();
    const width = 620;
    const rowHeight = 42;
    const height = Math.max(54, data.length * rowHeight + 20);
    const margin = { top: 8, right: 56, bottom: 8, left: 152 };
    const plotWidth = width - margin.left - margin.right;
    const values = data.flatMap((item) => (item.value === null ? [] : [item.value]));
    const x = d3
      .scaleLinear()
      .domain([0, Math.max(1, d3.max(values) ?? 1)])
      .nice()
      .range([0, plotWidth]);
    const y = d3
      .scaleBand<string>()
      .domain(data.map((item) => item.label))
      .range([margin.top, height - margin.bottom])
      .padding(0.35);

    svg.attr("viewBox", `0 0 ${width} ${height}`).attr("role", "img");
    svg.append("title").text(`${label} by category`);
    const rows = svg
      .append("g")
      .attr("transform", `translate(${margin.left},0)`)
      .selectAll<SVGGElement, BarDatum>(".bar-row")
      .data(data)
      .join("g")
      .attr("class", "bar-row")
      .attr("transform", (item) => `translate(0,${y(item.label) ?? 0})`);

    rows
      .append("text")
      .attr("class", "chart-category")
      .attr("x", -12)
      .attr("y", (y.bandwidth() ?? rowHeight) / 2)
      .attr("text-anchor", "end")
      .attr("dominant-baseline", "middle")
      .text((item) => item.label);
    rows
      .filter((item) => item.value !== null)
      .append("rect")
      .attr("class", "chart-bar")
      .attr("height", Math.max(12, y.bandwidth()))
      .attr("width", (item) => x(item.value ?? 0))
      .attr("rx", 2);
    rows
      .append("text")
      .attr("class", (item) => (item.value === null ? "chart-unknown" : "chart-value"))
      .attr("x", (item) => (item.value === null ? 0 : x(item.value) + 8))
      .attr("y", (y.bandwidth() ?? rowHeight) / 2)
      .attr("dominant-baseline", "middle")
      .text((item) => (item.value === null ? item.note ?? "Not extracted" : item.value.toLocaleString()));
  }, [data, label]);

  return <svg ref={svgRef} className="bar-chart" aria-label={`${label} chart`} />;
}
