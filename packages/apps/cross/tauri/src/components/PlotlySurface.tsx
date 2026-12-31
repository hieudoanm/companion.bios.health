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
  observed?: ObservedPoint[];
}

const monochromeScale = [
  [0, '#09090b'],
  [0.5, '#52525b'],
  [1, '#f4f4f5'],
];

export function PlotlySurface({
  title,
  frequencies,
  currents,
  values,
  zLabel,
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
      colorscale: monochromeScale,
      colorbar: {
        title: { text: zLabel, font: { color: '#e4e4e7' } },
        tickfont: { color: '#a1a1aa' },
        outlinecolor: '#3f3f46',
      },
      contours: {
        z: { show: true, usecolormap: true, highlightcolor: '#ffffff', project: { z: true } },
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
        marker: { size: 4.5, color: '#ffffff', line: { color: '#000000', width: 1 } },
        name: 'observed grid cells',
        hovertemplate:
          'current %{x:.2f} mA<br>frequency %{y:.2f} Hz<br>response %{z:.2f}<extra>observed</extra>',
      },
    ];
  }, [currents, frequencies, observed, values, zLabel]);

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
              title: { text: title, font: { color: '#f4f4f5', size: 15 } },
              paper_bgcolor: '#000000',
              plot_bgcolor: '#000000',
              margin: { l: 0, r: 0, t: 44, b: 0 },
              scene: {
                xaxis: {
                  title: { text: 'current (mA)' },
                  color: '#a1a1aa',
                  gridcolor: '#27272a',
                  backgroundcolor: '#000000',
                },
                yaxis: {
                  title: { text: 'frequency (Hz)' },
                  color: '#a1a1aa',
                  gridcolor: '#27272a',
                  backgroundcolor: '#000000',
                },
                zaxis: {
                  title: { text: zLabel },
                  color: '#a1a1aa',
                  gridcolor: '#27272a',
                  backgroundcolor: '#000000',
                },
                camera: { eye: { x: 1.55, y: 1.55, z: 1.05 } },
              },
              showlegend: true,
              legend: { font: { color: '#e4e4e7' }, orientation: 'h', y: -0.05 },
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
    <section className="scientific-panel min-w-0 rounded-xl p-4">
      <div className="mb-2 flex flex-wrap items-center justify-between gap-3">
        <div>
          <h3 className="font-medium text-zinc-100">{title}</h3>
          <p className="mt-1 font-mono text-[0.68rem] text-zinc-500">
            rotate by dragging · scroll to zoom · white markers are observed cells
          </p>
        </div>
        <span className="rounded-full border border-zinc-300/30 px-3 py-1 font-mono text-xs text-zinc-200">
          surrogate model visualization
        </span>
      </div>
      <div ref={hostRef} className="h-[34rem] min-h-[26rem] w-full rounded bg-zinc-950/70" />
      {error ? (
        <div className="border-warning/20 bg-warning/10 text-warning mt-3 rounded border p-3 text-sm">
          3D surface unavailable: {error}
        </div>
      ) : null}
    </section>
  );
}
