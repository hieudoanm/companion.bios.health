import { render, screen } from '@testing-library/react';
import { describe, expect, it } from 'vitest';
import Home from './page';

describe('landing page', () => {
  it('renders the hero', () => {
    render(<Home />);
    expect(screen.getByText(/open laboratory for neural dosing data/i)).toBeInTheDocument();
  });
});
