/** @type {import('next').NextConfig} */
const nextConfig = {
  reactStrictMode: true,
  experimental: {
    allowedDevOrigins: ['192.168.0.139', '192.168.0.140', 'localhost:3000', '127.0.0.1:3000'],
  },
};

module.exports = nextConfig;
