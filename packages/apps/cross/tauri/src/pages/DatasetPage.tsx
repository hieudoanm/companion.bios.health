import { MetricCard } from '../components/MetricCard';
import { PennsieveOperations } from '../components/PennsieveOperations';
import { api } from '../lib/api';
import { formatBytes } from '../lib/format';
import type { DatasetManifest, PennsieveCacheStatus, TrialSource, TrialSummary } from '../types';

interface DatasetPageProps {
  datasets: DatasetManifest[];
  trials: TrialSummary[];
  source: TrialSource;
  cache: PennsieveCacheStatus;
}

export function DatasetPage({ datasets, trials, source, cache }: DatasetPageProps) {
  const subjects = new Set(trials.map((trial) => trial.subject_id)).size;
  const frequencies = new Set(trials.map((trial) => trial.frequency_hz)).size;
  const currents = new Set(trials.map((trial) => trial.current_ma)).size;
  const strongest = trials.reduce(
    (best, trial) => (trial.ecg_analysis.delta_bpm < best.ecg_analysis.delta_bpm ? trial : best),
    trials[0],
  );

  return (
    <div className="grid gap-5">
      <div className="grid gap-4 md:grid-cols-4">
        <MetricCard
          label="Demo trials"
          value={String(trials.length)}
          detail="deterministic synthetic grid"
        />
        <MetricCard label="Subjects" value={String(subjects)} detail="two synthetic cohorts" />
        <MetricCard label="Frequencies" value={String(frequencies)} detail="Hz levels" />
        <MetricCard label="Currents" value={String(currents)} detail="mA levels" />
      </div>

      {datasets.map((dataset) => (
        <section key={dataset.id} className="scientific-panel rounded-xl p-6">
          <div className="flex flex-col gap-4 lg:flex-row lg:items-start lg:justify-between">
            <div>
              <div className="font-mono text-xs tracking-wide text-teal-300 uppercase">
                Source dataset manifest
              </div>
              <h2 className="mt-2 text-2xl font-medium text-slate-50">{dataset.title}</h2>
              <p className="mt-3 max-w-4xl text-sm leading-6 text-slate-300">
                {dataset.description}
              </p>
            </div>
            <a
              className="rounded-full border border-teal-300/50 px-4 py-2 text-sm text-teal-200 hover:bg-teal-300 hover:text-slate-950"
              href={dataset.url}
              target="_blank"
              rel="noreferrer"
            >
              View source dataset
            </a>
          </div>
          <dl className="mt-6 grid gap-4 text-sm md:grid-cols-3">
            <div>
              <dt className="text-slate-500">License</dt>
              <dd className="mt-1 text-slate-200">{dataset.license}</dd>
            </div>
            <div>
              <dt className="text-slate-500">DOI</dt>
              <dd className="mt-1 font-mono text-slate-200">{dataset.doi}</dd>
            </div>
            <div>
              <dt className="text-slate-500">Species / subjects</dt>
              <dd className="mt-1 text-slate-200">
                {dataset.species} / {dataset.subjects}
              </dd>
            </div>
          </dl>
          <p className="mt-6 rounded-lg border border-amber-300/20 bg-amber-300/10 p-4 text-sm leading-6 text-amber-100">
            {dataset.citation}
          </p>
        </section>
      ))}

      {strongest ? (
        <section className="scientific-panel rounded-xl p-6">
          <h2 className="text-xl font-medium text-slate-50">Largest demo cardiac response</h2>
          <p className="mt-3 text-sm leading-6 text-slate-300">
            {strongest.trial_id}: {strongest.ecg_analysis.delta_bpm.toFixed(1)} bpm change at{' '}
            {strongest.frequency_hz} Hz and {strongest.current_ma} mA. This is synthetic development
            data; it demonstrates the analysis path and is not experimental evidence.
          </p>
        </section>
      ) : null}

      <section className="scientific-panel rounded-xl p-6">
        <div className="grid gap-5 lg:grid-cols-[1fr_26rem]">
          <div>
            <div className="font-mono text-xs tracking-wide text-teal-300 uppercase">
              Pennsieve acquisition cache
            </div>
            <h2 className="mt-2 text-xl font-medium text-slate-50">
              {cache.populated ? 'Metadata cache populated' : 'Metadata cache not populated'}
            </h2>
            <p className="mt-2 max-w-3xl text-sm leading-6 text-slate-300">
              Recursive inventory and conservative downloads use the public Pennsieve Discover API.
              Metadata and documentation are small enough for routine local caching; the two
              multi-gigabyte neural data payloads require an explicit opt-in.
            </p>
            <dl className="mt-4 grid gap-3 font-mono text-xs text-slate-400 sm:grid-cols-3">
              <div>
                <dt className="text-slate-500">files cached</dt>
                <dd className="mt-1 text-lg text-teal-200">{cache.file_count}</dd>
              </div>
              <div>
                <dt className="text-slate-500">cached bytes</dt>
                <dd className="mt-1 text-lg text-teal-200">{formatBytes(cache.total_bytes)}</dd>
              </div>
              <div>
                <dt className="text-slate-500">dataset/version</dt>
                <dd className="mt-1 text-lg text-teal-200">
                  {cache.dataset_id}/v{cache.version_id}
                </dd>
              </div>
            </dl>
          </div>
          <div className="min-w-0 rounded-lg border border-slate-800 bg-slate-950/70 p-4">
            <div className="mb-2 font-mono text-xs text-slate-500">acquire metadata</div>
            <pre className="overflow-x-auto text-xs leading-6 text-teal-100">{`cd packages/libs/python/biosdata
uv run biosdata-pennsieve inventory
uv run biosdata-pennsieve download`}</pre>
            <div className="mt-3 mb-2 font-mono text-xs text-slate-500">
              explicit large-data opt-in
            </div>
            <pre className="overflow-x-auto text-xs leading-6 text-amber-100">{`uv run biosdata-pennsieve download --include-large`}</pre>
            <div className="mt-3 mb-2 font-mono text-xs text-slate-500">
              normalize a subject HDF5
            </div>
            <pre className="overflow-x-auto text-xs leading-6 text-sky-100">{`uv run biosdata-import-pennsieve \
  ~/.cache/bios-companion/pennsieve-349/version-1/raw/files/primary/sub-2/subject-2.hdf5 \
  /tmp/subject-2-5khz.h5 --target-rate 5000`}</pre>
            <p className="mt-3 font-mono text-[0.68rem] break-all text-slate-500">
              {cache.cache_dir}
            </p>
          </div>
        </div>
      </section>

      <PennsieveOperations />

      <section className="scientific-panel rounded-xl p-6">
        <div className="flex flex-col gap-4 md:flex-row md:items-center md:justify-between">
          <div>
            <div className="font-mono text-xs tracking-wide text-teal-300 uppercase">
              Local data source
            </div>
            <h2 className="mt-2 text-xl font-medium text-slate-50">
              {source.kind === 'hdf5' ? 'HDF5 trial store' : 'Synthetic trial generator'}
            </h2>
            <p className="mt-2 max-w-3xl font-mono text-xs break-all text-slate-400">
              {source.detail} · {source.trial_count} trials loaded
            </p>
          </div>
          <div className="flex shrink-0 flex-wrap gap-2">
            <a
              href={api.exportUrl('/api/export/trials.csv')}
              className="rounded-full bg-teal-300 px-4 py-2 text-sm font-medium text-slate-950"
            >
              Download trial CSV
            </a>
            <a
              href={api.exportUrl('/api/export/report.json')}
              className="rounded-full border border-slate-600 px-4 py-2 text-sm text-slate-300 hover:border-teal-300 hover:text-teal-200"
            >
              Download JSON report
            </a>
            <a
              href={api.exportUrl('/api/export/report.svg')}
              className="rounded-full border border-slate-600 px-4 py-2 text-sm text-slate-300 hover:border-teal-300 hover:text-teal-200"
            >
              SVG report
            </a>
            <a
              href={api.exportUrl('/api/export/report.pdf')}
              className="rounded-full border border-slate-600 px-4 py-2 text-sm text-slate-300 hover:border-teal-300 hover:text-teal-200"
            >
              PDF report
            </a>
          </div>
        </div>
      </section>
    </div>
  );
}
