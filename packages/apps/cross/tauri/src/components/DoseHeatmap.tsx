interface DoseHeatmapProps {
  frequencies: number[];
  currents: number[];
  values: (number | null)[][];
  title: string;
  unit: string;
  palette?: 'diverging' | 'positive';
  lowLabel?: string;
  highLabel?: string;
  onSelect?: (frequency: number, current: number) => void;
}

function intensityFor(value: number, maximumAbsolute: number): number {
  return Math.min(1, Math.abs(value) / Math.max(maximumAbsolute, 1e-9));
}

function cellColor(value: number, maximumAbsolute: number): string {
  if (!Number.isFinite(value)) return 'rgba(255,255,255,0.05)';
  const alpha = 0.14 + intensityFor(value, maximumAbsolute) * 0.76;
  return `rgba(255,255,255,${alpha.toFixed(3)})`;
}

function cellTextColor(value: number, maximumAbsolute: number): string {
  if (!Number.isFinite(value)) return '#71717a';
  return intensityFor(value, maximumAbsolute) > 0.46 ? '#000000' : '#f4f4f5';
}

function formatCellValue(value: number, palette: 'diverging' | 'positive'): string {
  if (!Number.isFinite(value)) return '—';
  const rendered = Math.abs(value).toFixed(1);
  if (palette === 'diverging') return value < 0 ? `−${rendered}` : `+${rendered}`;
  return rendered;
}

export function DoseHeatmap({
  frequencies,
  currents,
  values,
  title,
  unit,
  palette = 'diverging',
  lowLabel = 'bradycardic / negative',
  highLabel = 'tachycardic / positive',
  onSelect,
}: DoseHeatmapProps) {
  const finite = values.flat().filter((value): value is number => Number.isFinite(value));
  const maximumAbsolute = finite.length ? Math.max(...finite.map(Math.abs)) : 1;
  const minimumWidth = 4.5 + currents.length * 1.8;
  const dense = currents.length > 12;

  return (
    <section className="scientific-panel min-w-0 rounded-xl p-4">
      <div className="mb-4 flex items-baseline justify-between gap-4">
        <div>
          <h3 className="font-medium text-zinc-100">{title}</h3>
          <p className="mt-1 text-xs text-zinc-500">
            white intensity encodes magnitude; printed signs encode direction
          </p>
        </div>
        <span className="font-mono text-xs text-zinc-400">{unit}</span>
      </div>
      <div className="overflow-x-auto pb-1">
        <div
          className="grid gap-1"
          style={{
            minWidth: `${minimumWidth}rem`,
            gridTemplateColumns: `4.5rem repeat(${currents.length}, minmax(1.6rem, 1fr))`,
          }}
        >
          <div className="flex items-end pb-1 font-mono text-[10px] text-zinc-500">mA</div>
          {currents.map((current) => (
            <div
              key={current}
              className={
                dense
                  ? 'flex h-20 items-end justify-center pb-1 font-mono text-[10px] text-zinc-400'
                  : 'pb-1 text-center font-mono text-xs text-zinc-400'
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
              <div className="flex items-center font-mono text-xs text-zinc-400">
                {frequency.toFixed(frequency % 1 ? 1 : 0)} Hz
              </div>
              {currents.map((current, column) => {
                const value = values[row]?.[column] ?? Number.NaN;
                return (
                  <button
                    key={`${frequency}-${current}`}
                    type="button"
                    className="h-12 rounded-md border border-white/5 font-mono text-xs transition hover:scale-[1.02] hover:border-white/45 md:h-14"
                    style={{
                      backgroundColor: cellColor(value, maximumAbsolute),
                      color: cellTextColor(value, maximumAbsolute),
                    }}
                    title={`${frequency} Hz, ${current} mA: ${value.toFixed(2)} ${unit}`}
                    onClick={() => onSelect?.(frequency, current)}
                  >
                    {formatCellValue(value, palette)}
                  </button>
                );
              })}
            </div>
          ))}
        </div>
      </div>
      <div className="mt-4 flex items-center justify-between gap-3 text-xs text-zinc-400">
        <span>{lowLabel}</span>
        <span className="h-1.5 min-w-24 flex-1 rounded-full bg-gradient-to-r from-white/10 via-white/45 to-white" />
        <span>{highLabel}</span>
      </div>
    </section>
  );
}
