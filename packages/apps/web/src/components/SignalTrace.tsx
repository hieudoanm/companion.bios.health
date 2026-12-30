import { useMemo } from 'react';

interface SignalTraceProps {
  title: string;
  time: number[];
  values: number[];
  color: string;
  unit: string;
  stimulationOnsetS?: number;
}

export function SignalTrace({
  title,
  time,
  values,
  color,
  unit,
  stimulationOnsetS,
}: SignalTraceProps) {
  const width = 900;
  const height = 180;
  const geometry = useMemo(() => {
    if (!values.length || !time.length) return null;
    let minimum = Infinity;
    let maximum = -Infinity;
    for (const value of values) {
      if (value < minimum) minimum = value;
      if (value > maximum) maximum = value;
    }
    if (minimum === maximum) {
      minimum -= 1;
      maximum += 1;
    }
    const tMin = time[0];
    const tMax = time[time.length - 1];
    const points = values
      .map((value, index) => {
        const x = ((time[index] - tMin) / Math.max(tMax - tMin, 1e-9)) * width;
        const y = height - ((value - minimum) / (maximum - minimum)) * (height - 20) - 10;
        return `${x.toFixed(2)},${y.toFixed(2)}`;
      })
      .join(' ');
    const onsetX = stimulationOnsetS
      ? ((stimulationOnsetS - tMin) / Math.max(tMax - tMin, 1e-9)) * width
      : null;
    return { points, minimum, maximum, tMin, tMax, onsetX };
  }, [time, values, stimulationOnsetS]);

  if (!geometry) return null;

  return (
    <section className="scientific-panel rounded-xl p-4">
      <div className="mb-3 flex items-baseline justify-between gap-4">
        <h3 className="font-medium text-slate-100">{title}</h3>
        <div className="font-mono text-xs text-slate-400">
          {geometry.minimum.toExponential(1)}…{geometry.maximum.toExponential(1)} {unit}
        </div>
      </div>
      <svg
        role="img"
        aria-label={title}
        viewBox={`0 0 ${width} ${height}`}
        className="h-44 w-full overflow-visible rounded bg-slate-950/70"
      >
        {[0.25, 0.5, 0.75].map((position) => (
          <line
            key={position}
            x1="0"
            x2={width}
            y1={height * position}
            y2={height * position}
            stroke="rgba(148,163,184,0.15)"
            strokeDasharray="4 6"
          />
        ))}
        {geometry.onsetX !== null ? (
          <line
            x1={geometry.onsetX}
            x2={geometry.onsetX}
            y1="0"
            y2={height}
            stroke="#f59e0b"
            strokeWidth="2"
            strokeDasharray="6 5"
          />
        ) : null}
        <polyline points={geometry.points} fill="none" stroke={color} strokeWidth="1.8" />
      </svg>
      <div className="mt-2 flex justify-between font-mono text-xs text-slate-500">
        <span>{geometry.tMin.toFixed(1)} s</span>
        <span className="text-amber-300">stimulation onset</span>
        <span>{geometry.tMax.toFixed(1)} s</span>
      </div>
    </section>
  );
}
