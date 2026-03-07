"use client";

import { useState } from "react";
import { Download } from "lucide-react";
import { exportAnalysis } from "@/lib/api";

interface ExportButtonProps {
  sessionId: string;
  format: "csv" | "xlsx";
}

export default function ExportButton({ sessionId, format }: ExportButtonProps) {
  const [loading, setLoading] = useState(false);

  const handleExport = async () => {
    setLoading(true);
    try {
      await exportAnalysis(sessionId, format);
    } catch {
      alert("Export failed. Please try again.");
    } finally {
      setLoading(false);
    }
  };

  return (
    <button
      onClick={handleExport}
      disabled={loading}
      className="flex items-center gap-2 px-4 py-2 bg-slate-700 hover:bg-slate-600 disabled:opacity-50 text-white rounded-lg text-sm font-medium transition-colors"
    >
      <Download className="w-4 h-4" />
      {loading ? "Exporting..." : `Export ${format.toUpperCase()}`}
    </button>
  );
}
