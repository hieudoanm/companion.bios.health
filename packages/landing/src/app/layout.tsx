import type { Metadata, Viewport } from 'next';
import type { ReactNode } from 'react';
import './globals.css';

const SITE_URL = 'https://hieudoanm.github.io/companion.bios.health';
const BASE_PATH = process.env.NODE_ENV === 'production' ? '/companion.bios.health' : '';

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
  icons: {
    icon: [
      { url: `${BASE_PATH}/favicon.svg`, type: 'image/svg+xml' },
      { url: `${BASE_PATH}/favicon.ico` },
    ],
    apple: `${BASE_PATH}/apple-touch-icon.png`,
  },
  openGraph: {
    images: ['/og.png'],
    title: 'BIOS Companion',
    description:
      'Local-first research workbench for VNS data, cardiac response, neural biomarkers, and dose-response optimization.',
  },
};

export const viewport: Viewport = {
  themeColor: '#000000',
};

export default function RootLayout({ children }: { children: ReactNode }) {
  return (
    <html lang="en" data-theme="bios-dark">
      <body>{children}</body>
    </html>
  );
}
