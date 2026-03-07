/**
 * Format a raw financial value for display.
 * Values are stored as actual numbers (already scaled by unit multiplier).
 */
// eslint-disable-next-line @typescript-eslint/no-unused-vars
export function formatValue(value: number | null, _unit?: string): string {
  if (value === null || value === undefined) return "—";

  const abs = Math.abs(value);
  const sign = value < 0 ? "-" : "";

  // Auto-abbreviate large numbers for readability
  if (abs >= 1_000_000_000) {
    return `${sign}${(abs / 1_000_000_000).toFixed(2)}B`;
  }
  if (abs >= 1_000_000) {
    return `${sign}${(abs / 1_000_000).toFixed(2)}M`;
  }
  if (abs >= 1_000) {
    return `${sign}${(abs / 1_000).toFixed(2)}K`;
  }

  return `${sign}${abs.toFixed(2)}`;
}

export function formatConfidence(confidence: number): string {
  return `${Math.round(confidence * 100)}%`;
}

export function confidenceColor(confidence: number): string {
  if (confidence >= 0.85) return "text-green-400";
  if (confidence >= 0.75) return "text-yellow-400";
  return "text-red-400";
}
