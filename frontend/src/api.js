import axios from "axios";

const api = axios.create({ baseURL: "/api" });

// ── User ──
export const createUser = (data) => api.post("/users", data);
export const getUser = (id) => api.get(`/users/${id}`);
export const updateUser = (id, data) => api.patch(`/users/${id}`, data);

// ── Periods ──
export const logPeriod = (uid, start_date, notes = "") =>
  api.post(`/users/${uid}/periods`, { start_date, notes });
export const getPeriods = (uid) => api.get(`/users/${uid}/periods`);
export const deletePeriod = (uid, pid) => api.delete(`/users/${uid}/periods/${pid}`);

// ── Cycle dashboard ──
export const getCycleDashboard = (uid) => api.get(`/users/${uid}/cycle`);

// ── Daily logs ──
export const saveDailyLog = (uid, date, data) => api.put(`/users/${uid}/logs/${date}`, data);
export const getLogs = (uid, days = 30) => api.get(`/users/${uid}/logs?days=${days}`);

// ── AI ──
export const genWorkout = (uid) => api.post(`/users/${uid}/ai/workout`);
export const genMealPlan = (uid, week_start) =>
  api.post(`/users/${uid}/ai/meal-plan`, { week_start });
export const chatNava = (uid, message) =>
  api.post(`/users/${uid}/ai/chat`, { message });
export const dailyCheckin = (uid) => api.post(`/users/${uid}/ai/checkin`);