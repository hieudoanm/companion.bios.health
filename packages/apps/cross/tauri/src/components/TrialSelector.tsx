import type { TrialSummary } from '../types';

interface TrialSelectorProps {
  trials: TrialSummary[];
  selectedTrialId: string;
  onChange: (trialId: string) => void;
}

export function TrialSelector({ trials, selectedTrialId, onChange }: TrialSelectorProps) {
  return (
    <label className="flex flex-col gap-2 text-sm text-slate-300">
      Trial
      <select
        className="rounded-lg border border-slate-700 bg-slate-950 px-3 py-2 font-mono text-slate-100"
        value={selectedTrialId}
        onChange={(event) => onChange(event.target.value)}
      >
        {trials.map((trial) => (
          <option key={trial.trial_id} value={trial.trial_id}>
            {trial.subject_id} · {trial.frequency_hz} Hz · {trial.current_ma} mA
          </option>
        ))}
      </select>
    </label>
  );
}
