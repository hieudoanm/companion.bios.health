interface DoseHeatmapProps {
  frequencies: number[];
  currents: number[];
  values: number[][];
  title: string;
  unit: string;
  onSelect?: (frequency: number, current: number) => void;
}

function cellColor(value: number, maximumAbsolute: number): string {
  if (!Number.isFinite(value)) return 'rgba(30,41,59,0.45)';
  const intensity = Math.min(1, Math.abs(value) / Math.max(maximumAbsolute, 1e-9));
  const alpha = 0.18 + intensity * 0.82;
  return value < 0 ? `rgba(45, 212, 191, ${alpha})` : `rgba(248, 113, 113, ${alpha})`;
}

export function DoseHeatmap({
  frequencies,
  currents,
  values,
  title,
  unit,
  onSelect,
}: DoseHeatmapProps) {
  const finite = values.flat().filter(Number.isFinite);
  const maximumAbsolute = finite.length ? Math.max(...finite.map(Math.abs)) : 1;

  return (
    <section className="scientific-panel rounded-xl p-4">
      <div className="mb-4 flex items-baseline justify-between">
        <h3 className="font-medium text-slate-100">{title}</h3>
        <span className="font-mono text-xs text-slate-400">{unit}</span>
      </div>
      <div
        className="grid gap-1"
        style={{ gridTemplateColumns: `7rem repeat(${currents.length}, minmax(5rem, 1fr))` }}
      >
        <div />
        {currents.map((current) => (
          <div key={current} className="pb-1 text-center font-mono text-xs text-slate-400">
            {current} mA
          </div>
        ))}
        {frequencies.map((frequency, row) => (
          <div key={frequency} className="contents">
            <div className="flex items-center font-mono text-xs text-slate-400">{frequency} Hz</div>
            {currents.map((current, column) => {
              const value = values[row]?.[column] ?? Number.NaN;
              return (
                <button
                  key={`${frequency}-${current}`}
                  type="button"
                  className="h-16 rounded-md border border-white/5 font-mono text-sm text-slate-950 transition hover:scale-[1.02] hover:border-white/40"
                  style={{ backgroundColor: cellColor(value, maximumAbsolute) }}
                  title={`${frequency} Hz, ${current} mA: ${value.toFixed(2)} ${unit}`}
                  onClick={() => onSelect?.(frequency, current)}
                >
                  {Number.isFinite(value) ? value.toFixed(1) : '—'}
                </button>
              );
            })}
          </div>
        ))}
      </div>
      <div className="mt-4 flex items-center justify-between text-xs text-slate-400">
        <span className="text-teal-300">bradycardic / negative</span>
        <span>0</span>
        <span className="text-red-300">tachycardic / positive</span>
      </div>
    </section>
  );
}
