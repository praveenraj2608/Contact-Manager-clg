const API_BASE = "/api/contacts";

export class ApiError extends Error {
  constructor(message, status, details = {}) {
    super(message);
    this.name = "ApiError";
    this.status = status;
    this.details = details;
  }
}

async function request(url, options = {}) {
  const response = await fetch(url, {
    headers: {
      "Content-Type": "application/json",
      ...(options.headers || {}),
    },
    ...options,
  });

  const data = await response.json().catch(() => ({}));

  if (!response.ok) {
    throw new ApiError(
      data.error || "Something went wrong. Please try again.",
      response.status,
      data.details || {}
    );
  }

  return data;
}

export async function listContacts({ query = "", sort = "name" } = {}) {
  const params = new URLSearchParams();
  if (query.trim()) params.set("q", query.trim());
  if (sort) params.set("sort", sort);
  const qs = params.toString();
  return request(qs ? `${API_BASE}?${qs}` : API_BASE);
}

export async function createContact(payload) {
  return request(API_BASE, {
    method: "POST",
    body: JSON.stringify(payload),
  });
}

export async function updateContact(id, payload) {
  return request(`${API_BASE}/${id}`, {
    method: "PUT",
    body: JSON.stringify(payload),
  });
}

export async function deleteContact(id) {
  return request(`${API_BASE}/${id}`, {
    method: "DELETE",
  });
}
