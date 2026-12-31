import { useEffect, useMemo, useRef, useState } from 'react';
import uPlot from 'uplot';

interface SignalTraceProps {
  title: string;
  time: number[];
  values: number[];
  color: string;
  unit: string;
  dash?: number[];
  stimulationOnsetS?: number;
  syncKey?: string;
  rPeakTimesS?: number[];
}

function extent(values: number[]): { minimum: number; maximum: number } {
  let minimum = Infinity;
  let maximum = -Infinity;
  for (const value of values) {
    if (value < minimum) minimum = value;
    if (value > maximum) maximum = value;
  }
  if (!Number.isFinite(minimum) || !Number.isFinite(maximum)) return { minimum: 0, maximum: 1 };
  if (minimum === maximum) return { minimum: minimum - 1, maximum: maximum + 1 };
  return { minimum, maximum };
}

function canvasSupportError(): string | null {
  if (typeof document === 'undefined') return 'Canvas rendering is unavailable';
  try {
    const probe = document.createElement('canvas').getContext('2d');
    return probe ? null : 'Canvas 2D rendering is unavailable';
  } catch {
    return 'Canvas 2D rendering is unavailable';
  }
}

export function SignalTrace({
  title,
  time,
  values,
  color,
  unit,
  dash,
  stimulationOnsetS,
  syncKey,
  rPeakTimesS = [],
}: SignalTraceProps) {
  const hostRef = useRef<HTMLDivElement | null>(null);
  const chartRef = useRef<uPlot | null>(null);
  const [width, setWidth] = useState(820);
  const [renderError, setRenderError] = useState<string | null>(() => canvasSupportError());
  const height = 210;
  const stats = useMemo(() => extent(values), [values]);
  const fallbackPoints = useMemo(() => {
    if (time.length < 2 || time.length !== values.length) return '';
    const stride = Math.max(1, Math.ceil(time.length / 320));
    const widthPixels = 760;
    const heightPixels = 140;
    const points: string[] = [];
    for (let index = 0; index < time.length; index += stride) {
      const x =
        ((time[index] - time[0]) / Math.max(time[time.length - 1] - time[0], 1e-9)) * widthPixels;
      const y =
        heightPixels -
        ((values[index] - stats.minimum) / Math.max(stats.maximum - stats.minimum, 1e-9)) *
          heightPixels;
      points.push(`${x.toFixed(1)},${y.toFixed(1)}`);
    }
    return points.join(' ');
  }, [stats.maximum, stats.minimum, time, values]);

  useEffect(() => {
    const host = hostRef.current;
    if (!host || typeof ResizeObserver === 'undefined') return;
    const observer = new ResizeObserver((entries) => {
      const nextWidth = Math.floor(entries[0]?.contentRect.width ?? 0);
      if (nextWidth > 240) setWidth(nextWidth);
    });
    observer.observe(host);
    return () => observer.disconnect();
  }, []);

  useEffect(() => {
    const host = hostRef.current;
    if (!host || renderError || time.length < 2 || time.length !== values.length) return;
    let chart: uPlot | null = null;
    chartRef.current = null;
    setRenderError(null);
    try {
      const data: uPlot.AlignedData = [time, values];
      chart = new uPlot(
        {
          width,
          height,
          legend: { show: false },
          scales: { x: { time: false } },
          cursor: {
            drag: { x: true, y: false },
            sync: syncKey
              ? {
                  key: syncKey,
                  scales: ['x', null],
                }
              : undefined,
          },
          axes: [
            {
              stroke: '#a1a1aa',
              grid: { stroke: 'rgba(255,255,255,0.13)', width: 1 },
              ticks: { stroke: 'rgba(255,255,255,0.20)', width: 1 },
              font: '11px ui-monospace, monospace',
            },
            {
              stroke: '#a1a1aa',
              grid: { stroke: 'rgba(255,255,255,0.09)', width: 1 },
              ticks: { stroke: 'rgba(255,255,255,0.20)', width: 1 },
              font: '11px ui-monospace, monospace',
            },
          ],
          series: [
            {},
            {
              label: title,
              stroke: color,
              width: 1.6,
              dash,
              points: { show: false },
            },
          ],
          hooks: {
            draw: [
              (chartInstance) => {
                const { ctx } = chartInstance;
                ctx.save();
                if (stimulationOnsetS !== undefined) {
                  const x = chartInstance.valToPos(stimulationOnsetS, 'x', true);
                  ctx.strokeStyle = '#38bdf8';
                  ctx.lineWidth = 1.5;
                  ctx.setLineDash([6, 5]);
                  ctx.beginPath();
                  ctx.moveTo(x, chartInstance.bbox.top);
                  ctx.lineTo(x, chartInstance.bbox.top + chartInstance.bbox.height);
                  ctx.stroke();
                  ctx.setLineDash([]);
                }
                if (rPeakTimesS.length) {
                  ctx.fillStyle = '#ffffff';
                  for (const peakTime of rPeakTimesS) {
                    if (peakTime < time[0] || peakTime > time[time.length - 1]) continue;
                    const index = chartInstance.data[0].findIndex((value) => value >= peakTime);
                    if (index < 0) continue;
                    const x = chartInstance.valToPos(chartInstance.data[0][index], 'x', true);
                    const y = chartInstance.valToPos(chartInstance.data[1][index] ?? 0, 'y', true);
                    ctx.beginPath();
                    ctx.arc(x, y, 2.3, 0, Math.PI * 2);
                    ctx.fill();
                  }
                }
                ctx.restore();
              },
            ],
          },
        },
        data,
        host,
      );
      chartRef.current = chart;
    } catch (cause) {
      queueMicrotask(() => {
        setRenderError(cause instanceof Error ? cause.message : 'interactive renderer failed');
      });
    }
    return () => {
      chartRef.current = null;
      chart?.destroy();
      if (host) host.replaceChildren();
    };
  }, [
    color,
    dash,
    height,
    renderError,
    rPeakTimesS,
    stimulationOnsetS,
    syncKey,
    time,
    title,
    values,
    width,
  ]);

  if (!time.length || time.length !== values.length) return null;

  function resetZoom() {
    chartRef.current?.setScale('x', {
      min: time[0],
      max: time[time.length - 1],
    });
  }

  return (
    <section className="scientific-panel rounded-xl p-4" role="img" aria-label={title}>
      <div className="mb-3 flex flex-wrap items-baseline justify-between gap-3">
        <div>
          <h3 className="font-medium text-zinc-100">{title}</h3>
          <p className="mt-1 font-mono text-[0.68rem] text-zinc-500">
            drag x-axis to zoom · double-click to reset · synchronized cursor
          </p>
        </div>
        <div className="flex items-center gap-3">
          <div className="font-mono text-xs text-zinc-400">
            {stats.minimum.toExponential(1)}…{stats.maximum.toExponential(1)} {unit}
          </div>
          <button
            type="button"
            disabled={renderError !== null}
            onClick={resetZoom}
            className="rounded-full border border-zinc-700 px-3 py-1 text-xs text-zinc-300 hover:border-zinc-300 hover:text-zinc-200 disabled:opacity-40"
          >
            Reset zoom
          </button>
        </div>
      </div>
      <div ref={hostRef} className="min-h-[210px] w-full overflow-hidden rounded bg-zinc-950/70" />
      {renderError ? (
        <div className="border-warning/20 bg-warning/10 text-warning mt-2 rounded border p-2 text-xs">
          <svg viewBox="0 0 760 140" className="mb-2 h-32 w-full bg-zinc-950" aria-hidden="true">
            <polyline
              points={fallbackPoints}
              fill="none"
              stroke={color}
              strokeWidth="2"
              strokeDasharray={dash?.join(' ')}
            />
            {stimulationOnsetS !== undefined ? (
              <line
                x1={
                  ((stimulationOnsetS - time[0]) /
                    Math.max(time[time.length - 1] - time[0], 1e-9)) *
                  760
                }
                x2={
                  ((stimulationOnsetS - time[0]) /
                    Math.max(time[time.length - 1] - time[0], 1e-9)) *
                  760
                }
                y1="0"
                y2="140"
                stroke="#38bdf8"
                strokeDasharray="6 5"
              />
            ) : null}
          </svg>
          interactive trace unavailable ({renderError}); showing static fallback
        </div>
      ) : null}
      <div className="mt-2 flex justify-between font-mono text-xs text-zinc-500">
        <span>{time[0].toFixed(1)} s</span>
        <span>
          <span className="text-info">stimulation onset</span>
          {rPeakTimesS.length ? <span className="text-zinc-300"> · white dots R peaks</span> : null}
        </span>
        <span>{time[time.length - 1].toFixed(1)} s</span>
      </div>
    </section>
  );
}
