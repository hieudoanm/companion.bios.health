import type { OptimizationStep } from '../types';

interface EpisodeChartProps {
  steps: OptimizationStep[];
}

export function EpisodeChart({ steps }: EpisodeChartProps) {
  const width = 900;
  const height = 320;
  const paddingLeft = 56;
  const paddingRight = 24;
  const paddingTop = 24;
  const paddingBottom = 42;
  const plotWidth = width - paddingLeft - paddingRight;
  const plotHeight = height - paddingTop - paddingBottom;
  const values = steps.flatMap((step) => [step.response_bpm, step.best_response_bpm]);
  const minimum = Math.min(...values, -1);
  const maximum = Math.max(...values, 1);
  const span = Math.max(maximum - minimum, 1e-9);
  const maxStep = Math.max(...steps.map((step) => step.step), 1);

  function point(step: number, value: number): [number, number] {
    const x = paddingLeft + ((step - 1) / Math.max(maxStep - 1, 1)) * plotWidth;
    const y = paddingTop + plotHeight - ((value - minimum) / span) * plotHeight;
    return [x, y];
  }

  function path(valuesForPath: number[]): string {
    return valuesForPath
      .map((value, index) => {
        const [x, y] = point(index + 1, value);
        return `${index === 0 ? 'M' : 'L'} ${x.toFixed(2)} ${y.toFixed(2)}`;
      })
      .join(' ');
  }

  return (
    <section className="scientific-panel rounded-xl p-4">
      <div className="mb-4 flex flex-col gap-2 md:flex-row md:items-center md:justify-between">
        <div>
          <h3 className="font-medium text-zinc-100">Oracle evaluations and best-so-far response</h3>
          <p className="mt-1 text-xs text-zinc-400">
            Dashed gray points are revealed oracle responses; the solid white trace is the incumbent
            best.
          </p>
        </div>
        <div className="flex gap-3 text-xs text-zinc-300">
          <span className="inline-flex items-center gap-2">
            <svg width="24" height="8" aria-hidden="true">
              <line
                x1="1"
                x2="23"
                y1="4"
                y2="4"
                stroke="#a1a1aa"
                strokeWidth="2"
                strokeDasharray="5 5"
              />
            </svg>
            evaluation
          </span>
          <span className="inline-flex items-center gap-2">
            <svg width="24" height="8" aria-hidden="true">
              <line x1="1" x2="23" y1="4" y2="4" stroke="#f4f4f5" strokeWidth="3" />
            </svg>
            best so far
          </span>
        </div>
      </div>
      <div className="overflow-x-auto">
        <svg
          role="img"
          aria-label="Optimization episode oracle evaluations"
          viewBox={`0 0 ${width} ${height}`}
          className="h-80 min-w-[42rem] rounded bg-black/70"
        >
          {[0, 0.5, 1].map((fraction) => {
            const y = paddingTop + plotHeight * fraction;
            const value = maximum - span * fraction;
            return (
              <g key={fraction}>
                <line
                  x1={paddingLeft}
                  x2={width - paddingRight}
                  y1={y}
                  y2={y}
                  stroke="rgba(255,255,255,0.12)"
                  strokeDasharray="4 6"
                />
                <text x="10" y={y + 4} fill="#71717a" fontSize="11" fontFamily="monospace">
                  {value.toFixed(1)}
                </text>
              </g>
            );
          })}
          {steps.map((step) => {
            const [x] = point(step.step, minimum);
            return (
              <g key={`tick-${step.step}`}>
                <line
                  x1={x}
                  x2={x}
                  y1={paddingTop + plotHeight}
                  y2={paddingTop + plotHeight + 6}
                  stroke="#52525b"
                />
                <text
                  x={x}
                  y={height - 16}
                  textAnchor="middle"
                  fill="#71717a"
                  fontSize="11"
                  fontFamily="monospace"
                >
                  {step.step}
                </text>
              </g>
            );
          })}
          <line
            x1={paddingLeft}
            x2={width - paddingRight}
            y1={paddingTop + plotHeight}
            y2={paddingTop + plotHeight}
            stroke="#52525b"
          />
          <path
            d={path(steps.map((step) => step.best_response_bpm))}
            fill="none"
            stroke="#f4f4f5"
            strokeWidth="3"
            strokeLinecap="round"
            strokeLinejoin="round"
          />
          <path
            d={path(steps.map((step) => step.response_bpm))}
            fill="none"
            stroke="#a1a1aa"
            strokeWidth="2"
            strokeDasharray="5 5"
            strokeLinecap="round"
            strokeLinejoin="round"
            opacity="0.9"
          />
          {steps.map((step) => {
            const [x, y] = point(step.step, step.response_bpm);
            const improvement = step.response_bpm === step.best_response_bpm;
            return (
              <circle
                key={step.step}
                cx={x}
                cy={y}
                r={improvement ? 5 : 4}
                fill={improvement ? '#ffffff' : '#a1a1aa'}
                stroke="#000000"
                strokeWidth="1.5"
              >
                <title>
                  evaluation {step.step}: {step.response_bpm.toFixed(2)} bpm at {step.frequency_hz}{' '}
                  Hz, {step.current_ma} mA
                </title>
              </circle>
            );
          })}
          <text x={width / 2} y={height - 2} textAnchor="middle" fill="#a1a1aa" fontSize="12">
            oracle evaluation
          </text>
          <text
            x="16"
            y={height / 2}
            textAnchor="middle"
            fill="#a1a1aa"
            fontSize="12"
            transform={`rotate(-90 16 ${height / 2})`}
          >
            response (bpm)
          </text>
        </svg>
      </div>
    </section>
  );
}
