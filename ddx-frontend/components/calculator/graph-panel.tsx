"use client";

import dynamic from "next/dynamic";
import { useMemo } from "react";
import type { Data, Layout } from "plotly.js";

import {
  buildSeries,
  buildTangent,
  getYRange,
  parseInterval,
  parsePoint,
  type ParsedPoint,
} from "@/lib/graph";
import type { AnalysisResult } from "@/lib/math-api";

const Plot = dynamic(() => import("@/components/calculator/plot"), {
  ssr: false,
});

type GraphPanelProps = {
  expression: string;
  variable: string;
  interval: string;
  analysis?: AnalysisResult;
  selectedOperation?: string;
  tangentPoint?: string;
  /** Resultado do último cálculo, só quando corresponde à entrada atual. */
  computedResult?: string;
};

const RESULT_NAMES: Record<string, string> = {
  Derivada: "Derivada",
  Integral: "Antiderivada (C = 0)",
};

function parsePoints(points: string[] | undefined): ParsedPoint[] {
  return (points ?? [])
    .map(parsePoint)
    .filter((point): point is ParsedPoint => point !== null);
}

function extremaTrace(
  points: ParsedPoint[],
  name: string,
  text: string,
  color: string,
  textposition: "top center" | "bottom center"
): Data {
  return {
    x: points.map((p) => p.x),
    y: points.map((p) => p.y),
    type: "scatter",
    mode: "text+markers",
    name,
    text: points.map(() => text),
    textposition,
    marker: { color, size: 10, line: { color: "#ffffff", width: 1 } },
  };
}

export function GraphPanel({
  expression,
  variable,
  interval,
  analysis,
  selectedOperation = "",
  tangentPoint = "",
  computedResult = "",
}: GraphPanelProps) {
  const source = expression.trim();
  const [minX, maxX] = parseInterval(interval);

  const series = useMemo(
    () => buildSeries(source, variable, [minX, maxX]),
    [source, variable, minX, maxX]
  );

  const resultName = RESULT_NAMES[selectedOperation];
  const resultSeries = useMemo(() => {
    if (!resultName || !computedResult) return null;
    const built = buildSeries(computedResult.replace(/ \+ C$/, ""), variable, [
      minX,
      maxX,
    ]);
    return built.parseError ? null : built;
  }, [resultName, computedResult, variable, minX, maxX]);

  const tangent = useMemo(() => {
    if (!["Derivada", "Reta Tangente"].includes(selectedOperation)) return null;
    return buildTangent(source, variable, tangentPoint, [minX, maxX]);
  }, [source, variable, tangentPoint, selectedOperation, minX, maxX]);

  const plotData = useMemo<Data[]>(() => {
    const hovertemplate = `${variable}=%{x:.3f}<br>y=%{y:.3f}<extra></extra>`;
    const traces: Data[] = [
      {
        x: series.x,
        y: series.y,
        type: "scatter",
        mode: "lines",
        line: { color: "#2f8fe8", width: 3 },
        name: source,
        hovertemplate,
      },
    ];

    if (resultSeries) {
      traces.push({
        x: resultSeries.x,
        y: resultSeries.y,
        type: "scatter",
        mode: "lines",
        line: { color: "#a1a1aa", width: 2, dash: "dot" },
        name: resultName,
        hovertemplate,
      });
    }

    const maxima = parsePoints(analysis?.local_maxima);
    const minima = parsePoints(analysis?.local_minima);
    if (maxima.length > 0) {
      traces.push(extremaTrace(maxima, "Máximos", "Máx.", "#a855f7", "top center"));
    }
    if (minima.length > 0) {
      traces.push(extremaTrace(minima, "Mínimos", "Mín.", "#22c55e", "bottom center"));
    }

    if (tangent) {
      traces.push({
        x: tangent.lineX,
        y: tangent.lineY,
        type: "scatter",
        mode: "lines",
        name: "Reta tangente",
        line: { color: "#f59e0b", width: 2, dash: "dash" },
        hovertemplate: "Tangente<extra></extra>",
      });
      traces.push({
        x: [tangent.x],
        y: [tangent.y],
        type: "scatter",
        mode: "text+markers",
        name: "Ponto de tangência",
        text: ["T"],
        textposition: "top right",
        marker: { color: "#f59e0b", size: 10, line: { color: "#ffffff", width: 1 } },
        hovertemplate: `${variable}=%{x:.3f}<br>y=%{y:.3f}<br>inclinação=${tangent.slope.toFixed(3)}<extra></extra>`,
      });
    }

    return traces;
  }, [series, resultSeries, resultName, analysis, source, variable, tangent]);

  const yRange = useMemo(
    () => getYRange([...series.y, ...(tangent?.lineY ?? [])]),
    [series.y, tangent]
  );

  const layout: Partial<Layout> = {
    autosize: true,
    paper_bgcolor: "rgba(0,0,0,0)",
    plot_bgcolor: "rgba(0,0,0,0)",
    font: { color: "#d4d4d8" },
    margin: { l: 40, r: 20, t: 20, b: 40 },
    xaxis: {
      range: [minX, maxX],
      gridcolor: "rgba(255,255,255,0.08)",
      zerolinecolor: "rgba(255,255,255,0.16)",
    },
    yaxis: {
      range: yRange,
      gridcolor: "rgba(255,255,255,0.08)",
      zerolinecolor: "rgba(255,255,255,0.16)",
    },
    showlegend: true,
    legend: {
      orientation: "h",
      y: 1.08,
      x: 0,
      font: { color: "#d4d4d8" },
    },
  };

  return (
    <div className="glass rounded-[28px] p-6">
      <div className="mb-5 flex flex-col gap-3 md:flex-row md:items-end md:justify-between">
        <div>
          <div className="text-sm uppercase tracking-[0.2em] text-zinc-500">
            Visualização
          </div>
          <h2 className="mt-3 text-2xl font-semibold text-white">
            Gráfico interativo
          </h2>
        </div>

        <div className="rounded-full border border-white/8 bg-white/[0.03] px-4 py-2 text-xs text-zinc-400">
          Intervalo: [{minX}, {maxX}]
        </div>
      </div>

      <div className="overflow-hidden rounded-2xl border border-white/8 bg-black/30">
        {series.parseError ? (
          <div className="flex h-[380px] items-center justify-center px-6 text-center">
            <div>
              <div className="text-sm uppercase tracking-[0.2em] text-yellow-400">
                Sem gráfico
              </div>
              <p className="mt-3 text-sm text-zinc-300">{series.parseError}</p>
            </div>
          </div>
        ) : (
          <Plot
            data={plotData}
            layout={layout}
            config={{
              responsive: true,
              displaylogo: false,
            }}
            style={{ width: "100%", height: "380px" }}
            useResizeHandler
          />
        )}
      </div>
    </div>
  );
}
