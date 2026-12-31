import type { Metadata, Viewport } from 'next';
import type { ReactNode } from 'react';
import './globals.css';

const SITE_URL = 'https://hieudoanm.github.io/companion.bios.health';
const BASE_PATH = process.env.NODE_ENV === 'production' ? '/companion.bios.health' : '';

const JSON_LD = {
  '@context': 'https://schema.org',
  '@graph': [
    {
      '@type': 'WebSite',
      name: 'companion.bios.health',
      url: 'https://hieudoanm.github.io/companion.bios.health/',
      description: 'Independent local-first research workbench for vagus nerve stimulation data, cardiac responses, neural biomarkers, and dose-response optimization.',
    },
    {
      '@type': 'SoftwareApplication',
      name: 'companion.bios.health',
      applicationCategory: 'DeveloperApplication',
      operatingSystem: 'Any',
      description: 'Independent local-first research workbench for vagus nerve stimulation data, cardiac responses, neural biomarkers, and dose-response optimization.',
      url: 'https://hieudoanm.github.io/companion.bios.health/',
      offers: { '@type': 'Offer', price: '0', priceCurrency: 'USD' },
    },
  ],
};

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
  twitter: { card: 'summary_large_image', images: ['/og.png'] },
};

export const viewport: Viewport = {
  themeColor: '#000000',
};

export default function RootLayout({ children }: { children: ReactNode }) {
  return (
    <html lang="en" data-theme="bios-dark">
            <script
              type="application/ld+json"
              dangerouslySetInnerHTML={{ __html: JSON.stringify(JSON_LD) }}
            />
      <body>{children}</body>
    </html>
  );
}
