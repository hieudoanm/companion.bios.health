import { useEffect, useMemo, useState } from 'react';
import { EpisodeChart } from '../components/EpisodeChart';
import { MetricCard } from '../components/MetricCard';
import { api } from '../lib/api';
import type {
  DoseResponseMatrix,
  ExperimentSummary,
  OptimizationEpisode,
  OptimizationResult,
} from '../types';

interface OptimizerPageProps {
  matrix: DoseResponseMatrix;
}

function summaryFromEpisode(episode: OptimizationEpisode): ExperimentSummary {
  return {
    experiment_id: episode.experiment_id,
    created_at: episode.created_at,
    kind: 'gp-expected-improvement',
    status: episode.status,
    budget: episode.budget,
    seed: episode.seed,
    best_response_bpm: episode.best_response_bpm,
    best_frequency_hz: episode.best_frequency_hz,
    best_current_ma: episode.best_current_ma,
    final_regret_bpm: episode.final_regret_bpm,
  };
}

export function OptimizerPage({ matrix }: OptimizerPageProps) {
  const [result, setResult] = useState<OptimizationResult | null>(null);
  const [episode, setEpisode] = useState<OptimizationEpisode | null>(null);
  const [experiments, setExperiments] = useState<ExperimentSummary[]>([]);
  const [error, setError] = useState<string | null>(null);
  const [experimentError, setExperimentError] = useState<string | null>(null);
  const [running, setRunning] = useState(false);
  const [runningEpisode, setRunningEpisode] = useState(false);
  const [seed, setSeed] = useState(42);
  const [budget, setBudget] = useState(8);

  const observations = useMemo(() => {
    const parameters: number[][] = [];
    const responses: number[] = [];
    matrix.frequencies_hz.forEach((frequency, row) => {
      matrix.currents_ma.forEach((current, column) => {
        const value = matrix.cardiac_response_bpm[row]?.[column];
        if (typeof value === 'number' && Number.isFinite(value)) {
          parameters.push([frequency, current]);
          responses.push(value);
        }
      });
    });
    return { parameters, responses };
  }, [matrix]);

  useEffect(() => {
    let cancelled = false;
    api
      .experiments()
      .then(async (items) => {
        if (cancelled) return;
        setExperiments(items);
        if (items[0]) {
          const detail = await api.experiment(items[0].experiment_id);
          if (!cancelled) setEpisode(detail);
        }
      })
      .catch((cause: unknown) => {
        if (!cancelled) {
          setExperimentError(
            cause instanceof Error ? cause.message : 'failed to load experiment journal',
          );
        }
      });
    return () => {
      cancelled = true;
    };
  }, []);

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

  async function openExperiment(experimentId: string) {
    setExperimentError(null);
    try {
      setEpisode(await api.experiment(experimentId));
    } catch (cause) {
      setExperimentError(cause instanceof Error ? cause.message : 'failed to open experiment');
    }
  }

  async function runExperimentEpisode() {
    setRunningEpisode(true);
    setExperimentError(null);
    try {
      const next = await api.runExperiment({ budget, seed, maximize: false });
      setEpisode(next);
      setExperiments((items) => [
        summaryFromEpisode(next),
        ...items.filter((item) => item.experiment_id !== next.experiment_id),
      ]);
      setSeed((value) => value + 1);
    } catch (cause) {
      setExperimentError(cause instanceof Error ? cause.message : 'experiment failed');
    } finally {
      setRunningEpisode(false);
    }
  }

  return (
    <div className="grid grid-cols-1 gap-5 xl:grid-cols-[1fr_24rem]">
      <div className="grid min-w-0 gap-5">
        <section className="scientific-panel rounded-xl p-6">
          <div className="flex flex-col gap-4 md:flex-row md:items-center md:justify-between">
            <div>
              <h2 className="text-xl font-medium text-slate-50">
                Bayesian optimization playground
              </h2>
              <p className="mt-2 max-w-3xl text-sm leading-6 text-slate-300">
                Fit a Gaussian-process surrogate to the local dose-response observations and score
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
              detail="finite grid cells"
            />
            <MetricCard
              label="Observed minimum"
              value={`${Math.min(...observations.responses).toFixed(1)} bpm`}
              detail="minimum is target direction"
            />
            <MetricCard label="Candidate dimensions" value="2" detail="frequency Hz · current mA" />
          </div>
        </section>

        {episode ? (
          <>
            <section className="scientific-panel rounded-xl p-5">
              <div className="flex flex-col gap-3 md:flex-row md:items-end md:justify-between">
                <div>
                  <div className="font-mono text-xs tracking-wide text-teal-300 uppercase">
                    Persistent offline episode
                  </div>
                  <h3 className="mt-2 text-lg font-medium text-slate-100">
                    {episode.experiment_id}
                  </h3>
                  <p className="mt-1 text-xs text-slate-400">
                    seed {episode.seed ?? 'unseeded'} · {episode.status} · {episode.created_at}
                  </p>
                </div>
                <a
                  href={api.exportUrl(`/api/experiments/${episode.experiment_id}/steps.csv`)}
                  className="w-fit rounded-full border border-slate-600 px-4 py-2 text-sm text-slate-300 hover:border-teal-300 hover:text-teal-200"
                >
                  Download steps CSV
                </a>
              </div>
              <div className="mt-5 grid gap-4 md:grid-cols-3">
                <MetricCard
                  label="Best oracle response"
                  value={`${episode.best_response_bpm.toFixed(1)} bpm`}
                  detail={`${episode.best_frequency_hz} Hz · ${episode.best_current_ma} mA`}
                />
                <MetricCard
                  label="Evaluations to best"
                  value={String(episode.evaluations_to_best)}
                  detail={`${episode.budget}-evaluation budget`}
                />
                <MetricCard
                  label="Final regret"
                  value={`${episode.final_regret_bpm.toFixed(2)} bpm`}
                  detail="zero means optimum found"
                />
              </div>
            </section>
            <EpisodeChart steps={episode.steps} />
            <section className="scientific-panel min-w-0 overflow-hidden rounded-xl p-5">
              <h3 className="text-lg font-medium text-slate-100">Prediction trace</h3>
              <div className="mt-4 overflow-x-auto">
                <table className="w-full min-w-[54rem] text-left text-sm">
                  <thead className="text-xs tracking-wide text-slate-500 uppercase">
                    <tr>
                      <th className="py-2 pr-4">Step</th>
                      <th className="py-2 pr-4">Parameters</th>
                      <th className="py-2 pr-4">Oracle response</th>
                      <th className="py-2 pr-4">Predicted mean</th>
                      <th className="py-2 pr-4">Uncertainty</th>
                      <th className="py-2 pr-4">Acquisition</th>
                      <th className="py-2 pr-4">Regret</th>
                    </tr>
                  </thead>
                  <tbody className="divide-y divide-slate-800">
                    {episode.steps.map((step) => (
                      <tr key={step.step}>
                        <td className="py-3 pr-4 font-mono text-teal-200">#{step.step}</td>
                        <td className="py-3 pr-4 font-mono text-slate-300">
                          {step.frequency_hz} Hz · {step.current_ma} mA
                        </td>
                        <td className="py-3 pr-4 font-mono text-slate-100">
                          {step.response_bpm.toFixed(2)} bpm
                        </td>
                        <td className="py-3 pr-4 font-mono text-slate-300">
                          {step.predicted_mean_bpm?.toFixed(2) ?? 'initial'}
                        </td>
                        <td className="py-3 pr-4 font-mono text-slate-300">
                          {step.predicted_std_bpm?.toFixed(2) ?? '—'}
                        </td>
                        <td className="py-3 pr-4 font-mono text-slate-300">
                          {step.acquisition?.toExponential(2) ?? '—'}
                        </td>
                        <td className="py-3 pr-4 font-mono text-slate-300">
                          {step.simple_regret_bpm.toFixed(2)}
                        </td>
                      </tr>
                    ))}
                  </tbody>
                </table>
              </div>
            </section>
          </>
        ) : (
          <section className="scientific-panel rounded-xl p-6 text-sm text-slate-300">
            No persistent optimization episode is available yet. Run a seeded offline episode to
            populate the local experiment journal.
          </section>
        )}
      </div>

      <aside className="grid h-fit gap-5">
        <section className="scientific-panel rounded-xl p-5">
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
        </section>

        <section className="scientific-panel rounded-xl p-5">
          <h3 className="text-lg font-medium text-slate-100">Run offline episode</h3>
          <div className="mt-4 grid grid-cols-2 gap-3">
            <label className="grid gap-1 text-xs text-slate-400">
              seed
              <input
                type="number"
                min="0"
                value={seed}
                onChange={(event) => setSeed(Math.max(0, Number(event.target.value) || 0))}
                className="rounded-lg border border-slate-700 bg-slate-950 px-3 py-2 font-mono text-sm text-slate-100"
              />
            </label>
            <label className="grid gap-1 text-xs text-slate-400">
              budget
              <select
                value={budget}
                onChange={(event) => setBudget(Number(event.target.value))}
                className="rounded-lg border border-slate-700 bg-slate-950 px-3 py-2 font-mono text-sm text-slate-100"
              >
                {[6, 8, 12].map((value) => (
                  <option key={value} value={value}>
                    {value}
                  </option>
                ))}
              </select>
            </label>
          </div>
          <button
            type="button"
            disabled={runningEpisode}
            onClick={() => void runExperimentEpisode()}
            className="mt-4 w-full rounded-full bg-teal-300 px-4 py-2 text-sm font-medium text-slate-950 disabled:opacity-50"
          >
            {runningEpisode ? 'Running episode…' : 'Run and persist episode'}
          </button>
          {experimentError ? (
            <p className="mt-3 rounded-lg border border-red-400/30 p-3 text-xs text-red-200">
              {experimentError}
            </p>
          ) : null}
        </section>

        <section className="scientific-panel rounded-xl p-5">
          <h3 className="text-lg font-medium text-slate-100">Experiment journal</h3>
          {experiments.length ? (
            <ol className="mt-4 grid max-h-96 gap-2 overflow-y-auto pr-1">
              {experiments.map((item) => (
                <li key={item.experiment_id}>
                  <button
                    type="button"
                    onClick={() => void openExperiment(item.experiment_id)}
                    className={`w-full rounded-lg border p-3 text-left font-mono text-xs transition ${
                      episode?.experiment_id === item.experiment_id
                        ? 'border-teal-300/60 bg-teal-300/10 text-teal-100'
                        : 'border-slate-800 bg-slate-950/60 text-slate-300 hover:border-slate-600'
                    }`}
                  >
                    <div className="flex justify-between gap-3">
                      <span>seed {item.seed ?? '—'}</span>
                      <span>{item.budget} eval</span>
                    </div>
                    <div className="mt-1 truncate">{item.experiment_id}</div>
                    <div className="mt-1 text-slate-500">
                      best {item.best_response_bpm.toFixed(1)} bpm · regret{' '}
                      {item.final_regret_bpm.toFixed(2)}
                    </div>
                  </button>
                </li>
              ))}
            </ol>
          ) : (
            <p className="mt-4 text-sm text-slate-400">The local experiment journal is empty.</p>
          )}
        </section>
      </aside>
    </div>
  );
}
