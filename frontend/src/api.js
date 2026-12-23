const BASE_URL = (import.meta.env.VITE_API_URL || "https://atf-todo-api.onrender.com").replace(/\/$/, "");
// On these two forms a 401 means "wrong email or password", not "session expired".
const AUTH_FORMS = ["/auth/login", "/auth/signup"];

export async function apiFetch(endpoint, options = {}, onUnauthorized) {
  const token = localStorage.getItem("access_token");

  let response;
  try {
    response = await fetch(`${BASE_URL}${endpoint}`, {
      ...options,
      headers: {
        "Content-Type": "application/json",
        ...(token ? { Authorization: `Bearer ${token}` } : {}),
        ...options.headers,
      },
    });
  } catch {
    throw new Error("Can't reach the server. Check your connection and try again.");
  }

  if (response.status === 204) return null;

  const data = await response.json().catch(() => null);

  if (!response.ok) {
    // The backend always sends {"detail": "Message to show the user"}.
    const message =
      typeof data?.detail === "string"
        ? data.detail
        : `Something went wrong (error ${response.status}). Please try again.`;

    if (response.status === 401 && !AUTH_FORMS.includes(endpoint)) {
      localStorage.removeItem("access_token");
      if (onUnauthorized) onUnauthorized();
      throw new Error("Your session has expired. Please log in again.");
    }

    throw new Error(message);
  }

  return data;
}