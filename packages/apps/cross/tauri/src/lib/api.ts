import type {
  DatasetManifest,
  DoseResponseMatrix,
  OptimizationResult,
  TrialDetail,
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
  optimize: (body: {
    parameters: number[][];
    responses: number[];
    candidates: number[][];
    maximize: boolean;
  }) => postJson<typeof body, OptimizationResult>('/api/optimization/bayesian', body),
};
