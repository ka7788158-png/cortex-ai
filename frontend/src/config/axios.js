import axios from "axios";

const api = axios.create({
  baseURL: import.meta.env.VITE_API_BASE_URL || "http://localhost:8000/api",
  withCredentials: true, // CRITICAL: allows HttpOnly session_id cookie to be sent/received
});

export default api;
