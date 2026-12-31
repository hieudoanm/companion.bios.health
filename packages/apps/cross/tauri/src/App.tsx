import { useEffect, useState } from 'react';
import { api } from './lib/api';
import type {
  DatasetManifest,
  DoseResponseMatrix,
  PennsieveCacheStatus,
  TrialSource,
  TrialSummary,
} from './types';
import { BenchmarkPage } from './pages/BenchmarkPage';
import { DatasetPage } from './pages/DatasetPage';
import { DoseResponsePage } from './pages/DoseResponsePage';
import { MethodsPage } from './pages/MethodsPage';
import { OptimizerPage } from './pages/OptimizerPage';
import { SignalsPage } from './pages/SignalsPage';

type View = 'dataset' | 'signals' | 'dose' | 'optimizer' | 'benchmarks' | 'methods';

const navigation: Array<{ id: View; label: string }> = [
  { id: 'dataset', label: 'Dataset' },
  { id: 'signals', label: 'Signals' },
  { id: 'dose', label: 'Dose response' },
  { id: 'optimizer', label: 'Optimizer' },
  { id: 'benchmarks', label: 'Benchmarks' },
  { id: 'methods', label: 'Methods' },
];

export default function App() {
  const [view, setView] = useState<View>('dataset');
  const [datasets, setDatasets] = useState<DatasetManifest[]>([]);
  const [trials, setTrials] = useState<TrialSummary[]>([]);
  const [matrix, setMatrix] = useState<DoseResponseMatrix | null>(null);
  const [source, setSource] = useState<TrialSource | null>(null);
  const [cache, setCache] = useState<PennsieveCacheStatus | null>(null);
  const [selectedTrialId, setSelectedTrialId] = useState('');
  const [loading, setLoading] = useState(true);
  const [error, setError] = useState<string | null>(null);

  useEffect(() => {
    let cancelled = false;
    async function load() {
      try {
        const [nextDatasets, nextTrials, nextMatrix, nextSource, nextCache] = await Promise.all([
          api.datasets(),
          api.trials(),
          api.doseResponse(),
          api.source(),
          api.pennsieveCache(),
        ]);
        if (cancelled) return;
        setDatasets(nextDatasets);
        setTrials(nextTrials);
        setMatrix(nextMatrix);
        setSource(nextSource);
        setCache(nextCache);
        setSelectedTrialId(nextTrials[0]?.trial_id ?? '');
        setError(null);
      } catch (cause) {
        if (!cancelled) {
          setError(cause instanceof Error ? cause.message : 'failed to load local API');
        }
      } finally {
        if (!cancelled) setLoading(false);
      }
    }
    void load();
    return () => {
      cancelled = true;
    };
  }, []);

  return (
    <div className="mx-auto min-h-screen max-w-7xl px-5 py-6">
      <header className="mb-6 flex flex-col gap-5 lg:flex-row lg:items-end lg:justify-between">
        <div>
          <div className="mb-2 font-mono text-xs tracking-[0.3em] text-zinc-300 uppercase">
            Local-first neural dosing workbench
          </div>
          <div className="flex items-center gap-3">
            <img
              src="/logo.svg"
              alt=""
              className="h-11 w-11 rounded-xl grayscale"
              aria-hidden="true"
            />
            <h1 className="text-3xl font-semibold tracking-tight text-zinc-50">BIOS Companion</h1>
          </div>
          <p className="mt-2 max-w-3xl text-sm leading-6 text-zinc-400">
            Independent research software for inspecting vagus-nerve stimulation, cardiac response,
            neural biomarkers, and dose-response optimization. Not a medical device.
          </p>
        </div>
        <nav className="flex flex-wrap gap-2" aria-label="Primary">
          {navigation.map((item) => (
            <button
              key={item.id}
              type="button"
              onClick={() => setView(item.id)}
              className={`rounded-full border px-4 py-2 text-sm transition ${
                view === item.id
                  ? 'border-zinc-300 bg-zinc-300 text-zinc-950'
                  : 'border-zinc-700 bg-zinc-950/60 text-zinc-300 hover:border-zinc-500'
              }`}
            >
              {item.label}
            </button>
          ))}
        </nav>
      </header>

      {loading ? (
        <main className="scientific-panel rounded-xl p-8 text-zinc-300">Loading local API…</main>
      ) : error ? (
        <main className="scientific-panel border-error/30 bg-error/10 rounded-xl p-8">
          <h2 className="text-error text-lg font-medium">Local API unavailable</h2>
          <p className="mt-2 text-sm text-zinc-300">{error}</p>
          <pre className="mt-4 overflow-x-auto rounded-lg bg-zinc-950 p-4 text-sm text-zinc-200">
            cd packages/server/api && uv sync --group dev && uv run bios-api
          </pre>
        </main>
      ) : (
        <main>
          {view === 'dataset' && source && cache ? (
            <DatasetPage datasets={datasets} trials={trials} source={source} cache={cache} />
          ) : null}
          {view === 'signals' ? (
            <SignalsPage
              trials={trials}
              selectedTrialId={selectedTrialId}
              onSelectTrial={setSelectedTrialId}
              onOpenMethods={() => setView('methods')}
            />
          ) : null}
          {view === 'dose' && matrix ? (
            <DoseResponsePage matrix={matrix} onOpenMethods={() => setView('methods')} />
          ) : null}
          {view === 'optimizer' && matrix ? <OptimizerPage matrix={matrix} /> : null}
          {view === 'benchmarks' ? <BenchmarkPage /> : null}
          {view === 'methods' ? <MethodsPage /> : null}
        </main>
      )}
    </div>
  );
}
