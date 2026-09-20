const API_BASE_URL =
  import.meta.env.VITE_API_URL ?? "http://localhost:8000";


export async function loginRequest(email, password) {
  try {
    const response = await fetch(`${API_BASE_URL}/auth/login`, {
      method: "POST",
      headers: {
        "Content-Type": "application/json",
      },
      body: JSON.stringify({
        email,
        password,
      }),
    });

    const data = await response.json().catch(() => null);

    if (!response.ok) {
      return {
        success: false,
        message:
          data?.detail ??
          "Não foi possível entrar. Verifique seu e-mail e senha.",
      };
    }

    if (!data?.access_token || !data?.user) {
      return {
        success: false,
        message: "O servidor retornou uma resposta de autenticação inválida.",
      };
    }

    return {
      success: true,
      token: data.access_token,
      user: data.user,
    };
  } catch (error) {
    console.error("Erro ao realizar login:", error);

    return {
      success: false,
      message:
        "Não foi possível conectar ao servidor. Verifique se o backend está em execução.",
    };
  }
}


export async function authFetch(path, token, options = {}) {
  return fetch(`${API_BASE_URL}${path}`, {
    ...options,
    headers: {
      ...(options.headers ?? {}),
      Authorization: `Bearer ${token}`,
    },
  });
}

async function extractionRequest(path, token, options) {
  const response = await authFetch(path, token, options);
  if (!response.ok) throw new Error("Forensic extraction request failed");
  return response.json();
}

export function startForensicExtraction(caseId, deviceId, token) {
  return extractionRequest("/forensic-extractions", token, { method: "POST", headers: { "Content-Type": "application/json" }, body: JSON.stringify({ case_id: caseId, device_id: deviceId }) });
}

export function getForensicExtraction(extractionId, token) {
  return extractionRequest(`/forensic-extractions/${extractionId}`, token);
}
