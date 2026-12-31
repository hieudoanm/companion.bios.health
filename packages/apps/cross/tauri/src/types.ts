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
  stimulation_duration_s?: number | null;
  pulse_width_us?: number | null;
  polarity?: string | null;
  stim_shape?: string | null;
  neural_channel?: string | null;
  ecg_column?: string | null;
  source_trial_id?: string | null;
  source_path?: string | null;
  source_ecg_sample_rate_hz?: number | null;
  source_neural_sample_rate_hz?: number | null;
}

export interface TrialDetail extends TrialSummary {
  time_s: number[];
  ecg: number[];
  neural: number[];
  downsampled: boolean;
  r_peak_times_s: number[];
}

export interface DoseResponseMatrix {
  frequencies_hz: number[];
  currents_ma: number[];
  cardiac_response_bpm: (number | null)[][];
  neural_response: (number | null)[][];
  trial_counts: number[][];
}

export interface OptimizationResult {
  candidate: number[];
  acquisition: number;
  predicted_mean: number;
  predicted_std: number;
  scores: number[];
}

export interface TrialSource {
  kind: string;
  detail: string;
  trial_count: number;
}

export interface BenchmarkStep {
  step: number;
  frequency_hz: number;
  current_ma: number;
  response_bpm: number;
  best_response_bpm: number;
  best_frequency_hz: number;
  best_current_ma: number;
  simple_regret_bpm: number;
}

export interface BenchmarkStrategy {
  strategy: string;
  evaluations: number;
  best_response_bpm: number;
  best_frequency_hz: number;
  best_current_ma: number;
  evaluations_to_best: number;
  final_regret_bpm: number;
  steps: BenchmarkStep[];
}

export interface BenchmarkReport {
  schema_version: string;
  objective: string;
  budget: number;
  optimum_response_bpm: number;
  optimum_frequency_hz: number;
  optimum_current_ma: number;
  strategies: BenchmarkStrategy[];
}

export interface BenchmarkEpisode extends BenchmarkStrategy {
  seed: number;
}

export interface MultiSeedStrategySummary {
  strategy: string;
  seed_count: number;
  success_count: number;
  success_rate: number;
  mean_final_regret_bpm: number;
  mean_evaluations_to_optimum: number | null;
  mean_regret_curve_bpm: number[];
  episodes: BenchmarkEpisode[];
}

export interface MultiSeedBenchmark {
  schema_version: string;
  budget: number;
  seeds: number[];
  regret_tolerance_bpm: number;
  strategies: MultiSeedStrategySummary[];
}

export interface PennsieveCacheStatus {
  schema_version: string;
  dataset_id: number;
  version_id: number;
  populated: boolean;
  cache_dir: string;
  file_count: number;
  total_bytes: number;
}

export interface ResponseSurface {
  schema_version: string;
  objective: string;
  frequencies_hz: number[];
  currents_ma: number[];
  gp_mean_bpm: number[][];
  gp_std_bpm: number[][];
  acquisition: number[][];
}

export interface OptimizationStep {
  step: number;
  frequency_hz: number;
  current_ma: number;
  response_bpm: number;
  predicted_mean_bpm: number | null;
  predicted_std_bpm: number | null;
  acquisition: number | null;
  best_response_bpm: number;
  best_frequency_hz: number;
  best_current_ma: number;
  simple_regret_bpm: number;
}

export interface OptimizationEpisode {
  schema_version: string;
  experiment_id: string;
  created_at: string;
  status: string;
  objective: string;
  budget: number;
  maximize: boolean;
  seed: number | null;
  best_response_bpm: number;
  best_frequency_hz: number;
  best_current_ma: number;
  evaluations_to_best: number;
  final_regret_bpm: number;
  steps: OptimizationStep[];
}

export interface ExperimentSummary {
  experiment_id: string;
  created_at: string;
  kind: string;
  status: string;
  budget: number;
  seed: number | null;
  best_response_bpm: number;
  best_frequency_hz: number;
  best_current_ma: number;
  final_regret_bpm: number;
}

export interface PennsieveIndexSubject {
  subject_id: string;
  source_path: string;
  file_size_bytes: number;
  sha256: string | null;
  stimulation_count: number;
  frequency_range_hz: { min: number; max: number } | null;
  current_range_ma: { min: number; max: number } | null;
}

export interface PennsieveIndex {
  schema_version: string;
  dataset_id: number;
  version_id: number;
  generated_at: string;
  cache_root: string;
  subject_count: number;
  stimulation_count: number;
  subjects: PennsieveIndexSubject[];
  metadata_tables: Array<Record<string, unknown>>;
  warnings: string[];
  index_path?: string;
}

export interface PennsieveHdf5File {
  path: string;
  relative_path: string;
  file_size_bytes: number;
}

export interface AnalysisJob {
  schema_version: string;
  job_id: string;
  kind: string;
  status: 'queued' | 'running' | 'completed' | 'failed' | 'canceled' | string;
  created_at: string;
  started_at: string | null;
  finished_at: string | null;
  input_path: string;
  output_path: string;
  target_rate_hz: number;
  neural_channel: string;
  ecg_column: string;
  max_trials: number | null;
  force: boolean;
  progress_total: number;
  progress_completed: number;
  message: string;
  error: string | null;
  result: Record<string, unknown> | null;
}
