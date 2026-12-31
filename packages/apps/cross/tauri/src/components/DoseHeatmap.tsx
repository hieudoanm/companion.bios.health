interface DoseHeatmapProps {
  frequencies: number[];
  currents: number[];
  values: (number | null)[][];
  title: string;
  unit: string;
  palette?: 'diverging' | 'positive';
  positiveColor?: 'teal' | 'amber' | 'blue';
  lowLabel?: string;
  highLabel?: string;
  onSelect?: (frequency: number, current: number) => void;
}

const positiveColors = {
  teal: '45, 212, 191',
  amber: '251, 191, 36',
  blue: '96, 165, 250',
} as const;

function cellColor(
  value: number,
  maximumAbsolute: number,
  palette: 'diverging' | 'positive',
  positiveColor: keyof typeof positiveColors,
): string {
  if (!Number.isFinite(value)) return 'rgba(30,41,59,0.45)';
  const intensity = Math.min(1, Math.abs(value) / Math.max(maximumAbsolute, 1e-9));
  const alpha = 0.18 + intensity * 0.82;
  if (palette === 'positive') return `rgba(${positiveColors[positiveColor]}, ${alpha})`;
  return value < 0 ? `rgba(45, 212, 191, ${alpha})` : `rgba(248, 113, 113, ${alpha})`;
}

export function DoseHeatmap({
  frequencies,
  currents,
  values,
  title,
  unit,
  palette = 'diverging',
  positiveColor = 'teal',
  lowLabel = 'bradycardic / negative',
  highLabel = 'tachycardic / positive',
  onSelect,
}: DoseHeatmapProps) {
  const finite = values.flat().filter((value): value is number => Number.isFinite(value));
  const maximumAbsolute = finite.length ? Math.max(...finite.map(Math.abs)) : 1;
  const minimumWidth = 4.5 + currents.length * 1.8;
  const dense = currents.length > 12;

  return (
    <section className="scientific-panel rounded-xl p-4">
      <div className="mb-4 flex items-baseline justify-between gap-4">
        <h3 className="font-medium text-slate-100">{title}</h3>
        <span className="font-mono text-xs text-slate-400">{unit}</span>
      </div>
      <div className="overflow-x-auto pb-1">
        <div
          className="grid gap-1"
          style={{
            minWidth: `${minimumWidth}rem`,
            gridTemplateColumns: `4.5rem repeat(${currents.length}, minmax(1.6rem, 1fr))`,
          }}
        >
          <div className="flex items-end pb-1 font-mono text-[10px] text-slate-500">mA</div>
          {currents.map((current) => (
            <div
              key={current}
              className={
                dense
                  ? 'flex h-20 items-end justify-center pb-1 font-mono text-[10px] text-slate-400'
                  : 'pb-1 text-center font-mono text-xs text-slate-400'
              }
            >
              {dense ? (
                <span
                  className="whitespace-nowrap"
                  style={{ writingMode: 'vertical-rl', transform: 'rotate(180deg)' }}
                >
                  {current.toFixed(current < 1 ? 2 : 1)}
                </span>
              ) : (
                `${current.toFixed(current < 1 ? 2 : 1)} mA`
              )}
            </div>
          ))}
          {frequencies.map((frequency, row) => (
            <div key={frequency} className="contents">
              <div className="flex items-center font-mono text-xs text-slate-400">
                {frequency.toFixed(frequency % 1 ? 1 : 0)} Hz
              </div>
              {currents.map((current, column) => {
                const value = values[row]?.[column] ?? Number.NaN;
                return (
                  <button
                    key={`${frequency}-${current}`}
                    type="button"
                    className="h-12 rounded-md border border-white/5 font-mono text-xs text-slate-950 transition hover:scale-[1.02] hover:border-white/40 md:h-14"
                    style={{
                      backgroundColor: cellColor(value, maximumAbsolute, palette, positiveColor),
                    }}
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
      </div>
      <div className="mt-4 flex items-center justify-between gap-3 text-xs text-slate-400">
        <span className={palette === 'diverging' ? 'text-teal-300' : 'text-slate-400'}>
          {lowLabel}
        </span>
        {palette === 'diverging' ? <span>0</span> : null}
        <span className={palette === 'diverging' ? 'text-red-300' : 'text-teal-300'}>
          {highLabel}
        </span>
      </div>
    </section>
  );
}
