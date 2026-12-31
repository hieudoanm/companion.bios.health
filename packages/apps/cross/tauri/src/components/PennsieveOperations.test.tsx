import { render, screen } from '@testing-library/react';
import { vi } from 'vitest';
import { PennsieveOperations } from './PennsieveOperations';

vi.mock('../lib/api', () => ({
  api: {
    pennsieveIndex: vi.fn(() =>
      Promise.resolve({
        schema_version: 'bioscompanion.pennsieve-index.v1',
        dataset_id: 349,
        version_id: 1,
        generated_at: '2026-01-01T00:00:00+00:00',
        cache_root: '/tmp/cache',
        subject_count: 1,
        stimulation_count: 1,
        subjects: [
          {
            subject_id: 'subject-1',
            source_path: '/tmp/subject-1.hdf5',
            file_size_bytes: 1024,
            sha256: null,
            stimulation_count: 1,
            frequency_range_hz: { min: 2, max: 30 },
            current_range_ma: { min: 0.05, max: 2.5 },
          },
        ],
        metadata_tables: [],
        warnings: [],
      }),
    ),
    rebuildPennsieveIndex: vi.fn(),
    pennsieveHdf5Files: vi.fn(() =>
      Promise.resolve([
        {
          path: '/tmp/subject-1.hdf5',
          relative_path: 'files/primary/sub-1/subject-1.hdf5',
          file_size_bytes: 1024,
        },
      ]),
    ),
    jobs: vi.fn(() => Promise.resolve([])),
    createImportJob: vi.fn(),
    cancelJob: vi.fn(),
  },
}));

describe('PennsieveOperations', () => {
  it('renders the shallow index and background import controls', async () => {
    render(<PennsieveOperations />);
    expect(await screen.findByText('subject-1')).toBeInTheDocument();
    expect(screen.getByText('Background import')).toBeInTheDocument();
    expect(screen.getByRole('button', { name: 'Rebuild index' })).toBeInTheDocument();
  });
});
