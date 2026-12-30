import type { Metadata, Viewport } from 'next';
import type { ReactNode } from 'react';
import './globals.css';

const SITE_URL = 'https://hieudoanm.github.io/companion.bios.health';

export const metadata: Metadata = {
  metadataBase: new URL(SITE_URL),
  title: 'BIOS Companion — open VNS neural dosing workbench',
  description:
    'Independent local-first research workbench for vagus nerve stimulation data, cardiac responses, neural biomarkers, and dose-response optimization.',
  keywords: [
    'vagus nerve stimulation',
    'neural dosing',
    'bios',
    'neurotechnology',
    'autonomic neuroscience',
    'research software',
  ],
  openGraph: {
    title: 'BIOS Companion',
    description:
      'Local-first research workbench for VNS data, cardiac response, neural biomarkers, and dose-response optimization.',
  },
};

export const viewport: Viewport = {
  themeColor: '#071018',
};

export default function RootLayout({ children }: { children: ReactNode }) {
  return (
    <html lang="en">
      <body>{children}</body>
    </html>
  );
}
