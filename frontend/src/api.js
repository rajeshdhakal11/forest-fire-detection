import axios from "axios";

const API = axios.create({
  baseURL: "http://localhost:5000/api",
});

export async function predictImage(file) {
  const formData = new FormData();
  formData.append("image", file);
  const response = await API.post("/predict-image", formData);
  return response.data;
}

export async function predictRisk(payload) {
  const response = await API.post("/predict-risk", payload);
  return response.data;
}

export async function getHistory() {
  const response = await API.get("/history");
  return response.data;
}

export async function getTrends() {
  const response = await API.get("/trends");
  return response.data;
}

export async function getHotspots() {
  const response = await API.get("/australia-hotspots");
  return response.data;
}

export async function getWarningHistory() {
  const response = await API.get("/warning-history");
  return response.data;
}

export async function getRecipients() {
  const response = await API.get("/recipients");
  return response.data;
}

export async function createRecipient(payload) {
  const response = await API.post("/recipients", payload);
  return response.data;
}

export async function updateRecipient(id, payload) {
  const response = await API.patch(`/recipients/${id}`, payload);
  return response.data;
}

export async function deleteRecipient(id) {
  const response = await API.delete(`/recipients/${id}`);
  return response.data;
}
