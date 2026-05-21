import type { Metadata } from "next";
import { AntdRegistry } from "@ant-design/nextjs-registry";
import "antd/dist/reset.css";
import "katex/dist/katex.min.css";
import "./globals.css";
import { AntdReact19Compat } from "@/components/antd-react19-compat";
import { AppThemeProvider } from "@/components/app-theme-provider";

export const metadata: Metadata = {
  description: "为江苏专转本考生提供智能化学习平台",
  keywords: ["江苏专转本", "在线学习", "刷题平台", "考试复习"],
  viewport: "width=device-width, initial-scale=1, maximum-scale=5",
  themeColor: "#f5f4ed",
};

export default function RootLayout({
  children
}: Readonly<{
  children: React.ReactNode;
}>) {
  return (
    <html lang="zh-CN" suppressHydrationWarning>
      <head>
        <link rel="preconnect" href={process.env.NEXT_PUBLIC_API_BASE_URL ?? "http://localhost:8000"} />
        <link rel="dns-prefetch" href={process.env.NEXT_PUBLIC_API_BASE_URL ?? "http://localhost:8000"} />
      </head>
      <body suppressHydrationWarning>
        <AntdRegistry>
          <AntdReact19Compat />
          <AppThemeProvider>{children}</AppThemeProvider>
        </AntdRegistry>
      </body>
    </html>
  );
}
