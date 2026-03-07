"use client";

import { useState } from "react";
import { useRouter } from "next/navigation";
import { BarChart2, AlertCircle } from "lucide-react";
import FileDropzone from "@/components/upload/FileDropzone";
import LoadingSpinner from "@/components/shared/LoadingSpinner";
import { uploadFile, analyzeFile } from "@/lib/api";
import { useAnalysisStore } from "@/store/analysisStore";

type Stage = "idle" | "uploading" | "analyzing" | "error";

export default function HomePage() {
  const router = useRouter();
  const { setUpload, setResult } = useAnalysisStore();

  const [file, setFile] = useState<File | null>(null);
  const [stage, setStage] = useState<Stage>("idle");
  const [error, setError] = useState<string | null>(null);

  const handleAnalyze = async () => {
    if (!file) return;
    setError(null);

    try {
      // Step 1: Upload
      setStage("uploading");
      const uploadRes = await uploadFile(file);
      setUpload(uploadRes);

      // Step 2: Analyze
      setStage("analyzing");
      const analysisRes = await analyzeFile(uploadRes.session_id);
      setResult(analysisRes);

      router.push("/dashboard");
    } catch (err) {
      setError(err instanceof Error ? err.message : "An unexpected error occurred.");
      setStage("error");
    }
  };

  const isLoading = stage === "uploading" || stage === "analyzing";

  return (
    <main className="min-h-screen flex flex-col items-center justify-center p-6">
      <div className="w-full max-w-xl">
        {/* Header */}
        <div className="flex items-center gap-3 mb-8">
          <div className="p-2 bg-blue-600 rounded-lg">
            <BarChart2 className="w-6 h-6 text-white" />
          </div>
          <div>
            <h1 className="text-2xl font-bold text-white">Financial Analyzer</h1>
            <p className="text-slate-400 text-sm">
              Upload a financial statement to extract key metrics
            </p>
          </div>
        </div>

        {/* Upload card */}
        <div className="bg-slate-800/50 border border-slate-700 rounded-2xl p-6 flex flex-col gap-5">
          <FileDropzone onFile={setFile} disabled={isLoading} />

          {/* Status */}
          {isLoading && (
            <div className="flex justify-center py-2">
              <LoadingSpinner
                label={
                  stage === "uploading"
                    ? "Uploading file..."
                    : "Extracting and analyzing metrics..."
                }
              />
            </div>
          )}

          {error && (
            <div className="flex items-start gap-2 text-red-400 text-sm bg-red-950/30 border border-red-800/40 rounded-lg p-3">
              <AlertCircle className="w-4 h-4 mt-0.5 shrink-0" />
              <span>{error}</span>
            </div>
          )}

          <button
            onClick={handleAnalyze}
            disabled={!file || isLoading}
            className="w-full py-3 bg-blue-600 hover:bg-blue-500 disabled:opacity-40 disabled:cursor-not-allowed text-white font-semibold rounded-xl transition-colors"
          >
            {isLoading ? "Processing..." : "Analyze Document"}
          </button>
        </div>

        {/* Supported formats */}
        <p className="text-center text-slate-500 text-xs mt-4">
          Supports PDF, XLSX, XLS, and CSV — English and Spanish documents
        </p>
      </div>
    </main>
  );
}
