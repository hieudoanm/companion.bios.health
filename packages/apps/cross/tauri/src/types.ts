export interface DatasetManifest {
  id: string;
  title: string;
  description: string;
  license: string;
  doi?: string | null;
  url: string;
  citation: string;
  species: string;
  subjects: number;
  modalities: string[];
}

export interface ECGAnalysis {
  r_peaks: number[];
  instantaneous_rate_bpm: number[];
  pre_rate_bpm: number;
  post_rate_bpm: number;
  delta_bpm: number;
  relative_delta: number;
  minimum_rate_bpm: number;
  maximum_rate_bpm: number;
  peak_count: number;
}

export interface NeuralAnalysis {
  amplitude: number;
  latency_ms: number;
  baseline_mean: number;
  baseline_std: number;
  signal_to_baseline: number;
  window_start_ms: number;
  window_end_ms: number;
}

export interface TrialSummary {
  subject_id: string;
  trial_id: string;
  frequency_hz: number;
  current_ma: number;
  sample_rate_hz: number;
  stimulation_onset_s: number;
  ecg_analysis: ECGAnalysis;
  neural_analysis: NeuralAnalysis;
}

export interface TrialDetail extends TrialSummary {
  time_s: number[];
  ecg: number[];
  neural: number[];
  downsampled: boolean;
}

export interface DoseResponseMatrix {
  frequencies_hz: number[];
  currents_ma: number[];
  cardiac_response_bpm: number[][];
  neural_response: number[][];
  trial_counts: number[][];
}

export interface OptimizationResult {
  candidate: number[];
  acquisition: number;
  predicted_mean: number;
  predicted_std: number;
  scores: number[];
}
