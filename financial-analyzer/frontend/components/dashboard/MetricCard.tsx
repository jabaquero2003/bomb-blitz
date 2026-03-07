import { DetectedMetric, METRIC_LABELS, METRIC_CATEGORY } from "@/types/financial";
import { formatValue, formatConfidence, confidenceColor } from "@/lib/formatters";
import { clsx } from "clsx";

interface MetricCardProps {
  metricKey: string;
  metric: DetectedMetric;
}

const CATEGORY_STYLES = {
  income: "border-blue-500/40 bg-blue-950/20",
  balance: "border-purple-500/40 bg-purple-950/20",
  cashflow: "border-emerald-500/40 bg-emerald-950/20",
};

export default function MetricCard({ metricKey, metric }: MetricCardProps) {
  const category = METRIC_CATEGORY[metricKey] ?? "income";
  const label = METRIC_LABELS[metricKey] ?? metricKey;
  const isNegative = metric.value !== null && metric.value < 0;

  return (
    <div
      className={clsx(
        "border rounded-xl p-5 flex flex-col gap-2",
        CATEGORY_STYLES[category]
      )}
    >
      <p className="text-slate-400 text-xs uppercase tracking-wider font-medium">
        {label}
      </p>

      <p
        className={clsx(
          "text-2xl font-bold font-mono",
          isNegative ? "text-red-400" : "text-white"
        )}
      >
        {formatValue(metric.value, metric.unit)}
      </p>

      <div className="flex items-center justify-between mt-1">
        <p className="text-slate-500 text-xs truncate max-w-[70%]" title={metric.raw_label}>
          {metric.raw_label}
        </p>
        <span
          className={clsx(
            "text-xs font-medium px-2 py-0.5 rounded-full bg-slate-800",
            confidenceColor(metric.confidence)
          )}
        >
          {formatConfidence(metric.confidence)}
        </span>
      </div>
    </div>
  );
}
