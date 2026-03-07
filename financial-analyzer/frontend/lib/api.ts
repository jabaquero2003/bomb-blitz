import { UploadResponse, AnalysisResult } from "@/types/financial";

const API_BASE = "http://localhost:8000/api";

export async function uploadFile(file: File): Promise<UploadResponse> {
  const form = new FormData();
  form.append("file", file);

  const res = await fetch(`${API_BASE}/upload`, {
    method: "POST",
    body: form,
  });

  if (!res.ok) {
    const err = await res.json().catch(() => ({ detail: "Upload failed" }));
    throw new Error(err.detail || "Upload failed");
  }

  return res.json();
}

export async function analyzeFile(sessionId: string): Promise<AnalysisResult> {
  // Large PDFs (e.g. 100-page annual reports) can take up to 2 minutes to process
  const controller = new AbortController();
  const timeout = setTimeout(() => controller.abort(), 120_000); // 2 min timeout

  try {
    const res = await fetch(`${API_BASE}/analyze/${sessionId}`, {
      method: "POST",
      signal: controller.signal,
    });

    if (!res.ok) {
      const err = await res.json().catch(() => ({ detail: "Analysis failed" }));
      throw new Error(err.detail || "Analysis failed");
    }

    return res.json();
  } catch (err) {
    if (err instanceof Error && err.name === "AbortError") {
      throw new Error("Analysis timed out. The document may be too large or complex. Try a smaller file.");
    }
    throw err;
  } finally {
    clearTimeout(timeout);
  }
}

export async function exportAnalysis(
  sessionId: string,
  format: "csv" | "xlsx"
): Promise<void> {
  const res = await fetch(`${API_BASE}/export/${sessionId}?format=${format}`);

  if (!res.ok) {
    throw new Error("Export failed");
  }

  // Trigger browser file download
  const blob = await res.blob();
  const url = URL.createObjectURL(blob);
  const a = document.createElement("a");
  a.href = url;
  a.download =
    res.headers.get("content-disposition")?.split('filename="')[1]?.replace('"', "") ||
    `analysis.${format}`;
  a.click();
  URL.revokeObjectURL(url);
}
