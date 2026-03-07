"use client";

import { useEffect } from "react";
import { useRouter } from "next/navigation";
import { BarChart2, AlertTriangle, ArrowLeft } from "lucide-react";
import { useAnalysisStore } from "@/store/analysisStore";
import MetricsGrid from "@/components/dashboard/MetricsGrid";
import FinancialTable from "@/components/dashboard/FinancialTable";
import RevenueChart from "@/components/dashboard/RevenueChart";
import CashFlowChart from "@/components/dashboard/CashFlowChart";
import ExportButton from "@/components/shared/ExportButton";

export default function DashboardPage() {
  const router = useRouter();
  const { result, reset } = useAnalysisStore();

  // Redirect to home if there's no analysis result
  useEffect(() => {
    if (!result) {
      router.replace("/");
    }
  }, [result, router]);

  if (!result) return null;

  const metricCount = Object.keys(result.metrics).length;

  return (
    <main className="min-h-screen p-6 max-w-7xl mx-auto">
      {/* Top bar */}
      <div className="flex items-center justify-between mb-6 gap-4 flex-wrap">
        <div className="flex items-center gap-3">
          <button
            onClick={() => { reset(); router.push("/"); }}
            className="p-2 text-slate-400 hover:text-white hover:bg-slate-700 rounded-lg transition-colors"
            title="New analysis"
          >
            <ArrowLeft className="w-5 h-5" />
          </button>
          <div className="flex items-center gap-2">
            <BarChart2 className="w-5 h-5 text-blue-400" />
            <h1 className="text-xl font-bold text-white">Financial Analysis</h1>
          </div>
          <span className="text-slate-500 text-sm hidden sm:block">
            {result.filename}
          </span>
        </div>

        <div className="flex items-center gap-2">
          <ExportButton sessionId={result.session_id} format="csv" />
          <ExportButton sessionId={result.session_id} format="xlsx" />
        </div>
      </div>

      {/* Warning banner */}
      {result.warning && (
        <div className="flex items-start gap-2 text-yellow-300 text-sm bg-yellow-950/30 border border-yellow-800/40 rounded-lg p-3 mb-5">
          <AlertTriangle className="w-4 h-4 mt-0.5 shrink-0" />
          <span>{result.warning}</span>
        </div>
      )}

      {/* Summary bar */}
      <div className="flex gap-4 flex-wrap mb-6 text-sm text-slate-400">
        <span>
          <span className="text-white font-semibold">{metricCount}</span> metrics detected
        </span>
        <span>
          Unit scale: <span className="text-white font-semibold capitalize">{result.unit}</span>
        </span>
        {result.currency && (
          <span>
            Currency: <span className="text-white font-semibold">{result.currency}</span>
          </span>
        )}
        <span>
          Processed in{" "}
          <span className="text-white font-semibold">{result.processing_time_ms}ms</span>
        </span>
      </div>

      {/* KPI cards */}
      <section className="mb-8">
        <h2 className="text-slate-300 font-semibold mb-3 text-sm uppercase tracking-wider">
          Key Metrics
        </h2>
        <MetricsGrid result={result} />
      </section>

      {/* Charts */}
      <section className="grid grid-cols-1 lg:grid-cols-2 gap-5 mb-8">
        <RevenueChart result={result} />
        <CashFlowChart result={result} />
      </section>

      {/* Full table */}
      <section>
        <h2 className="text-slate-300 font-semibold mb-3 text-sm uppercase tracking-wider">
          Detected Line Items
        </h2>
        <FinancialTable result={result} />
      </section>

      {/* Unmatched rows (collapsed by default via details) */}
      {result.unmatched_rows.length > 0 && (
        <details className="mt-6 text-sm">
          <summary className="text-slate-500 cursor-pointer hover:text-slate-300 transition-colors">
            {result.unmatched_rows.length} unmatched rows (not linked to any metric)
          </summary>
          <ul className="mt-2 space-y-1 pl-4 text-slate-600">
            {result.unmatched_rows.map((row, i) => (
              <li key={i} className="font-mono text-xs">{row}</li>
            ))}
          </ul>
        </details>
      )}
    </main>
  );
}
