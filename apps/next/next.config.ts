import type { NextConfig } from 'next'
import createNextIntlPlugin from 'next-intl/plugin'

// The interface's languages: i18n/request.ts picks the one of each request.
const withNextIntl = createNextIntlPlugin('./i18n/request.ts')

// Where the API lives, for the /api rewrite below (server-side only).
const API_INTERNAL_URL = process.env.API_INTERNAL_URL || 'http://localhost:8000'

const nextConfig: NextConfig = {
  /* config options here */
  reactCompiler: true,

  // `next build` emits a self-contained server (.next/standalone) for the
  // production image; `next dev` is unaffected.
  output: 'standalone',

  // No page renders `next/image`, so the optimizer only adds attack surface:
  // with it off, /_next/image answers 404 instead of running sharp on
  // request-chosen input (GHSA-2464-fhr4-w9xw was an RCE in that path).
  images: { unoptimized: true },

  // Same-origin API access: in production the browser calls `/api/*`. The
  // ingress normally routes that straight to the API before it reaches Next;
  // this rewrite is the fallback for a plain `next start` (and it never shadows
  // Next's own route handlers, which match first).
  async rewrites() {
    return [{ source: '/api/:path*', destination: `${API_INTERNAL_URL}/:path*` }]
  },

  // The Jobs, GitHub and Resume pages are gone: an old link lands on the
  // dashboard.
  async redirects() {
    return [
      { source: '/jobs', destination: '/dashboard', permanent: false },
      { source: '/github', destination: '/dashboard', permanent: false },
      { source: '/resume', destination: '/dashboard', permanent: false },
    ]
  },

  // The Content-Security-Policy (needs a per-request nonce) is set in proxy.ts.
  async headers() {
    return [
      {
        source: '/:path*',
        headers: [
          { key: 'X-Content-Type-Options', value: 'nosniff' },
          { key: 'X-Frame-Options', value: 'DENY' },
          { key: 'Referrer-Policy', value: 'strict-origin-when-cross-origin' },
          {
            key: 'Permissions-Policy',
            value: 'camera=(), microphone=(), geolocation=(), payment=()',
          },
          ...(process.env.NODE_ENV === 'production'
            ? [
                {
                  key: 'Strict-Transport-Security',
                  value: 'max-age=63072000; includeSubDomains',
                },
              ]
            : []),
        ],
      },
    ]
  },
}

export default withNextIntl(nextConfig)
