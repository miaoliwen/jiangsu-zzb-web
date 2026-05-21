/** @type {import('next').NextConfig} */
const nextConfig = {
  transpilePackages: ["@denkoge/contracts"],
  
  // 性能优化配置
  compress: true,
  poweredByHeader: false,
  devIndicators: false,

  // 图片优化
  images: {
    formats: ['image/avif', 'image/webp'],
    deviceSizes: [640, 750, 828, 1080, 1200, 1920, 2048, 3840],
    imageSizes: [16, 32, 48, 64, 96, 128, 256, 384],
  },
  
  // 实验性功能
  experimental: {
    optimizePackageImports: ['antd', '@ant-design/icons', 'echarts', 'echarts-for-react'],
  },
};

export default nextConfig;

