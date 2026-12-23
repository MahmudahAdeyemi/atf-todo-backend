const BASE_URL = "https://atf-todo-api.onrender.com";

export async function apiFetch(endpoint, options = {}, onUnauthorized) {
  const token = localStorage.getItem("access_token");

  const response = await fetch(`${BASE_URL}${endpoint}`, {
    ...options,
    headers: {
      "Content-Type": "application/json",
      ...(token ? { Authorization: `Bearer ${token}` } : {}),
      ...options.headers,
    },
  });

  if (response.status === 401) {
    localStorage.removeItem("access_token");
    if (onUnauthorized) onUnauthorized();
    throw new Error("Session expired. Please log in again.");
  }

  if (response.status === 404) {
    throw new Error("List or item not found.");
  }

  if (response.status === 409) {
    throw new Error("An account with this email already exists.");
  }

  if (response.status === 422) {
    const errData = await response.json();
    const msg = errData.detail?.[0]?.msg || "Invalid input.";
    throw new Error(msg);
  }

  if (!response.ok) {
    throw new Error(`Error ${response.status}: Something went wrong.`);
  }

  if (response.status === 204) return null;
  return response.json();
}
