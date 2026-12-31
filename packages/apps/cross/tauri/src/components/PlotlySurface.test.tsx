import { render, screen } from '@testing-library/react';
import { vi } from 'vitest';
import { PlotlySurface } from './PlotlySurface';

vi.mock('plotly.js-dist-min', () => ({
  default: {
    react: vi.fn(() => Promise.resolve({})),
    purge: vi.fn(),
  },
}));

describe('PlotlySurface', () => {
  it('renders a surrogate-model surface container', () => {
    render(
      <PlotlySurface
        title="Gaussian-process posterior mean surface"
        frequencies={[2, 10]}
        currents={[0.5, 1]}
        values={[
          [-1, -2],
          [-3, -4],
        ]}
        zLabel="Δ bpm"
        colorScale="teal"
      />,
    );
    expect(screen.getByText('Gaussian-process posterior mean surface')).toBeInTheDocument();
    expect(screen.getByText('surrogate model visualization')).toBeInTheDocument();
  });
});
