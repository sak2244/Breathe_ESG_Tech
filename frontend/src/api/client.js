const API_BASE = import.meta.env.VITE_API_URL || "/api";

function getToken() {
  return localStorage.getItem("access_token");
}

export async function api(path, options = {}) {
  const headers = { ...(options.headers || {}) };
  const token = getToken();
  if (token) headers.Authorization = `Bearer ${token}`;
  if (!(options.body instanceof FormData)) {
    headers["Content-Type"] = headers["Content-Type"] || "application/json";
  }
  const res = await fetch(`${API_BASE}${path}`, { ...options, headers });
  if (res.status === 401) {
    localStorage.removeItem("access_token");
    localStorage.removeItem("refresh_token");
    window.location.href = "/login";
    throw new Error("Unauthorized");
  }
  const data = await res.json().catch(() => ({}));
  if (!res.ok) throw new Error(data.detail || JSON.stringify(data) || res.statusText);
  return data;
}

export function login(username, password, organizationId) {
  const body = { username, password };
  if (organizationId) body.organization_id = organizationId;
  return api("/auth/login/", { method: "POST", body: JSON.stringify(body) });
}

export function getMe() {
  return api("/me/");
}

export function listBatches(params = "") {
  return api(`/ingestion/batches/${params ? `?${params}` : ""}`);
}

export function getBatch(id) {
  return api(`/ingestion/batches/${id}/`);
}

export function uploadBatch(sourceType, file) {
  const form = new FormData();
  form.append("source_type", sourceType);
  form.append("file", file);
  return api("/ingestion/batches/", { method: "POST", body: form, headers: {} });
}

export function listRecords(params = "") {
  return api(`/records/${params ? `?${params}` : ""}`);
}

export function getRecord(id) {
  return api(`/records/${id}/`);
}

export function approveRecord(id, notes = "") {
  return api(`/records/${id}/approve/`, {
    method: "POST",
    body: JSON.stringify({ notes }),
  });
}

export function rejectRecord(id, reason = "") {
  return api(`/records/${id}/reject/`, {
    method: "POST",
    body: JSON.stringify({ reason }),
  });
}

export function listAudit(params = "") {
  return api(`/audit/${params ? `?${params}` : ""}`);
}
