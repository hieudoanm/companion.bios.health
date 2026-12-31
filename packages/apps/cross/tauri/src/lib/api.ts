import type {
  DatasetManifest,
  DoseResponseMatrix,
  MultiSeedBenchmark,
  ExperimentSummary,
  OptimizationEpisode,
  OptimizationResult,
  PennsieveCacheStatus,
  ResponseSurface,
  BenchmarkReport,
  TrialDetail,
  TrialSource,
  TrialSummary,
} from '../types';

const API_URL = import.meta.env.VITE_BIOS_API_URL ?? 'http://127.0.0.1:8000';

async function getJson<T>(path: string): Promise<T> {
  const response = await fetch(`${API_URL}${path}`);
  if (!response.ok) throw new Error(`API ${response.status}: ${await response.text()}`);
  return (await response.json()) as T;
}

async function postJson<TRequest, TResponse>(path: string, body: TRequest): Promise<TResponse> {
  const response = await fetch(`${API_URL}${path}`, {
    method: 'POST',
    headers: { 'content-type': 'application/json' },
    body: JSON.stringify(body),
  });
  if (!response.ok) throw new Error(`API ${response.status}: ${await response.text()}`);
  return (await response.json()) as TResponse;
}

export const api = {
  datasets: () => getJson<DatasetManifest[]>('/api/datasets'),
  trials: () => getJson<TrialSummary[]>('/api/datasets/demo/trials'),
  trial: (trialId: string) =>
    getJson<TrialDetail>(`/api/datasets/demo/trials/${encodeURIComponent(trialId)}`),
  doseResponse: () => getJson<DoseResponseMatrix>('/api/datasets/demo/dose-response'),
  responseSurface: () => getJson<ResponseSurface>('/api/datasets/demo/response-surface'),
  source: () => getJson<TrialSource>('/api/datasets/demo/source'),
  benchmarks: () => getJson<BenchmarkReport>('/api/datasets/demo/benchmarks'),
  multiseedBenchmarks: () => getJson<MultiSeedBenchmark>('/api/datasets/demo/benchmarks/multiseed'),
  pennsieveCache: () => getJson<PennsieveCacheStatus>('/api/datasets/pennsieve/cache'),
  experiments: () => getJson<ExperimentSummary[]>('/api/experiments'),
  experiment: (experimentId: string) =>
    getJson<OptimizationEpisode>(`/api/experiments/${encodeURIComponent(experimentId)}`),
  runExperiment: (body: { budget: number; seed: number | null; maximize: boolean }) =>
    postJson<typeof body, OptimizationEpisode>('/api/experiments/optimization', body),
  exportUrl: (path: string) => `${API_URL}${path}`,
  optimize: (body: {
    parameters: number[][];
    responses: number[];
    candidates: number[][];
    maximize: boolean;
  }) => postJson<typeof body, OptimizationResult>('/api/optimization/bayesian', body),
};
