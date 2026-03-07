import { AnalysisResult, METRIC_LABELS } from "@/types/financial";
import { formatValue, formatConfidence, confidenceColor } from "@/lib/formatters";
import { clsx } from "clsx";

interface FinancialTableProps {
  result: AnalysisResult;
}

export default function FinancialTable({ result }: FinancialTableProps) {
  const rows = Object.entries(result.metrics);

  return (
    <div className="overflow-x-auto rounded-xl border border-slate-700">
      <table className="w-full text-sm">
        <thead>
          <tr className="border-b border-slate-700 bg-slate-800/60">
            <th className="text-left px-4 py-3 text-slate-300 font-medium">Metric</th>
            <th className="text-left px-4 py-3 text-slate-300 font-medium">
              Original Label
            </th>
            <th className="text-right px-4 py-3 text-slate-300 font-medium">Value</th>
            <th className="text-center px-4 py-3 text-slate-300 font-medium">Unit</th>
            <th className="text-center px-4 py-3 text-slate-300 font-medium">
              Confidence
            </th>
          </tr>
        </thead>
        <tbody>
          {rows.map(([key, metric], i) => (
            <tr
              key={key}
              className={clsx(
                "border-b border-slate-800 hover:bg-slate-800/40 transition-colors",
                i % 2 === 0 ? "bg-slate-900/20" : ""
              )}
            >
              <td className="px-4 py-3 text-white font-medium">
                {METRIC_LABELS[key] ?? key}
              </td>
              <td className="px-4 py-3 text-slate-400">{metric.raw_label}</td>
              <td
                className={clsx(
                  "px-4 py-3 text-right font-mono font-medium",
                  metric.value !== null && metric.value < 0
                    ? "text-red-400"
                    : "text-white"
                )}
              >
                {formatValue(metric.value, metric.unit)}
              </td>
              <td className="px-4 py-3 text-center text-slate-400 capitalize">
                {result.unit}
              </td>
              <td className="px-4 py-3 text-center">
                <span
                  className={clsx(
                    "text-xs font-medium px-2 py-0.5 rounded-full bg-slate-800",
                    confidenceColor(metric.confidence)
                  )}
                >
                  {formatConfidence(metric.confidence)}
                </span>
              </td>
            </tr>
          ))}
        </tbody>
      </table>
    </div>
  );
}
