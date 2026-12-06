/** @type {import('next').NextConfig} */

// STATIC_EXPORT=1 → build thuần tĩnh (out/) cho Firebase Hosting web.app.
// Khi đó rewrites/headers không được hỗ trợ → bỏ qua; ảnh dùng unoptimized.
const isStaticExport = process.env.STATIC_EXPORT === '1'

const nextConfig = {
  reactStrictMode: true,
  ...(isStaticExport ? { output: 'export' } : {}),
  env: {
    NEXT_PUBLIC_API_URL: process.env.NEXT_PUBLIC_API_URL || 'http://localhost:8000',
  },
  // Image optimization
  images: isStaticExport
    ? { unoptimized: true }
    : { domains: ['localhost', '127.0.0.1'] },
  async rewrites() {
    if (isStaticExport) return []
    return [
      {
        source: '/storage/:path*',
        destination: 'http://127.0.0.1:8000/storage/:path*',
      },
      {
        source: '/api/:path*',
        destination: 'http://127.0.0.1:8000/api/:path*',
      },
    ]
  },
  // Dashboard + portal: không cho công cụ tìm kiếm lập chỉ mục
  async headers() {
    if (isStaticExport) return []
    return [
      {
        source: '/(.*)',
        headers: [
          { key: 'X-Robots-Tag', value: 'noindex, nofollow' },
          { key: 'Referrer-Policy', value: 'strict-origin-when-cross-origin' },
        ],
      },
    ]
  },
}

module.exports = nextConfig
