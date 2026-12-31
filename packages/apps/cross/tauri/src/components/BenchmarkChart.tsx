import type { BenchmarkStrategy } from '../types';

interface BenchmarkChartProps {
  strategies: BenchmarkStrategy[];
  title?: string;
  description?: string;
}

interface SeriesStyle {
  stroke: string;
  dasharray?: string;
}

const seriesStyles: Record<string, SeriesStyle> = {
  grid: { stroke: '#71717a', dasharray: '2 6' },
  random: { stroke: '#a1a1aa', dasharray: '9 5' },
  'gp-expected-improvement': { stroke: '#f4f4f5' },
};

function styleFor(strategy: string): SeriesStyle {
  return seriesStyles[strategy] ?? { stroke: '#d4d4d8', dasharray: '4 4' };
}

export function BenchmarkChart({
  strategies,
  title = 'Simple regret by oracle evaluation',
  description = 'Lower is better; zero means the strategy has found the true grid optimum.',
}: BenchmarkChartProps) {
  const width = 900;
  const height = 320;
  const paddingLeft = 54;
  const paddingRight = 22;
  const paddingTop = 24;
  const paddingBottom = 42;
  const plotWidth = width - paddingLeft - paddingRight;
  const plotHeight = height - paddingTop - paddingBottom;
  const maxStep = Math.max(...strategies.map((strategy) => strategy.steps.length), 1);
  const maxRegret = Math.max(
    ...strategies.flatMap((strategy) => strategy.steps.map((step) => step.simple_regret_bpm)),
    1,
  );

  function point(step: number, regret: number): [number, number] {
    const x = paddingLeft + ((step - 1) / Math.max(maxStep - 1, 1)) * plotWidth;
    const y = paddingTop + plotHeight - (regret / maxRegret) * plotHeight;
    return [x, y];
  }

  return (
    <section className="scientific-panel rounded-xl p-4">
      <div className="mb-4 flex flex-col gap-3 md:flex-row md:items-center md:justify-between">
        <div>
          <h3 className="font-medium text-zinc-100">{title}</h3>
          <p className="mt-1 text-xs text-zinc-400">{description}</p>
        </div>
        <div className="flex flex-wrap gap-3 text-xs">
          {strategies.map((strategy) => {
            const style = styleFor(strategy.strategy);
            return (
              <span
                key={strategy.strategy}
                className="inline-flex items-center gap-2 text-zinc-300"
              >
                <svg width="28" height="8" aria-hidden="true">
                  <line
                    x1="1"
                    x2="27"
                    y1="4"
                    y2="4"
                    stroke={style.stroke}
                    strokeWidth="3"
                    strokeDasharray={style.dasharray}
                    strokeLinecap="round"
                  />
                </svg>
                {strategy.strategy}
              </span>
            );
          })}
        </div>
      </div>
      <svg
        role="img"
        aria-label="Optimizer benchmark regret curves"
        viewBox={`0 0 ${width} ${height}`}
        className="h-80 w-full rounded bg-black/70"
      >
        {[0, 0.5, 1].map((fraction) => {
          const y = paddingTop + plotHeight * fraction;
          const regret = maxRegret * (1 - fraction);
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
                {regret.toFixed(1)}
              </text>
            </g>
          );
        })}
        {Array.from({ length: maxStep }, (_, index) => index + 1).map((step) => {
          const [x] = point(step, 0);
          return (
            <g key={step}>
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
                {step}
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
        {strategies.map((strategy) => {
          const style = styleFor(strategy.strategy);
          const path = strategy.steps
            .map((step, index) => {
              const [x, y] = point(step.step, step.simple_regret_bpm);
              return `${index === 0 ? 'M' : 'L'} ${x.toFixed(2)} ${y.toFixed(2)}`;
            })
            .join(' ');
          return (
            <g key={strategy.strategy}>
              <path
                d={path}
                fill="none"
                stroke={style.stroke}
                strokeWidth="3"
                strokeDasharray={style.dasharray}
                strokeLinecap="round"
                strokeLinejoin="round"
              />
              {strategy.steps.map((step) => {
                const [x, y] = point(step.step, step.simple_regret_bpm);
                return (
                  <circle
                    key={`${strategy.strategy}-${step.step}`}
                    cx={x}
                    cy={y}
                    r="4"
                    fill={style.stroke}
                    stroke="#000000"
                    strokeWidth="1.5"
                  >
                    <title>
                      {strategy.strategy} evaluation {step.step}: regret{' '}
                      {step.simple_regret_bpm.toFixed(2)} bpm at {step.frequency_hz} Hz,{' '}
                      {step.current_ma} mA
                    </title>
                  </circle>
                );
              })}
            </g>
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
          regret (bpm)
        </text>
      </svg>
    </section>
  );
}
