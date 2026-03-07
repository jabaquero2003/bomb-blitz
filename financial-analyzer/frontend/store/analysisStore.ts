import { create } from "zustand";
import { AnalysisResult, UploadResponse } from "@/types/financial";

interface AnalysisStore {
  upload: UploadResponse | null;
  result: AnalysisResult | null;
  setUpload: (upload: UploadResponse) => void;
  setResult: (result: AnalysisResult) => void;
  reset: () => void;
}

export const useAnalysisStore = create<AnalysisStore>((set) => ({
  upload: null,
  result: null,
  setUpload: (upload) => set({ upload }),
  setResult: (result) => set({ result }),
  reset: () => set({ upload: null, result: null }),
}));
