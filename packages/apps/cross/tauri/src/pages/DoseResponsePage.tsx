import { useEffect, useMemo, useState } from 'react';
import { DoseHeatmap } from '../components/DoseHeatmap';
import { PlotlySurface } from '../components/PlotlySurface';
import { api } from '../lib/api';
import type { DoseResponseMatrix, ResponseSurface } from '../types';

interface DoseResponsePageProps {
  matrix: DoseResponseMatrix;
  onOpenMethods: () => void;
}

type SurfaceMode =
  'observed' | 'neural' | 'gp' | 'uncertainty' | 'acquisition' | 'gp3d' | 'uncertainty3d';

const modes: Array<{ id: SurfaceMode; label: string }> = [
  { id: 'observed', label: 'Observed cardiac' },
  { id: 'neural', label: 'Neural amplitude' },
  { id: 'gp', label: 'GP mean' },
  { id: 'uncertainty', label: 'Uncertainty' },
  { id: 'acquisition', label: 'Acquisition' },
  { id: 'gp3d', label: '3D GP mean' },
  { id: 'uncertainty3d', label: '3D uncertainty' },
];

const modeDescriptions: Record<SurfaceMode, string> = {
  observed:
    'Measured trial-mean heart-rate change at each frequency/current cell. Missing cells indicate unavailable or non-finite measurements.',
  neural:
    'Measured evoked neural-response amplitude aggregated over the same stimulation-parameter grid.',
  gp: 'Gaussian-process posterior mean interpolated between observed parameter cells. This is a model visualization, not new experimental evidence.',
  uncertainty:
    'Gaussian-process posterior standard deviation. Larger values indicate parameter regions where the surrogate is less constrained by observations.',
  acquisition:
    'Expected-improvement score for minimization. It combines predicted response and uncertainty to illustrate offline candidate prioritization.',
  gp3d: 'Three-dimensional Gaussian-process posterior mean. White markers distinguish finite observed cells from the continuous surrogate surface.',
  uncertainty3d:
    'Three-dimensional posterior standard deviation. Elevated regions are less constrained by observations and should not be interpreted as response magnitude.',
};

