import { useEffect, useMemo, useRef, useState } from 'react';
import type { PlotlyStatic } from 'plotly.js-dist-min';

interface ObservedPoint {
  frequency: number;
  current: number;
  value: number;
}

interface PlotlySurfaceProps {
  title: string;
  frequencies: number[];
  currents: number[];
  values: number[][];
  zLabel: string;
  colorScale: 'teal' | 'blue';
  observed?: ObservedPoint[];
}

const colorScales = {
  teal: [
    [0, '#082f2d'],
    [0.5, '#0f766e'],
    [1, '#5eead4'],
  ],
  blue: [
    [0, '#172554'],
    [0.5, '#2563eb'],
    [1, '#93c5fd'],
  ],
};

export function PlotlySurface({
  title,
  frequencies,
  currents,
  values,
  zLabel,
  colorScale,
  observed = [],
}: PlotlySurfaceProps) {
  const hostRef = useRef<HTMLDivElement | null>(null);
  const [error, setError] = useState<string | null>(null);
  const traces = useMemo<Array<Record<string, unknown>>>(() => {
    const surface: Record<string, unknown> = {
      type: 'surface',
      x: currents,
      y: frequencies,
      z: values,
      colorscale: colorScales[colorScale],
      colorbar: {
        title: { text: zLabel, font: { color: '#cbd5e1' } },
        tickfont: { color: '#94a3b8' },
        outlinecolor: '#334155',
      },
      contours: {
        z: { show: true, usecolormap: true, highlightcolor: '#f8fafc', project: { z: true } },
      },
      opacity: 0.94,
      name: 'surrogate surface',
    };
    if (!observed.length) return [surface];
    return [
      surface,
      {
        type: 'scatter3d',
        mode: 'markers',
        x: observed.map((point) => point.current),
        y: observed.map((point) => point.frequency),
        z: observed.map((point) => point.value),
        marker: { size: 4.5, color: '#f8fafc', line: { color: '#0f172a', width: 1 } },
        name: 'observed grid cells',
        hovertemplate:
          'current %{x:.2f} mA<br>frequency %{y:.2f} Hz<br>response %{z:.2f}<extra>observed</extra>',
      },
    ];
  }, [colorScale, currents, frequencies, observed, values, zLabel]);

  useEffect(() => {
    const host = hostRef.current;
    if (!host) return;
    let cancelled = false;
    let plotly: PlotlyStatic | null = null;
    setError(null);
    void import('plotly.js-dist-min')
      .then((module) => {
        plotly = module.default;
        if (cancelled) return undefined;
        return plotly
          .react(
            host,
            traces,
            {
              title: { text: title, font: { color: '#e2e8f0', size: 15 } },
              paper_bgcolor: '#020617',
              plot_bgcolor: '#020617',
              margin: { l: 0, r: 0, t: 44, b: 0 },
              scene: {
                xaxis: {
                  title: { text: 'current (mA)' },
                  color: '#94a3b8',
                  gridcolor: '#1e293b',
                  backgroundcolor: '#020617',
                },
                yaxis: {
                  title: { text: 'frequency (Hz)' },
                  color: '#94a3b8',
                  gridcolor: '#1e293b',
                  backgroundcolor: '#020617',
                },
                zaxis: {
                  title: { text: zLabel },
                  color: '#94a3b8',
                  gridcolor: '#1e293b',
                  backgroundcolor: '#020617',
                },
                camera: { eye: { x: 1.55, y: 1.55, z: 1.05 } },
              },
              showlegend: true,
              legend: { font: { color: '#cbd5e1' }, orientation: 'h', y: -0.05 },
            },
            { responsive: true, displaylogo: false, scrollZoom: true },
          )
          .catch((cause: unknown) => {
            if (!cancelled) {
              setError(cause instanceof Error ? cause.message : '3D renderer failed');
            }
          });
      })
      .catch((cause: unknown) => {
        if (!cancelled) {
          setError(cause instanceof Error ? cause.message : '3D renderer failed');
        }
      });
    return () => {
      cancelled = true;
      plotly?.purge(host);
    };
  }, [title, traces, zLabel]);

  return (
    <section className="scientific-panel rounded-xl p-4">
      <div className="mb-2 flex flex-wrap items-center justify-between gap-3">
        <div>
          <h3 className="font-medium text-slate-100">{title}</h3>
          <p className="mt-1 font-mono text-[0.68rem] text-slate-500">
            rotate by dragging · scroll to zoom · white markers are observed cells
          </p>
        </div>
        <span className="rounded-full border border-blue-300/30 px-3 py-1 font-mono text-xs text-blue-200">
          surrogate model visualization
        </span>
      </div>
      <div ref={hostRef} className="h-[34rem] min-h-[26rem] w-full rounded bg-slate-950/70" />
      {error ? (
        <div className="mt-3 rounded border border-amber-300/20 bg-amber-300/10 p-3 text-sm text-amber-100">
          3D surface unavailable: {error}
        </div>
      ) : null}
    </section>
  );
}
