import { useState } from "react";
import { predictImage } from "../api";

export default function Upload({ onPrediction }) {
  const [file, setFile] = useState(null);
  const [preview, setPreview] = useState(null);
  const [result, setResult] = useState(null);
  const [loading, setLoading] = useState(false);

  function extractErrorMessage(error) {
    const responseError = error?.response?.data?.error;
    if (responseError) {
      return responseError;
    }

    const status = error?.response?.status;
    if (status) {
      return `Prediction failed (HTTP ${status})`;
    }

    if (error?.request) {
      return "Cannot reach backend API at http://localhost:5000";
    }

    return error?.message || "Prediction failed";
  }

  function onFileChange(event) {
    const selected = event.target.files?.[0];
    if (!selected) {
      return;
    }
    setFile(selected);
    setPreview(URL.createObjectURL(selected));
  }

  async function onSubmit(event) {
    event.preventDefault();
    if (!file) {
      return;
    }

    try {
      setLoading(true);
      const response = await predictImage(file);
      setResult(response);
      if (onPrediction) {
        onPrediction();
      }
    } catch (error) {
      setResult({ error: extractErrorMessage(error) });
    } finally {
      setLoading(false);
    }
  }

  return (
    <div>
      <form onSubmit={onSubmit} className="stack">
        <input type="file" accept="image/*" onChange={onFileChange} />
        <button disabled={loading || !file} type="submit">
          {loading ? "Detecting..." : "Detect Fire"}
        </button>
      </form>

      {preview && <img className="preview" src={preview} alt="Preview" />}

      {result && !result.error && (
        <div className={`result-card ${result.label === "Fire" ? "fire" : "safe"}`}>
          <p>
            <strong>Result:</strong> {result.label}
          </p>
          <p>
            <strong>Confidence:</strong> {(result.confidence * 100).toFixed(2)}%
          </p>
          {result.warning && (
            <p>
              <strong>Warning Message:</strong> {result.warning.sent ? "Sent" : "Not sent"}
            </p>
          )}
        </div>
      )}

      {result?.error && <p className="error">{result.error}</p>}
    </div>
  );
}
