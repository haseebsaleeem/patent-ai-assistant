import axios from "axios";

const apiClient = axios.create({
    baseURL: import.meta.env.VITE_API_BASE_URL || "http://localhost:8000",
    headers: { "Content-Type": "application/json" },
    timeout: 60000, // search requests make several Groq calls in sequence — give it room
});

export const searchPatents = (ideaText, topK = 10) =>
    apiClient.post("/api/search", { idea_text: ideaText, top_k: topK }).then((res) => res.data);

export const getHistory = (limit = 20) =>
    apiClient.get(`/api/history?limit=${limit}`).then((res) => res.data);

export const getHistoryItem = (searchId) =>
    apiClient.get(`/api/history/${searchId}`).then((res) => res.data);

export const deleteHistoryItem = (searchId) =>
    apiClient.delete(`/api/history/${searchId}`).then((res) => res.data);

export default apiClient;