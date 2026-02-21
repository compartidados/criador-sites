import type { Metadata } from 'next';
import { Inter } from 'next/font/google';
import './globals.css';
import { GoogleAnalytics } from '@/components/analytics/GoogleAnalytics';
import { JsonLd } from '@/components/seo/JsonLd';

const inter = Inter({ subsets: ['latin'] });

// ============================================================
// IMPORTANTE: Altere estes metadados para cada site!
// Eles são o coração do SEO.
// ============================================================
export const metadata: Metadata = {
  title: {
    default: '{{SITE_NAME}} | Excelverton',
    template: '%s | {{SITE_NAME}}',
  },
  description: '{{SITE_DESCRIPTION}}',
  keywords: ['{{KEYWORDS}}'],
  authors: [{ name: 'Excelverton', url: 'https://excelverton.com.br' }],
  creator: 'Excelverton',
  publisher: 'Excelverton',
  metadataBase: new URL(process.env.NEXT_PUBLIC_SITE_URL || 'https://excelverton.com.br'),
  alternates: {
    canonical: '/',
  },
  openGraph: {
    type: 'website',
    locale: 'pt_BR',
    url: process.env.NEXT_PUBLIC_SITE_URL,
    siteName: '{{SITE_NAME}}',
    title: '{{SITE_NAME}} | Excelverton',
    description: '{{SITE_DESCRIPTION}}',
    images: [
      {
        url: '/og-image.jpg',
        width: 1200,
        height: 630,
        alt: '{{SITE_NAME}}',
      },
    ],
  },
  twitter: {
    card: 'summary_large_image',
    title: '{{SITE_NAME}} | Excelverton',
    description: '{{SITE_DESCRIPTION}}',
    images: ['/og-image.jpg'],
  },
  robots: {
    index: true,
    follow: true,
    googleBot: {
      index: true,
      follow: true,
      'max-video-preview': -1,
      'max-image-preview': 'large',
      'max-snippet': -1,
    },
  },
  verification: {
    google: process.env.GOOGLE_SEARCH_CONSOLE_VERIFICATION,
  },
};

export default function RootLayout({
  children,
}: {
  children: React.ReactNode;
}) {
  return (
    <html lang="pt-BR">
      <head>
        <link rel="manifest" href="/manifest.json" />
        <meta name="theme-color" content="#16a34a" />
      </head>
      <body className={inter.className}>
        <GoogleAnalytics />
        <JsonLd
          data={{
            '@context': 'https://schema.org',
            '@type': 'Organization',
            name: process.env.NEXT_PUBLIC_SITE_NAME || '{{SITE_NAME}}',
            url: process.env.NEXT_PUBLIC_SITE_URL || 'https://excelverton.com.br',
            logo: `${process.env.NEXT_PUBLIC_SITE_URL}/logo.png`,
            sameAs: [
              'https://excelverton.com.br',
            ],
          }}
        />
        {children}
      </body>
    </html>
  );
}
