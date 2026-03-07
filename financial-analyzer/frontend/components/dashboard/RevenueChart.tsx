"use client";

import {
  BarChart,
  Bar,
  XAxis,
  YAxis,
  Tooltip,
  ResponsiveContainer,
  Cell,
} from "recharts";
import { AnalysisResult, METRIC_LABELS } from "@/types/financial";
import { formatValue } from "@/lib/formatters";

const INCOME_KEYS = [
  "revenue",
  "gross_profit",
  "operating_income",
  "ebitda",
  "net_income",
];

const BAR_COLORS = ["#3b82f6", "#6366f1", "#8b5cf6", "#a855f7", "#22c55e"];

interface RevenueChartProps {
  result: AnalysisResult;
}

export default function RevenueChart({ result }: RevenueChartProps) {
  const data = INCOME_KEYS.filter((k) => k in result.metrics && result.metrics[k].value !== null).map((k) => ({
    name: METRIC_LABELS[k] ?? k,
    value: result.metrics[k].value as number,
    key: k,
  }));

  if (data.length === 0) return null;

  return (
    <div className="bg-slate-800/40 border border-slate-700 rounded-xl p-5">
      <h3 className="text-white font-semibold mb-4">Income Statement Overview</h3>
      <ResponsiveContainer width="100%" height={260}>
        <BarChart data={data} margin={{ top: 4, right: 8, left: 8, bottom: 4 }}>
          <XAxis
            dataKey="name"
            tick={{ fill: "#94a3b8", fontSize: 11 }}
            axisLine={false}
            tickLine={false}
          />
          <YAxis
            tick={{ fill: "#94a3b8", fontSize: 11 }}
            axisLine={false}
            tickLine={false}
            tickFormatter={(v) => formatValue(v, result.unit)}
          />
          <Tooltip
            contentStyle={{
              backgroundColor: "#1e293b",
              border: "1px solid #334155",
              borderRadius: 8,
              color: "#f1f5f9",
            }}
            formatter={(value) => [formatValue(value as number, result.unit), ""]}
          />
          <Bar dataKey="value" radius={[4, 4, 0, 0]}>
            {data.map((_, i) => (
              <Cell key={i} fill={BAR_COLORS[i % BAR_COLORS.length]} />
            ))}
          </Bar>
        </BarChart>
      </ResponsiveContainer>
    </div>
  );
}
