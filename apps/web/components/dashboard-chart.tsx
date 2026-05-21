"use client";

import dynamic from "next/dynamic";
import type { DashboardOverview } from "@denkoge/contracts";

const ReactECharts = dynamic(() => import("echarts-for-react"), { ssr: false });

interface DashboardChartProps {
  data: DashboardOverview["subjectProgress"];
}

export function DashboardChart({ data }: DashboardChartProps) {
  return (
    <ReactECharts
      style={{ height: 320 }}
      option={{
        tooltip: { trigger: "axis" },
        xAxis: {
          type: "category",
          data: data.map((item) => item.subjectName)
        },
        yAxis: {
          type: "value",
          max: 100
        },
        series: [
          {
            type: "bar",
            data: data.map((item) => item.progress),
            itemStyle: {
              borderRadius: [10, 10, 0, 0],
              color: "#1677ff"
            }
          }
        ]
      }}
    />
  );
}

