import { useState } from "react";

const INITIAL = {
  temperature: 38,
  humidity: 20,
  wind_speed: 30,
  rainfall: 0,
};

export default function RiskForm({ onSubmit }) {
  const [form, setForm] = useState(INITIAL);
  const [loading, setLoading] = useState(false);

  function updateField(event) {
    const { name, value } = event.target;
    setForm((prev) => ({ ...prev, [name]: Number(value) }));
  }

  async function handleSubmit(event) {
    event.preventDefault();
    try {
      setLoading(true);
      await onSubmit(form);
    } finally {
      setLoading(false);
    }
  }

  return (
    <form onSubmit={handleSubmit} className="stack">
      <label>
        Temperature (C)
        <input
          name="temperature"
          type="number"
          value={form.temperature}
          onChange={updateField}
        />
      </label>
      <label>
        Humidity (%)
        <input
          name="humidity"
          type="number"
          value={form.humidity}
          onChange={updateField}
        />
      </label>
      <label>
        Wind Speed (km/h)
        <input
          name="wind_speed"
          type="number"
          value={form.wind_speed}
          onChange={updateField}
        />
      </label>
      <label>
        Rainfall (mm)
        <input
          name="rainfall"
          type="number"
          value={form.rainfall}
          onChange={updateField}
        />
      </label>
      <button type="submit" disabled={loading}>
        {loading ? "Calculating..." : "Predict Risk"}
      </button>
    </form>
  );
}
