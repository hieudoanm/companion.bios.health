import { useEffect, useState } from 'react';
import { MetricCard } from '../components/MetricCard';
import { SignalTrace } from '../components/SignalTrace';
import { TrialSelector } from '../components/TrialSelector';
import { formatPercent, formatSigned } from '../lib/format';
import { api } from '../lib/api';
import type { TrialDetail, TrialSummary } from '../types';

interface SignalsPageProps {
  trials: TrialSummary[];
  selectedTrialId: string;
  onSelectTrial: (trialId: string) => void;
}

export function SignalsPage({ trials, selectedTrialId, onSelectTrial }: SignalsPageProps) {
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

  return (
    <div className="grid gap-5">
      <div className="scientific-panel rounded-xl p-4">
        <TrialSelector trials={trials} selectedTrialId={selectedTrialId} onChange={onSelectTrial} />
      </div>
      {error ? (
        <div className="rounded-xl border border-red-400/30 p-4 text-red-200">{error}</div>
      ) : null}
      {!detail ? (
        <div className="scientific-panel rounded-xl p-8 text-slate-300">Loading trial…</div>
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
          <SignalTrace
            title="ECG"
            time={detail.time_s}
            values={detail.ecg}
            color="#2dd4bf"
            unit="a.u."
            stimulationOnsetS={detail.stimulation_onset_s}
          />
          <SignalTrace
            title="Vagus nerve recording"
            time={detail.time_s}
            values={detail.neural}
            color="#93c5fd"
            unit="a.u."
            stimulationOnsetS={detail.stimulation_onset_s}
          />
        </>
      )}
    </div>
  );
}
