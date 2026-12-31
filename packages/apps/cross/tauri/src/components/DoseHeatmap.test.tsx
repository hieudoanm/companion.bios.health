import { render, screen } from '@testing-library/react';
import { DoseHeatmap } from './DoseHeatmap';

describe('DoseHeatmap', () => {
  it('renders matrix values', () => {
    render(
      <DoseHeatmap
        title="test"
        frequencies={[10, 20]}
        currents={[1, 2]}
        values={[
          [-1, -2],
          [-3, -4],
        ]}
        unit="Δ bpm"
      />,
    );
    expect(screen.getByText('test')).toBeInTheDocument();
    expect(screen.getByText('−4.0')).toBeInTheDocument();
  });
});
