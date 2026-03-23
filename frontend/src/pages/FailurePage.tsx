import { type FormEvent, useState } from "react";
import type { FailurePredictionResponse, PredictionRequest } from "../types";
import { API_URL, generateJSONFile } from "../utils";

const initialForm: PredictionRequest = {
  Type: "L",
  air_temp: 0,
  process_temp: 0,
  rotational_speed: 0,
  torque: 0,
  tool_wear: 0
};

function FailurePage() {
  const [form, setForm] = useState<PredictionRequest>(initialForm);
  const [result, setResult] = useState<FailurePredictionResponse | null>(null);
  const [loading, setLoading] = useState(false);
  const [error, setError] = useState<string | null>(null);

  const handleSubmit = async (event: FormEvent) => {
    event.preventDefault();
    setLoading(true);
    setError(null);
    setResult(null);

    try {
      generateJSONFile(form, "failure_prediction_input.json");

      const response = await fetch(`${API_URL}/predict_failure`, {
        method: "POST",
        headers: { "Content-Type": "application/json" },
        body: JSON.stringify(form)
      });

      if (!response.ok) {
        throw new Error(`HTTP error! status: ${response.status}`);
      }

      const parsedResult = (await response.json()) as FailurePredictionResponse;

      if (parsedResult.success === false) {
        setError(parsedResult.error || "Request failed.");
        return;
      }

      setResult(parsedResult);
    } catch (submitError) {
      const message =
        submitError instanceof Error
          ? submitError.message
          : "Unknown error occurred";
      setError(`${message}. Make sure backend runs on ${API_URL}`);
    } finally {
      setLoading(false);
    }
  };

  const updateNumberField = (
    key:
      | "air_temp"
      | "process_temp"
      | "rotational_speed"
      | "torque"
      | "tool_wear",
    value: string
  ) => {
    setForm((previous) => ({
      ...previous,
      [key]: Number(value)
    }));
  };

  return (
    <div className="container">
      <h1>Predict Machine Failure</h1>

      <form className="form-container" onSubmit={handleSubmit}>
        <label>Machine Type</label>
        <select
          value={form.Type}
          onChange={(event) =>
            setForm((previous) => ({ ...previous, Type: event.target.value as "L" | "M" | "H" }))
          }
        >
          <option value="L">Low Quality</option>
          <option value="M">Medium Quality</option>
          <option value="H">High Quality</option>
        </select>

        <label>Air Temperature (K)</label>
        <input
          type="number"
          required
          value={form.air_temp}
          onChange={(event) => updateNumberField("air_temp", event.target.value)}
        />

        <label>Process Temperature (K)</label>
        <input
          type="number"
          required
          value={form.process_temp}
          onChange={(event) => updateNumberField("process_temp", event.target.value)}
        />

        <label>Rotational Speed (RPM)</label>
        <input
          type="number"
          required
          value={form.rotational_speed}
          onChange={(event) => updateNumberField("rotational_speed", event.target.value)}
        />

        <label>Torque (Nm)</label>
        <input
          type="number"
          required
          value={form.torque}
          onChange={(event) => updateNumberField("torque", event.target.value)}
        />

        <label>Tool Wear (minutes)</label>
        <input
          type="number"
          required
          value={form.tool_wear}
          onChange={(event) => updateNumberField("tool_wear", event.target.value)}
        />

        <button type="submit" disabled={loading}>
          {loading ? "Processing prediction..." : "Predict"}
        </button>
      </form>

      <div className="result-box">
        {error && <p style={{ color: "#ff4444" }}>Error: {error}</p>}
        {!error && result && (
          <>
            <h3 style={{ color: "#4caf50" }}>Prediction Result</h3>
            <p>
              <b>Prediction:</b>{" "}
              <span
                style={{
                  color: result.failure_prediction === "Failure" ? "#ff4444" : "#4caf50"
                }}
              >
                {result.failure_prediction}
              </span>
            </p>
            <p>
              <b>AI Insights:</b>
            </p>
            <p style={{ marginTop: "10px", lineHeight: 1.6 }}>{result.ai_message}</p>
          </>
        )}
      </div>
    </div>
  );
}

export default FailurePage;
