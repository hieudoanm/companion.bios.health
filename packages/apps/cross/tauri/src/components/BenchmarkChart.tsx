import type { BenchmarkStrategy } from '../types';

interface BenchmarkChartProps {
  strategies: BenchmarkStrategy[];
  title?: string;
  description?: string;
}

const colors: Record<string, string> = {
  grid: '#94a3b8',
  random: '#38bdf8',
  'gp-expected-improvement': '#2dd4bf',
};

function colorFor(strategy: string): string {
  return colors[strategy] ?? '#fbbf24';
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
          <h3 className="font-medium text-slate-100">{title}</h3>
          <p className="mt-1 text-xs text-slate-400">{description}</p>
        </div>
        <div className="flex flex-wrap gap-3 text-xs">
          {strategies.map((strategy) => (
            <span key={strategy.strategy} className="inline-flex items-center gap-2 text-slate-300">
              <span
                className="h-2.5 w-2.5 rounded-full"
                style={{ backgroundColor: colorFor(strategy.strategy) }}
              />
              {strategy.strategy}
            </span>
          ))}
        </div>
      </div>
      <svg
        role="img"
        aria-label="Optimizer benchmark regret curves"
        viewBox={`0 0 ${width} ${height}`}
        className="h-80 w-full rounded bg-slate-950/70"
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
                stroke="rgba(148,163,184,0.16)"
                strokeDasharray="4 6"
              />
              <text x="10" y={y + 4} fill="#64748b" fontSize="11" fontFamily="monospace">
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
                stroke="#475569"
              />
              <text
                x={x}
                y={height - 16}
                textAnchor="middle"
                fill="#64748b"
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
          stroke="#475569"
        />
        {strategies.map((strategy) => {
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
                stroke={colorFor(strategy.strategy)}
                strokeWidth="3"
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
                    fill={colorFor(strategy.strategy)}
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
        <text x={width / 2} y={height - 2} textAnchor="middle" fill="#94a3b8" fontSize="12">
          oracle evaluation
        </text>
        <text
          x="16"
          y={height / 2}
          textAnchor="middle"
          fill="#94a3b8"
          fontSize="12"
          transform={`rotate(-90 16 ${height / 2})`}
        >
          regret (bpm)
        </text>
      </svg>
    </section>
  );
}
