import { render, screen } from '@testing-library/react';
import { AnatomySchematic } from './AnatomySchematic';

describe('AnatomySchematic', () => {
  it('renders the educational labelled schematic', () => {
    render(<AnatomySchematic />);
    expect(
      screen.getByRole('img', { name: 'Educational porcine vagus-heart pathway schematic' }),
    ).toBeInTheDocument();
  });
});
