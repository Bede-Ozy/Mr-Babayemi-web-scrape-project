import { useEffect, useRef } from "react";
import * as d3 from "d3";
import { feature } from "topojson-client";
import type { FeatureCollection, Geometry } from "geojson";
import type { Topology } from "topojson-specification";
import worldData from "world-atlas/countries-110m.json";

type Point = {
  record_id: string;
  dealer_name: string | null;
  country: string;
  company_source: string;
  latitude: number | null;
  longitude: number | null;
  business_type: string;
  source_url: string;
};

const colors: Record<string, string> = {
  "Bosch Professional": "#1469a7",
  Hilti: "#a33b2f",
  Makita: "#257d67",
  "Milwaukee Tool": "#b17c13",
};

export function DealerMap({ points }: { points: Point[] }) {
  const svgRef = useRef<SVGSVGElement>(null);

  useEffect(() => {
    if (!svgRef.current) return;
    const svg = d3.select(svgRef.current);
    svg.selectAll("*").remove();
    const width = 920;
    const height = 390;
    const margin = { top: 20, right: 20, bottom: 20, left: 20 };
    const topology = worldData as unknown as Topology;
    const land = feature(
      topology,
      topology.objects.countries,
    ) as FeatureCollection<Geometry>;
    const projection = d3
      .geoNaturalEarth1()
      .fitSize([width - margin.left - margin.right, height - margin.top - margin.bottom], land);
    const path = d3.geoPath(projection);

    svg.attr("viewBox", `0 0 ${width} ${height}`).attr("role", "img");
    svg.append("title").text("Dealer and company locations with valid source coordinates");
    svg
      .append("g")
      .attr("transform", `translate(${margin.left},${margin.top})`)
      .selectAll("path")
      .data(land.features)
      .join("path")
      .attr("d", path)
      .attr("class", "map-land");
    svg
      .append("path")
      .datum(d3.geoGraticule10())
      .attr("transform", `translate(${margin.left},${margin.top})`)
      .attr("d", path)
      .attr("class", "map-graticule");

    const valid = points.filter(
      (point): point is Point & { latitude: number; longitude: number } =>
        point.latitude !== null &&
        point.longitude !== null &&
        point.latitude >= -90 &&
        point.latitude <= 90 &&
        point.longitude >= -180 &&
        point.longitude <= 180,
    );
    const positioned = valid.flatMap((point) => {
      const xy = projection([point.longitude, point.latitude]);
      return xy ? [{ ...point, x: xy[0] + margin.left, y: xy[1] + margin.top }] : [];
    });

    svg
      .append("g")
      .selectAll<SVGPathElement, (typeof positioned)[number]>("path")
      .data(positioned, (point: (typeof positioned)[number]) => point.record_id)
      .join("path")
      .attr("d", d3.symbol()
        .type((point) => point.business_type.startsWith("company_") ? d3.symbolDiamond : d3.symbolCircle)
        .size(32))
      .attr("transform", (point) => `translate(${point.x},${point.y})`)
      .attr("fill", (point) => colors[point.company_source] ?? "#586979")
      .attr("fill-opacity", 0.8)
      .attr("stroke", "#fff")
      .attr("stroke-width", 0.8)
      .append("title")
      .text((point) => `${point.dealer_name ?? "Unnamed location"} · ${point.company_source} · ${point.country}`);
  }, [points]);

  return <svg ref={svgRef} className="dealer-map" aria-label="Map of records with valid source coordinates" />;
}
