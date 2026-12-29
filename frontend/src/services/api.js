const API_BASE_URL =
  import.meta.env.VITE_API_BASE_URL || "http://127.0.0.1:8000/api/";

export async function apiRequest(endpoint, options = {}) {
  // Check common local storage keys for auth tokens
  const token =
    localStorage.getItem("token") ||
    localStorage.getItem("auth_token") ||
    localStorage.getItem("accessToken") ||
    localStorage.getItem("jwt_token");

  const cleanEndpoint = endpoint.replace(/^\/+/, "");

  const response = await fetch(`${API_BASE_URL}${cleanEndpoint}`, {
    ...options,
    headers: {
      "Content-Type": "application/json",
      ...(token ? { Authorization: `Token ${token}` } : {}),
      ...options.headers,
    },
  });

  const data = await response.json().catch(() => ({}));

  if (!response.ok) {
    const message =
      typeof data === "object"
        ? Object.values(data).flat().join(" ")
        : "Request failed.";

    throw new Error(message || "Request failed.");
  }

  return data;
}

export async function loginUser(usernameOrEmail, password) {
  const data = await apiRequest("auth/login/", {
    method: "POST",
    body: JSON.stringify({
      username_or_email: usernameOrEmail,
      password,
    }),
  });

  // Automatically store token on successful login
  const token = data.token || data.key || data.access;
  if (token) {
    localStorage.setItem("token", token);
  }

  return data;
}

export function registerCustomer(formData) {
  return apiRequest("auth/register/", {
    method: "POST",
    body: JSON.stringify(formData),
  });
}

export function logoutUser() {
  localStorage.removeItem("token");
  localStorage.removeItem("auth_token");
  localStorage.removeItem("accessToken");
  localStorage.removeItem("jwt_token");
}
