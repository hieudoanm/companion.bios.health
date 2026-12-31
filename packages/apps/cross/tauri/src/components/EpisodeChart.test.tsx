import { render, screen } from '@testing-library/react';
import { EpisodeChart } from './EpisodeChart';
import type { OptimizationStep } from '../types';

function step(stepNumber: number, response: number): OptimizationStep {
  return {
    step: stepNumber,
    frequency_hz: 20,
    current_ma: 2.5,
    response_bpm: response,
    predicted_mean_bpm: -18,
    predicted_std_bpm: 2,
    acquisition: 0.1,
    best_response_bpm: Math.min(response, -10),
    best_frequency_hz: 20,
    best_current_ma: 2.5,
    simple_regret_bpm: Math.max(0, Math.min(response, -10) + 20),
  };
}

describe('EpisodeChart', () => {
  it('renders an accessible episode chart', () => {
    render(<EpisodeChart steps={[step(1, -10), step(2, -20)]} />);
    expect(
      screen.getByRole('img', { name: 'Optimization episode oracle evaluations' }),
    ).toBeInTheDocument();
    expect(screen.getByText('best so far')).toBeInTheDocument();
    expect(screen.getByText('response (bpm)')).toBeInTheDocument();
  });
});
