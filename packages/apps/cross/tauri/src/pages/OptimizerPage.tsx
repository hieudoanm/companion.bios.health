import { useMemo, useState } from 'react';
import { MetricCard } from '../components/MetricCard';
import { api } from '../lib/api';
import type { DoseResponseMatrix, OptimizationResult } from '../types';

interface OptimizerPageProps {
  matrix: DoseResponseMatrix;
}

export function OptimizerPage({ matrix }: OptimizerPageProps) {
  const [result, setResult] = useState<OptimizationResult | null>(null);
  const [error, setError] = useState<string | null>(null);
  const [running, setRunning] = useState(false);

  const observations = useMemo(() => {
    const parameters: number[][] = [];
    const responses: number[] = [];
    matrix.frequencies_hz.forEach((frequency, row) => {
      matrix.currents_ma.forEach((current, column) => {
        const value = matrix.cardiac_response_bpm[row]?.[column];
        if (Number.isFinite(value)) {
          parameters.push([frequency, current]);
          responses.push(value);
        }
      });
    });
    return { parameters, responses };
  }, [matrix]);

  async function runOptimization() {
    setRunning(true);
    setError(null);
    try {
      const next = await api.optimize({
        parameters: observations.parameters,
        responses: observations.responses,
        candidates: observations.parameters,
        maximize: false,
      });
      setResult(next);
    } catch (cause) {
      setError(cause instanceof Error ? cause.message : 'optimization failed');
    } finally {
      setRunning(false);
    }
  }

  return (
    <div className="grid grid-cols-1 gap-5 xl:grid-cols-[1fr_24rem]">
      <section className="scientific-panel rounded-xl p-6">
        <div className="flex flex-col gap-4 md:flex-row md:items-center md:justify-between">
          <div>
            <h2 className="text-xl font-medium text-slate-50">Bayesian optimization playground</h2>
            <p className="mt-2 max-w-3xl text-sm leading-6 text-slate-300">
              Fit a Gaussian-process surrogate to the demo dose-response observations and score
              candidate stimulation parameters by expected improvement. The current objective is
              minimization of heart-rate response.
            </p>
          </div>
          <button
            type="button"
            disabled={running}
            onClick={() => void runOptimization()}
            className="rounded-full bg-teal-300 px-5 py-2 font-medium text-slate-950 disabled:opacity-50"
          >
            {running ? 'Running…' : 'Propose next dose'}
          </button>
        </div>
        {error ? (
          <div className="mt-4 rounded-lg border border-red-400/30 p-3 text-red-200">{error}</div>
        ) : null}
        <div className="mt-6 grid gap-4 md:grid-cols-3">
          <MetricCard
            label="Observations"
            value={String(observations.responses.length)}
            detail="grid cells"
          />
          <MetricCard
            label="Observed minimum"
            value={`${Math.min(...observations.responses).toFixed(1)} bpm`}
            detail="minimum is target direction"
          />
          <MetricCard label="Candidate dimensions" value="2" detail="frequency Hz · current mA" />
        </div>
      </section>

      <aside className="scientific-panel h-fit rounded-xl p-5">
        <h3 className="text-lg font-medium text-slate-100">Proposal</h3>
        {result ? (
          <div className="mt-4 grid gap-3 font-mono text-sm">
            <div className="rounded-lg bg-teal-300 p-4 text-slate-950">
              {result.candidate[0]} Hz · {result.candidate[1]} mA
            </div>
            <div className="rounded-lg bg-slate-950/70 p-4 text-slate-300">
              predicted mean: {result.predicted_mean.toFixed(2)} bpm
              <br />
              uncertainty: {result.predicted_std.toFixed(2)}
              <br />
              acquisition: {result.acquisition.toExponential(3)}
            </div>
          </div>
        ) : (
          <p className="mt-4 text-sm text-slate-400">
            Run the optimizer to inspect the next proposed parameter pair.
          </p>
        )}
        <p className="mt-5 text-xs leading-5 text-slate-500">
          This sandbox evaluates dataset-derived response structure only. It is not connected to
          stimulation hardware and must not be used to choose human stimulation parameters.
        </p>
      </aside>
    </div>
  );
}
