import { useState } from 'react';
import { DoseHeatmap } from '../components/DoseHeatmap';
import type { DoseResponseMatrix } from '../types';

interface DoseResponsePageProps {
  matrix: DoseResponseMatrix;
}

export function DoseResponsePage({ matrix }: DoseResponsePageProps) {
  const [selected, setSelected] = useState<{ frequency: number; current: number } | null>(null);

  return (
    <div className="grid gap-5 xl:grid-cols-[1fr_22rem]">
      <DoseHeatmap
        title="Mean cardiac response by stimulation parameter"
        frequencies={matrix.frequencies_hz}
        currents={matrix.currents_ma}
        values={matrix.cardiac_response_bpm}
        unit="Δ bpm"
        onSelect={(frequency, current) => setSelected({ frequency, current })}
      />
      <aside className="scientific-panel h-fit rounded-xl p-5">
        <h2 className="text-lg font-medium text-slate-100">Surface interpretation</h2>
        <p className="mt-3 text-sm leading-6 text-slate-300">
          Each cell aggregates the heart-rate change following stimulation. Negative values indicate
          a lower post-stimulation rate in the deterministic demo data.
        </p>
        {selected ? (
          <div className="mt-5 rounded-lg bg-slate-950/70 p-4 font-mono text-sm text-teal-200">
            {selected.frequency} Hz · {selected.current} mA
          </div>
        ) : (
          <div className="mt-5 rounded-lg bg-slate-950/70 p-4 text-sm text-slate-400">
            Select a cell to inspect parameters.
          </div>
        )}
        <p className="mt-5 text-xs leading-5 text-slate-500">
          Research visualization only. It does not encode safety, efficacy, or human dosing
          recommendations.
        </p>
      </aside>
    </div>
  );
}
