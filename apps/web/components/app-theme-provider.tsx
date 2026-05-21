"use client";

import { App, ConfigProvider } from "antd";
import type { ThemeConfig } from "antd";
import type { ReactNode } from "react";

const theme: ThemeConfig = {
  token: {
    colorPrimary: "#c96442",
    colorInfo: "#c96442",
    colorSuccess: "#5f7d63",
    colorWarning: "#b7823f",
    colorError: "#b53333",
    colorText: "#141413",
    colorTextSecondary: "#5e5d59",
    colorTextTertiary: "#87867f",
    colorBgBase: "#f5f4ed",
    colorBgContainer: "#faf9f5",
    colorBgElevated: "#faf9f5",
    colorBorder: "#e8e6dc",
    colorBorderSecondary: "#f0eee6",
    borderRadius: 12,
    borderRadiusLG: 16,
    borderRadiusSM: 8,
    boxShadow: "0 4px 24px rgba(20, 20, 19, 0.06)",
    boxShadowSecondary: "0 0 0 1px rgba(194, 192, 182, 0.58)",
    fontFamily:
      '"Segoe UI Variable Text", "PingFang SC", "Microsoft YaHei UI", system-ui, sans-serif',
    fontSize: 16,
    lineHeight: 1.6
  },
  components: {
    Button: {
      borderRadius: 12,
      controlHeightLG: 48,
      primaryShadow: "0 0 0 1px #c96442"
    },
    Card: {
      borderRadiusLG: 16,
      paddingLG: 24
    },
    Input: {
      activeBorderColor: "#3898ec",
      activeShadow: "0 0 0 4px rgba(56, 152, 236, 0.16)",
      borderRadius: 12,
      controlHeight: 44
    },
    Layout: {
      bodyBg: "#f5f4ed",
      headerBg: "rgba(245, 244, 237, 0.86)",
      siderBg: "#141413"
    },
    Menu: {
      darkItemBg: "transparent",
      darkItemSelectedBg: "#30302e",
      darkItemSelectedColor: "#faf9f5"
    },
    Modal: {
      borderRadiusLG: 24,
      contentBg: "#faf9f5"
    },
    Progress: {
      defaultColor: "#c96442",
      remainingColor: "#e8e6dc"
    },
    Segmented: {
      itemActiveBg: "#ffffff",
      itemSelectedBg: "#ffffff",
      trackBg: "#e8e6dc"
    },
    Statistic: {
      titleFontSize: 14,
      contentFontSize: 34
    },
    Tag: {
      borderRadiusSM: 999
    }
  }
};

export function AppThemeProvider({ children }: { children: ReactNode }) {
  return (
    <ConfigProvider theme={theme}>
      <App>{children}</App>
    </ConfigProvider>
  );
}
