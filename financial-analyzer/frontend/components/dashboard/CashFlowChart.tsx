"use client";

import {
  BarChart,
  Bar,
  XAxis,
  YAxis,
  Tooltip,
  ResponsiveContainer,
  Cell,
  ReferenceLine,
} from "recharts";
import { AnalysisResult, METRIC_LABELS } from "@/types/financial";
import { formatValue } from "@/lib/formatters";

const CASHFLOW_KEYS = [
  "operating_cash_flow",
  "investing_cash_flow",
  "financing_cash_flow",
];

interface CashFlowChartProps {
  result: AnalysisResult;
}

export default function CashFlowChart({ result }: CashFlowChartProps) {
  const data = CASHFLOW_KEYS.filter(
    (k) => k in result.metrics && result.metrics[k].value !== null
  ).map((k) => ({
    name: METRIC_LABELS[k]?.replace(" Cash Flow", "") ?? k,
    value: result.metrics[k].value as number,
  }));

  if (data.length === 0) return null;

  return (
    <div className="bg-slate-800/40 border border-slate-700 rounded-xl p-5">
      <h3 className="text-white font-semibold mb-4">Cash Flow Summary</h3>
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
          <ReferenceLine y={0} stroke="#475569" strokeDasharray="3 3" />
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
            {data.map((entry, i) => (
              <Cell
                key={i}
                fill={entry.value >= 0 ? "#10b981" : "#ef4444"}
              />
            ))}
          </Bar>
        </BarChart>
      </ResponsiveContainer>
    </div>
  );
}
