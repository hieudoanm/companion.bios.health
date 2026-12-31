import { render, screen } from '@testing-library/react';
import { BenchmarkChart } from './BenchmarkChart';
import type { BenchmarkStrategy } from '../types';

function step(stepNumber: number, regret: number) {
  return {
    step: stepNumber,
    frequency_hz: 20,
    current_ma: 2.5,
    response_bpm: -20,
    best_response_bpm: -20,
    best_frequency_hz: 20,
    best_current_ma: 2.5,
    simple_regret_bpm: regret,
  };
}

const strategies: BenchmarkStrategy[] = [
  {
    strategy: 'grid',
    evaluations: 2,
    best_response_bpm: -20,
    best_frequency_hz: 20,
    best_current_ma: 2.5,
    evaluations_to_best: 2,
    final_regret_bpm: 1,
    steps: [step(1, 4), step(2, 1)],
  },
  {
    strategy: 'gp-expected-improvement',
    evaluations: 2,
    best_response_bpm: -21,
    best_frequency_hz: 20,
    best_current_ma: 2.5,
    evaluations_to_best: 1,
    final_regret_bpm: 0,
    steps: [step(1, 0), step(2, 0)],
  },
];

describe('BenchmarkChart', () => {
  it('renders benchmark legend and accessible chart', () => {
    render(<BenchmarkChart strategies={strategies} />);
    expect(
      screen.getByRole('img', { name: 'Optimizer benchmark regret curves' }),
    ).toBeInTheDocument();
    expect(screen.getByText('gp-expected-improvement')).toBeInTheDocument();
    expect(screen.getByText('regret (bpm)')).toBeInTheDocument();
  });
});
