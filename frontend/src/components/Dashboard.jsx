import FireMap from "./FireMap";
import TrendChart from "./TrendChart";

export default function Dashboard({ history, trends, hotspots, warnings }) {
  return (
    <div className="dashboard-grid">
      <div className="panel-sub">
        <h3>Weekly Risk Trend</h3>
        <TrendChart trends={trends} />
      </div>
      <div className="panel-sub">
        <h3>Australia Hotspots</h3>
        <FireMap hotspots={hotspots} />
      </div>
      <div className="panel-sub full">
        <h3>Recent Predictions</h3>
        <div className="table-wrap">
          <table>
            <thead>
              <tr>
                <th>Time</th>
                <th>Type</th>
                <th>Label</th>
                <th>Confidence</th>
              </tr>
            </thead>
            <tbody>
              {history.map((row) => (
                <tr key={row.id}>
                  <td>{new Date(row.created_at).toLocaleString()}</td>
                  <td>{row.prediction_type}</td>
                  <td>{row.label}</td>
                  <td>
                    {row.confidence !== null && row.confidence !== undefined
                      ? `${(row.confidence * 100).toFixed(1)}%`
                      : "-"}
                  </td>
                </tr>
              ))}
            </tbody>
          </table>
        </div>
      </div>

      <div className="panel-sub full">
        <h3>Warning Log</h3>
        <div className="table-wrap">
          <table>
            <thead>
              <tr>
                <th>Time</th>
                <th>Source</th>
                <th>Label</th>
                <th>Triggered</th>
                <th>Sent</th>
                <th>Channels</th>
                <th>Message</th>
              </tr>
            </thead>
            <tbody>
              {warnings.length === 0 && (
                <tr>
                  <td colSpan={7}>No warning records yet.</td>
                </tr>
              )}
              {warnings.map((row) => (
                <tr key={`w-${row.id}`}>
                  <td>{new Date(row.created_at).toLocaleString()}</td>
                  <td>{row.prediction_type}</td>
                  <td>{row.label}</td>
                  <td>
                    <span className={`status-chip ${row.triggered ? "triggered" : "idle"}`}>
                      {row.triggered ? "YES" : "NO"}
                    </span>
                  </td>
                  <td>
                    <span className={`status-chip ${row.sent ? "sent" : "failed"}`}>
                      {row.sent ? "SENT" : "NOT SENT"}
                    </span>
                  </td>
                  <td>{Array.isArray(row.channels) ? row.channels.join(", ") : "-"}</td>
                  <td>{row.message || "-"}</td>
                </tr>
              ))}
            </tbody>
          </table>
        </div>
      </div>
    </div>
  );
}
