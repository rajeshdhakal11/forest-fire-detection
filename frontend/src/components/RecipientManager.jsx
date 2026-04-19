import { useEffect, useState } from "react";
import {
  createRecipient,
  deleteRecipient,
  getRecipients,
  updateRecipient,
} from "../api";

const INITIAL_FORM = {
  name: "",
  email: "",
  phone: "",
  is_active: true,
};

export default function RecipientManager() {
  const [recipients, setRecipients] = useState([]);
  const [form, setForm] = useState(INITIAL_FORM);
  const [loading, setLoading] = useState(false);
  const [error, setError] = useState("");

  async function loadRecipients() {
    const data = await getRecipients();
    setRecipients(data);
  }

  useEffect(() => {
    loadRecipients();
  }, []);

  function updateField(event) {
    const { name, value } = event.target;
    setForm((prev) => ({ ...prev, [name]: value }));
  }

  async function handleCreate(event) {
    event.preventDefault();
    setError("");

    if (!form.email.trim() && !form.phone.trim()) {
      setError("Provide at least one: email or phone.");
      return;
    }

    try {
      setLoading(true);
      await createRecipient({
        name: form.name.trim() || null,
        email: form.email.trim() || null,
        phone: form.phone.trim() || null,
        is_active: true,
      });
      setForm(INITIAL_FORM);
      await loadRecipients();
    } catch (apiError) {
      setError(apiError?.response?.data?.error || "Failed to add recipient");
    } finally {
      setLoading(false);
    }
  }

  async function handleToggleActive(recipient) {
    try {
      await updateRecipient(recipient.id, { is_active: !recipient.is_active });
      await loadRecipients();
    } catch (apiError) {
      setError(apiError?.response?.data?.error || "Failed to update recipient");
    }
  }

  async function handleDelete(recipient) {
    try {
      await deleteRecipient(recipient.id);
      await loadRecipients();
    } catch (apiError) {
      setError(apiError?.response?.data?.error || "Failed to delete recipient");
    }
  }

  return (
    <div>
      <form onSubmit={handleCreate} className="recipient-form">
        <input
          name="name"
          value={form.name}
          onChange={updateField}
          placeholder="Name (optional)"
        />
        <input
          name="email"
          value={form.email}
          onChange={updateField}
          placeholder="Email (optional)"
          type="email"
        />
        <input
          name="phone"
          value={form.phone}
          onChange={updateField}
          placeholder="Phone (optional, +614...)"
        />
        <button type="submit" disabled={loading}>
          {loading ? "Adding..." : "Add Recipient"}
        </button>
      </form>

      {error && <p className="error">{error}</p>}

      <div className="table-wrap">
        <table>
          <thead>
            <tr>
              <th>Name</th>
              <th>Email</th>
              <th>Phone</th>
              <th>Status</th>
              <th>Actions</th>
            </tr>
          </thead>
          <tbody>
            {recipients.length === 0 && (
              <tr>
                <td colSpan={5}>No recipients yet.</td>
              </tr>
            )}
            {recipients.map((recipient) => (
              <tr key={recipient.id}>
                <td>{recipient.name || "-"}</td>
                <td>{recipient.email || "-"}</td>
                <td>{recipient.phone || "-"}</td>
                <td>
                  <span className={`status-chip ${recipient.is_active ? "sent" : "idle"}`}>
                    {recipient.is_active ? "ACTIVE" : "INACTIVE"}
                  </span>
                </td>
                <td className="recipient-actions">
                  <button
                    className="secondary-button"
                    type="button"
                    onClick={() => handleToggleActive(recipient)}
                  >
                    {recipient.is_active ? "Deactivate" : "Activate"}
                  </button>
                  <button
                    className="danger-button"
                    type="button"
                    onClick={() => handleDelete(recipient)}
                  >
                    Delete
                  </button>
                </td>
              </tr>
            ))}
          </tbody>
        </table>
      </div>
    </div>
  );
}
