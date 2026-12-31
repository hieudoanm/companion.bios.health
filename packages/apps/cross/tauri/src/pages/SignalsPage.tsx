import { useEffect, useState } from 'react';
import { MetricCard } from '../components/MetricCard';
import { SignalTrace } from '../components/SignalTrace';
import { TrialSelector } from '../components/TrialSelector';
import { formatPercent, formatSigned } from '../lib/format';
import { api } from '../lib/api';
import type { TrialDetail, TrialSummary } from '../types';

const neuralTraceDash = [7, 5];

interface SignalsPageProps {
  trials: TrialSummary[];
  selectedTrialId: string;
  onSelectTrial: (trialId: string) => void;
  onOpenMethods: () => void;
}

export function SignalsPage({
  trials,
  selectedTrialId,
  onSelectTrial,
  onOpenMethods,
}: SignalsPageProps) {
  const [detail, setDetail] = useState<TrialDetail | null>(null);
  const [error, setError] = useState<string | null>(null);

  useEffect(() => {
    let cancelled = false;
    if (!selectedTrialId) return;
    api
      .trial(selectedTrialId)
      .then((nextDetail) => {
        if (!cancelled) {
          setDetail(nextDetail);
          setError(null);
        }
      })
      .catch((cause: unknown) => {
        if (!cancelled) setError(cause instanceof Error ? cause.message : 'failed to load trial');
      });
    return () => {
      cancelled = true;
    };
  }, [selectedTrialId]);

  const hasProvenance = detail
    ? [
        detail.stimulation_duration_s,
        detail.pulse_width_us,
        detail.polarity,
        detail.stim_shape,
        detail.neural_channel,
        detail.ecg_column,
        detail.source_trial_id,
        detail.source_ecg_sample_rate_hz,
        detail.source_neural_sample_rate_hz,
      ].some((value) => value !== null && value !== undefined)
    : false;

  return (
    <div className="grid gap-5">
      <div className="scientific-panel rounded-xl p-4">
        <TrialSelector trials={trials} selectedTrialId={selectedTrialId} onChange={onSelectTrial} />
      </div>
      {error ? (
        <div className="border-error/30 bg-error/10 text-error rounded-xl border p-4">{error}</div>
      ) : null}
      {!detail ? (
        <div className="scientific-panel rounded-xl p-8 text-zinc-300">Loading trial…</div>
      ) : (
        <>
          <div className="grid gap-4 md:grid-cols-4">
            <MetricCard
              label="Heart-rate response"
              value={`${formatSigned(detail.ecg_analysis.delta_bpm)} bpm`}
              detail={formatPercent(detail.ecg_analysis.relative_delta)}
            />
            <MetricCard
              label="Pre / post rate"
              value={`${detail.ecg_analysis.pre_rate_bpm.toFixed(0)} → ${detail.ecg_analysis.post_rate_bpm.toFixed(0)}`}
              detail="bpm"
            />
            <MetricCard
              label="Evoked amplitude"
              value={detail.neural_analysis.amplitude.toFixed(2)}
              detail={`latency ${detail.neural_analysis.latency_ms.toFixed(1)} ms`}
            />
            <MetricCard
              label="R peaks"
              value={String(detail.ecg_analysis.peak_count)}
              detail={
                detail.downsampled ? 'traces downsampled for display' : 'full display resolution'
              }
            />
          </div>
          {hasProvenance ? (
            <section className="scientific-panel rounded-xl p-5">
              <div className="flex flex-wrap items-center justify-between gap-3">
                <div className="font-mono text-xs tracking-wide text-zinc-300 uppercase">
                  Trial provenance and stimulation parameters
                </div>
                <button
                  type="button"
                  onClick={onOpenMethods}
                  className="rounded-full border border-zinc-300/40 px-3 py-1 text-xs text-zinc-200 hover:bg-zinc-300 hover:text-zinc-950"
                >
                  Interpretation guide
                </button>
              </div>
              <dl className="mt-4 grid gap-3 font-mono text-xs text-zinc-400 sm:grid-cols-2 lg:grid-cols-4">
                <div>
                  <dt className="text-zinc-500">train duration</dt>
                  <dd className="mt-1 text-sm text-zinc-200">
                    {detail.stimulation_duration_s?.toFixed(1) ?? '—'} s
                  </dd>
                </div>
                <div>
                  <dt className="text-zinc-500">pulse width</dt>
                  <dd className="mt-1 text-sm text-zinc-200">
                    {detail.pulse_width_us?.toFixed(0) ?? '—'} µs
                  </dd>
                </div>
                <div>
                  <dt className="text-zinc-500">polarity / shape</dt>
                  <dd className="mt-1 text-sm text-zinc-200">
                    {detail.polarity ?? '—'} · {detail.stim_shape ?? '—'}
                  </dd>
                </div>
                <div>
                  <dt className="text-zinc-500">neural / ECG channel</dt>
                  <dd className="mt-1 text-sm text-zinc-200">
                    {detail.neural_channel ?? 'synthetic'} · {detail.ecg_column ?? 'synthetic'}
                  </dd>
                </div>
                <div>
                  <dt className="text-zinc-500">source rates</dt>
                  <dd className="mt-1 text-sm text-zinc-200">
                    ECG {detail.source_ecg_sample_rate_hz?.toFixed(0) ?? '—'} Hz · neural{' '}
                    {detail.source_neural_sample_rate_hz?.toFixed(0) ?? '—'} Hz
                  </dd>
                </div>
                <div className="sm:col-span-2 lg:col-span-3">
                  <dt className="text-zinc-500">source trial</dt>
                  <dd className="mt-1 text-sm break-all text-zinc-200">
                    {detail.source_trial_id ?? 'deterministic synthetic trial'}
                  </dd>
                </div>
              </dl>
            </section>
          ) : null}
          <SignalTrace
            title="ECG"
            time={detail.time_s}
            values={detail.ecg}
            color="#f4f4f5"
            unit="a.u."
            stimulationOnsetS={detail.stimulation_onset_s}
            syncKey="trial-signals"
            rPeakTimesS={detail.r_peak_times_s}
          />
          <SignalTrace
            title="Vagus nerve recording"
            time={detail.time_s}
            values={detail.neural}
            color="#a1a1aa"
            unit="a.u."
            dash={neuralTraceDash}
            stimulationOnsetS={detail.stimulation_onset_s}
            syncKey="trial-signals"
          />
        </>
      )}
    </div>
  );
}
