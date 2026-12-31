import { useCallback, useEffect, useMemo, useState } from 'react';
import { api } from '../lib/api';
import { formatBytes } from '../lib/format';
import type { AnalysisJob, PennsieveHdf5File, PennsieveIndex } from '../types';

function statusClass(status: string): string {
  if (status === 'completed') return 'border-teal-300/40 bg-teal-300/10 text-teal-200';
  if (status === 'failed') return 'border-red-300/40 bg-red-300/10 text-red-200';
  if (status === 'running') return 'border-blue-300/40 bg-blue-300/10 text-blue-200';
  return 'border-amber-300/40 bg-amber-300/10 text-amber-200';
}

export function PennsieveOperations() {
  const [index, setIndex] = useState<PennsieveIndex | null>(null);
  const [files, setFiles] = useState<PennsieveHdf5File[]>([]);
  const [jobs, setJobs] = useState<AnalysisJob[]>([]);
  const [error, setError] = useState<string | null>(null);
  const [actionMessage, setActionMessage] = useState<string | null>(null);
  const [busy, setBusy] = useState(false);
  const [inputPath, setInputPath] = useState('');
  const [outputPath, setOutputPath] = useState('');
  const [targetRate, setTargetRate] = useState(5000);
  const [maxTrials, setMaxTrials] = useState('');
  const [force, setForce] = useState(false);

  const refresh = useCallback(async () => {
    const [indexResult, filesResult, jobsResult] = await Promise.allSettled([
      api.pennsieveIndex(),
      api.pennsieveHdf5Files(),
      api.jobs(),
    ]);
    if (indexResult.status === 'fulfilled') setIndex(indexResult.value);
    if (filesResult.status === 'fulfilled') {
      setFiles(filesResult.value);
      const first = filesResult.value[0];
      if (first) {
        const stem =
          first.path
            .split('/')
            .pop()
            ?.replace(/\.(hdf5|h5)$/i, '') ?? 'subject';
        setInputPath((current) => current || first.path);
        setOutputPath((current) => current || `/tmp/bios-companion-${stem}-canonical.h5`);
      }
    }
    if (jobsResult.status === 'fulfilled') setJobs(jobsResult.value);
  }, []);

  useEffect(() => {
    const initial = window.setTimeout(() => {
      void refresh().catch(() => undefined);
    }, 0);
    const timer = window.setInterval(() => {
      void refresh().catch(() => undefined);
    }, 3000);
    return () => {
      window.clearTimeout(initial);
      window.clearInterval(timer);
    };
  }, [refresh]);

  const activeCount = useMemo(
    () => jobs.filter((job) => job.status === 'queued' || job.status === 'running').length,
    [jobs],
  );

  async function rebuildIndex() {
    setBusy(true);
    try {
      const nextIndex = await api.rebuildPennsieveIndex();
      setIndex(nextIndex);
      setError(null);
      setActionMessage('shallow Pennsieve index rebuilt');
    } catch (cause) {
      setError(cause instanceof Error ? cause.message : 'failed to rebuild index');
    } finally {
      setBusy(false);
    }
  }

  async function startImport() {
    setBusy(true);
    try {
      const job = await api.createImportJob({
        input_path: inputPath,
        output_path: outputPath,
        target_rate_hz: targetRate,
        neural_channel: 'record1',
        ecg_column: 'processed_ecg',
        max_trials: maxTrials.trim() ? Number(maxTrials) : null,
        force,
      });
      setJobs((current) => [job, ...current.filter((item) => item.job_id !== job.job_id)]);
      setError(null);
      setActionMessage(`import job ${job.job_id.slice(0, 8)} queued`);
    } catch (cause) {
      setError(cause instanceof Error ? cause.message : 'failed to start import job');
    } finally {
      setBusy(false);
    }
  }

  async function cancelJob(jobId: string) {
    try {
      await api.cancelJob(jobId);
      await refresh();
    } catch (cause) {
      setError(cause instanceof Error ? cause.message : 'failed to cancel job');
    }
  }

  return (
    <section className="scientific-panel rounded-xl p-6">
      <div className="flex flex-col gap-4 lg:flex-row lg:items-start lg:justify-between">
        <div>
          <div className="font-mono text-xs tracking-wide text-teal-300 uppercase">
            Pennsieve index and import jobs
          </div>
          <h2 className="mt-2 text-xl font-medium text-slate-50">
            Shallow experiment index before large-array conversion
          </h2>
          <p className="mt-2 max-w-3xl text-sm leading-6 text-slate-300">
            The index reads HDF5 structure, attrs, shapes, column names, and tabular metadata
            without loading large neural arrays. Normalization jobs then convert selected source
            files in a background worker.
          </p>
        </div>
        <button
          type="button"
          disabled={busy}
          onClick={() => void rebuildIndex()}
          className="rounded-full border border-teal-300/50 px-4 py-2 text-sm text-teal-200 hover:bg-teal-300 hover:text-slate-950 disabled:opacity-50"
        >
          Rebuild index
        </button>
      </div>

      {error ? (
        <p className="mt-4 rounded border border-red-300/30 bg-red-300/10 p-3 text-sm text-red-100">
          {error}
        </p>
      ) : null}
      {actionMessage ? (
        <p className="mt-4 rounded border border-teal-300/30 bg-teal-300/10 p-3 text-sm text-teal-100">
          {actionMessage}
        </p>
      ) : null}

      <div className="mt-6 grid gap-5 xl:grid-cols-[1fr_1fr]">
        <div className="min-w-0 rounded-lg border border-slate-800 bg-slate-950/60 p-4">
          <div className="flex flex-wrap items-center justify-between gap-3">
            <h3 className="font-medium text-slate-100">Experiment index</h3>
            <span className="font-mono text-xs text-slate-500">
              {index
                ? `${index.subject_count} subjects · ${index.stimulation_count} stimulations`
                : 'not generated'}
            </span>
          </div>
          {index?.subjects.length ? (
            <div className="mt-4 overflow-x-auto">
              <table className="w-full min-w-[30rem] text-left font-mono text-xs">
                <thead className="text-slate-500">
                  <tr>
                    <th className="py-2 pr-3">subject</th>
                    <th className="py-2 pr-3">stim</th>
                    <th className="py-2 pr-3">frequency</th>
                    <th className="py-2 pr-3">current</th>
                    <th className="py-2 pr-3">size</th>
                  </tr>
                </thead>
                <tbody className="text-slate-300">
                  {index.subjects.map((subject) => (
                    <tr
                      key={`${subject.source_path}:${subject.subject_id}`}
                      className="border-t border-slate-800"
                    >
                      <td className="py-2 pr-3 text-teal-200">{subject.subject_id}</td>
                      <td className="py-2 pr-3">{subject.stimulation_count}</td>
                      <td className="py-2 pr-3">
                        {subject.frequency_range_hz
                          ? `${subject.frequency_range_hz.min}–${subject.frequency_range_hz.max} Hz`
                          : '—'}
                      </td>
                      <td className="py-2 pr-3">
                        {subject.current_range_ma
                          ? `${subject.current_range_ma.min}–${subject.current_range_ma.max} mA`
                          : '—'}
                      </td>
                      <td className="py-2 pr-3">{formatBytes(subject.file_size_bytes)}</td>
                    </tr>
                  ))}
                </tbody>
              </table>
            </div>
          ) : (
            <p className="mt-4 text-sm text-slate-400">
              Generate the index after caching metadata or subject HDF5 payloads. The operation is
              shallow and does not convert signal arrays.
            </p>
          )}
          <div className="mt-4 grid gap-2 font-mono text-[0.68rem] text-slate-500">
            <span>metadata tables: {index?.metadata_tables.length ?? 0}</span>
            <span>warnings: {index?.warnings.length ?? 0}</span>
          </div>
        </div>

        <div className="min-w-0 rounded-lg border border-slate-800 bg-slate-950/60 p-4">
          <div className="flex flex-wrap items-center justify-between gap-3">
            <h3 className="font-medium text-slate-100">Background import</h3>
            <span className="font-mono text-xs text-slate-500">{activeCount} active</span>
          </div>
          <div className="mt-4 grid gap-3">
            <label className="grid gap-1 text-xs text-slate-400">
              cached source HDF5
              <select
                value={inputPath}
                onChange={(event) => {
                  const next = event.target.value;
                  setInputPath(next);
                  const stem =
                    next
                      .split('/')
                      .pop()
                      ?.replace(/\.(hdf5|h5)$/i, '') ?? 'subject';
                  setOutputPath(`/tmp/bios-companion-${stem}-canonical.h5`);
                }}
                className="rounded border border-slate-700 bg-slate-900 px-3 py-2 text-sm text-slate-100"
              >
                {files.length ? null : <option value="">no cached subject files found</option>}
                {files.map((file) => (
                  <option key={file.path} value={file.path}>
                    {file.relative_path} · {formatBytes(file.file_size_bytes)}
                  </option>
                ))}
              </select>
            </label>
            <label className="grid gap-1 text-xs text-slate-400">
              input path
              <input
                value={inputPath}
                onChange={(event) => setInputPath(event.target.value)}
                className="rounded border border-slate-700 bg-slate-900 px-3 py-2 font-mono text-xs text-slate-100"
              />
            </label>
            <label className="grid gap-1 text-xs text-slate-400">
              canonical output HDF5
              <input
                value={outputPath}
                onChange={(event) => setOutputPath(event.target.value)}
                className="rounded border border-slate-700 bg-slate-900 px-3 py-2 font-mono text-xs text-slate-100"
              />
            </label>
            <div className="grid gap-3 sm:grid-cols-2">
              <label className="grid gap-1 text-xs text-slate-400">
                target rate Hz
                <input
                  type="number"
                  min={1}
                  value={targetRate}
                  onChange={(event) => setTargetRate(Number(event.target.value))}
                  className="rounded border border-slate-700 bg-slate-900 px-3 py-2 text-sm text-slate-100"
                />
              </label>
              <label className="grid gap-1 text-xs text-slate-400">
                max trials (smoke test)
                <input
                  value={maxTrials}
                  onChange={(event) => setMaxTrials(event.target.value)}
                  placeholder="all"
                  className="rounded border border-slate-700 bg-slate-900 px-3 py-2 text-sm text-slate-100"
                />
              </label>
            </div>
            <label className="flex items-center gap-2 text-xs text-slate-400">
              <input
                type="checkbox"
                checked={force}
                onChange={(event) => setForce(event.target.checked)}
              />
              overwrite existing output
            </label>
            <button
              type="button"
              disabled={busy || !inputPath || !outputPath}
              onClick={() => void startImport()}
              className="w-fit rounded-full bg-teal-300 px-4 py-2 text-sm font-medium text-slate-950 disabled:opacity-50"
            >
              Start import job
            </button>
          </div>

          <div className="mt-5 grid gap-3">
            {jobs.slice(0, 5).map((job) => {
              const progress = job.progress_total ? job.progress_completed / job.progress_total : 0;
              return (
                <article key={job.job_id} className="rounded-lg border border-slate-800 p-3">
                  <div className="flex flex-wrap items-center justify-between gap-2">
                    <span className="font-mono text-xs text-slate-300">
                      {job.job_id.length <= 12 ? job.job_id : job.job_id.slice(0, 8)} · {job.kind}
                    </span>
                    <span
                      className={`rounded-full border px-2 py-0.5 font-mono text-[0.65rem] ${statusClass(job.status)}`}
                    >
                      {job.status}
                    </span>
                  </div>
                  <div className="mt-3 h-1.5 overflow-hidden rounded bg-slate-800">
                    <div
                      className="h-full bg-teal-300 transition-all"
                      style={{ width: `${Math.round(progress * 100)}%` }}
                    />
                  </div>
                  <p className="mt-2 font-mono text-[0.68rem] text-slate-500">
                    {job.progress_completed}/{job.progress_total} · {job.message}
                  </p>
                  <p className="mt-1 truncate font-mono text-[0.68rem] text-slate-500">
                    {job.output_path}
                  </p>
                  {job.error ? (
                    <p className="mt-2 max-h-20 overflow-auto rounded bg-red-950/40 p-2 font-mono text-[0.65rem] whitespace-pre-wrap text-red-100">
                      {job.error}
                    </p>
                  ) : null}
                  {job.status === 'queued' ? (
                    <button
                      type="button"
                      onClick={() => void cancelJob(job.job_id)}
                      className="mt-2 rounded-full border border-slate-600 px-3 py-1 text-xs text-slate-300"
                    >
                      Cancel queued job
                    </button>
                  ) : null}
                </article>
              );
            })}
            {!jobs.length ? (
              <p className="text-sm text-slate-400">
                No import jobs yet. Use a small max-trials limit for the first source-file smoke
                test.
              </p>
            ) : null}
          </div>
        </div>
      </div>
    </section>
  );
}
