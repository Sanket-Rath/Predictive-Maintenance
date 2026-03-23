import type { PredictionRequest } from "./types";

export const API_URL =
  import.meta.env.VITE_API_URL?.toString() || "/api";

export function generateJSONFile(data: PredictionRequest, filename: string) {
  const jsonStr = JSON.stringify(data, null, 2);
  const blob = new Blob([jsonStr], { type: "application/json" });
  const url = URL.createObjectURL(blob);
  const anchor = document.createElement("a");
  anchor.href = url;
  anchor.download = filename;
  document.body.appendChild(anchor);
  anchor.click();
  document.body.removeChild(anchor);
  URL.revokeObjectURL(url);
}