export function DoseResponsePage({ matrix, onOpenMethods }: DoseResponsePageProps) {
  const [surface, setSurface] = useState<ResponseSurface | null>(null);
  const [mode, setMode] = useState<SurfaceMode>('observed');
  const [selected, setSelected] = useState<{ frequency: number; current: number } | null>(null);
  const [surfaceError, setSurfaceError] = useState<string | null>(null);

  useEffect(() => {
    let cancelled = false;
    api
      .responseSurface()
      .then((nextSurface) => {
        if (!cancelled) {
          setSurface(nextSurface);
          setSurfaceError(null);
        }
      })
      .catch((cause: unknown) => {
        if (!cancelled) {
          setSurfaceError(
            cause instanceof Error ? cause.message : 'failed to load response surface',
          );
        }
      });
    return () => {
      cancelled = true;
    };
  }, []);

  const view = useMemo(() => {
    if (mode === 'neural') {
      return {
        frequencies: matrix.frequencies_hz,
        currents: matrix.currents_ma,
        values: matrix.neural_response,
        title: 'Mean evoked neural amplitude by stimulation parameter',
        unit: 'a.u.',
        palette: 'positive' as const,
        positiveColor: 'blue' as const,
        lowLabel: 'low amplitude',
        highLabel: 'high amplitude',
      };
    }
    if (surface && mode === 'gp') {
      return {
        frequencies: surface.frequencies_hz,
        currents: surface.currents_ma,
        values: surface.gp_mean_bpm,
        title: 'Gaussian-process posterior mean cardiac response',
        unit: 'Δ bpm',
        palette: 'diverging' as const,
        positiveColor: 'teal' as const,
        lowLabel: 'bradycardic / negative',
        highLabel: 'tachycardic / positive',
      };
    }
    if (surface && mode === 'uncertainty') {
      return {
        frequencies: surface.frequencies_hz,
        currents: surface.currents_ma,
        values: surface.gp_std_bpm,
        title: 'Gaussian-process posterior uncertainty',
        unit: 'σ bpm',
        palette: 'positive' as const,
        positiveColor: 'blue' as const,
        lowLabel: 'constrained',
        highLabel: 'uncertain',
      };
    }
    if (surface && mode === 'acquisition') {
      return {
        frequencies: surface.frequencies_hz,
        currents: surface.currents_ma,
        values: surface.acquisition,
        title: 'Expected-improvement acquisition surface',
        unit: 'EI',
        palette: 'positive' as const,
        positiveColor: 'amber' as const,
        lowLabel: 'lower priority',
        highLabel: 'higher priority',
      };
    }
    return {
      frequencies: matrix.frequencies_hz,
      currents: matrix.currents_ma,
      values: matrix.cardiac_response_bpm,
      title: 'Mean cardiac response by stimulation parameter',
      unit: 'Δ bpm',
      palette: 'diverging' as const,
      positiveColor: 'teal' as const,
      lowLabel: 'bradycardic / negative',
      highLabel: 'tachycardic / positive',
    };
  }, [matrix, mode, surface]);

  const selectedValue = useMemo(() => {
    if (!selected) return null;
    const row = view.frequencies.findIndex((value) => value === selected.frequency);
    const column = view.currents.findIndex((value) => value === selected.current);
    return row >= 0 && column >= 0 ? (view.values[row]?.[column] ?? null) : null;
  }, [selected, view]);

  const observedPoints = useMemo(
    () =>
      matrix.cardiac_response_bpm.flatMap((row, rowIndex) =>
        row.flatMap((value, columnIndex) =>
          value !== null && Number.isFinite(value)
            ? [
                {
                  frequency: matrix.frequencies_hz[rowIndex],
                  current: matrix.currents_ma[columnIndex],
                  value,
                },
              ]
            : [],
        ),
      ),
    [matrix],
  );

  return (
    <div className="grid gap-5 xl:grid-cols-[1fr_22rem]">
      <div className="grid min-w-0 gap-4">
        <div
          className="scientific-panel flex flex-wrap gap-2 rounded-xl p-3"
          aria-label="Surface mode"
        >
          {modes.map((item) => {
            const disabled =
              !surface &&
              ['gp', 'uncertainty', 'acquisition', 'gp3d', 'uncertainty3d'].includes(item.id);
            return (
              <button
                key={item.id}
                type="button"
                disabled={disabled}
                onClick={() => {
                  setMode(item.id);
                  setSelected(null);
                }}
                className={`rounded-full border px-3 py-1.5 text-sm transition disabled:cursor-not-allowed disabled:opacity-40 ${
                  mode === item.id
                    ? 'border-teal-300 bg-teal-300 text-slate-950'
                    : 'border-slate-700 bg-slate-950/50 text-slate-300 hover:border-slate-500'
                }`}
              >
                {item.label}
              </button>
            );
          })}
          {surfaceError ? (
            <span className="self-center text-xs text-amber-200">
              surface unavailable: {surfaceError}
            </span>
          ) : null}
        </div>
        {mode === 'gp3d' && surface ? (
          <PlotlySurface
            title="Gaussian-process posterior mean surface"
            frequencies={surface.frequencies_hz}
            currents={surface.currents_ma}
            values={surface.gp_mean_bpm}
            zLabel="Δ bpm"
            colorScale="teal"
            observed={observedPoints}
          />
        ) : mode === 'uncertainty3d' && surface ? (
          <PlotlySurface
            title="Gaussian-process posterior uncertainty surface"
            frequencies={surface.frequencies_hz}
            currents={surface.currents_ma}
            values={surface.gp_std_bpm}
            zLabel="σ bpm"
            colorScale="blue"
          />
        ) : (
          <DoseHeatmap
            title={view.title}
            frequencies={view.frequencies}
            currents={view.currents}
            values={view.values}
            unit={view.unit}
            palette={view.palette}
            positiveColor={view.positiveColor}
            lowLabel={view.lowLabel}
            highLabel={view.highLabel}
            onSelect={(frequency, current) => setSelected({ frequency, current })}
          />
        )}
      </div>
      <aside className="scientific-panel h-fit rounded-xl p-5">
        <h2 className="text-lg font-medium text-slate-100">Surface interpretation</h2>
        <p className="mt-3 text-sm leading-6 text-slate-300">{modeDescriptions[mode]}</p>
        {selected ? (
          <div className="mt-5 rounded-lg bg-slate-950/70 p-4 font-mono text-sm text-teal-200">
            {selected.frequency.toFixed(selected.frequency % 1 ? 2 : 0)} Hz ·{' '}
            {selected.current.toFixed(2)} mA
            <br />
            {selectedValue !== null && Number.isFinite(selectedValue)
              ? `${selectedValue.toFixed(3)} ${view.unit}`
              : 'no finite value'}
          </div>
        ) : (
          <div className="mt-5 rounded-lg bg-slate-950/70 p-4 text-sm text-slate-400">
            Select a cell to inspect parameters.
          </div>
        )}
        <dl className="mt-5 grid gap-2 font-mono text-xs text-slate-500">
          <div className="flex justify-between gap-3">
            <dt>observed grid</dt>
            <dd>
              {matrix.frequencies_hz.length} × {matrix.currents_ma.length}
            </dd>
          </div>
          <div className="flex justify-between gap-3">
            <dt>surrogate grid</dt>
            <dd>
              {surface
                ? `${surface.frequencies_hz.length} × ${surface.currents_ma.length}`
                : 'loading'}
            </dd>
          </div>
        </dl>
        <button
          type="button"
          onClick={onOpenMethods}
          className="mt-5 rounded-full border border-teal-300/40 px-3 py-1.5 text-xs text-teal-200 hover:bg-teal-300 hover:text-slate-950"
        >
          Open methods and anatomy guide
        </button>
        <p className="mt-4 text-xs leading-5 text-slate-500">
          Research visualization only. It does not encode safety, efficacy, or human dosing
          recommendations.
        </p>
      </aside>
    </div>
  );
}
