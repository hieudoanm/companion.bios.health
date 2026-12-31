import { render, screen } from '@testing-library/react';
import { SignalTrace } from './SignalTrace';

describe('SignalTrace', () => {
  it('renders a labelled trace', () => {
    render(
      <SignalTrace
        title="ECG"
        time={[0, 1, 2]}
        values={[0, 1, 0]}
        color="red"
        unit="a.u."
        stimulationOnsetS={1}
      />,
    );
    expect(screen.getByRole('img', { name: 'ECG' })).toBeInTheDocument();
    expect(screen.getByText(/showing static fallback/)).toBeInTheDocument();
    expect(screen.getByRole('button', { name: 'Reset zoom' })).toBeDisabled();
  });
});
