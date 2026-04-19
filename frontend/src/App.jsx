import { useEffect, useState } from "react";
import { getHistory, getHotspots, getTrends, getWarningHistory, predictRisk } from "./api";
import Dashboard from "./components/Dashboard";
import RecipientManager from "./components/RecipientManager";
import RiskForm from "./components/RiskForm";
import Upload from "./components/Upload";

export default function App() {
  const [riskResult, setRiskResult] = useState(null);
  const [riskError, setRiskError] = useState("");
  const [history, setHistory] = useState([]);
  const [trends, setTrends] = useState([]);
  const [hotspots, setHotspots] = useState([]);
  const [warnings, setWarnings] = useState([]);

  function extractErrorMessage(error) {
    const responseError = error?.response?.data?.error;
    if (responseError) {
      return responseError;
    }

    const status = error?.response?.status;
    if (status) {
      return `Risk prediction failed (HTTP ${status})`;
    }

    if (error?.request) {
      return "Cannot reach backend API at http://localhost:5000";
    }

    return error?.message || "Risk prediction failed";
  }

  async function loadDashboardData() {
    const [historyData, trendsData, hotspotData, warningData] = await Promise.all([
      getHistory(),
      getTrends(),
      getHotspots(),
      getWarningHistory(),
    ]);
    setHistory(historyData);
    setTrends(trendsData);
    setHotspots(hotspotData);
    setWarnings(warningData);
  }

  useEffect(() => {
    loadDashboardData();
  }, []);

  async function handleRiskPredict(formData) {
    try {
      setRiskError("");
      const result = await predictRisk(formData);
      setRiskResult(result);
      await loadDashboardData();
    } catch (error) {
      setRiskResult(null);
      setRiskError(extractErrorMessage(error));
    }
  }

  return (
    <div className="app-shell">
      <header className="hero">
        <h1>Forest Fire Intelligence</h1>
        <p>Australia-focused early warning dashboard for smoke and fire risk.</p>
      </header>

      <main className="grid">
        <section className="panel">
          <h2>Image Fire Detection</h2>
          <Upload onPrediction={loadDashboardData} />
        </section>

        <section className="panel">
          <h2>Weather Risk Prediction</h2>
          <RiskForm onSubmit={handleRiskPredict} />
          {riskError && <p className="error">{riskError}</p>}
          {riskResult && (
            <>
              <div className={`risk-badge ${riskResult.risk_level.toLowerCase()}`}>
                <strong>{riskResult.risk_level} RISK</strong>
                <span>{(riskResult.risk_probability * 100).toFixed(1)}%</span>
              </div>
              {riskResult.warning && (
                <p className="warning-line">
                  Warning Message: {riskResult.warning.sent ? "Sent" : "Not sent"}
                </p>
              )}
            </>
          )}
        </section>

        <section className="panel full">
          <h2>Monitoring Dashboard</h2>
          <Dashboard history={history} trends={trends} hotspots={hotspots} warnings={warnings} />
        </section>

        <section className="panel full">
          <h2>Warning Recipients (PostgreSQL)</h2>
          <RecipientManager />
        </section>
      </main>
    </div>
  );
}
