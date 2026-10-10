export const API_BASE_URL =
  import.meta.env.VITE_API_URL ?? "http://localhost:8000";

function getErrorMessage(data) {
  if (typeof data?.detail === "string") {
    return data.detail;
  }

  // Erros 422 do FastAPI/Pydantic chegam como lista; as mensagens dos
  // field_validator vêm com o prefixo "Value error, ", que é removido.
  if (Array.isArray(data?.detail)) {
    const messages = data.detail.map((error) => {
      const field = error?.loc?.at(-1);
      const message = error?.msg ?? "";

      if (message.startsWith("Value error, ")) {
        return message.replace("Value error, ", "");
      }

      if (field === "email") {
        return "Informe um endereço de e-mail válido.";
      }

      if (field === "name") {
        return "Informe um nome válido.";
      }

      if (field === "password") {
        return "Informe uma senha válida.";
      }

      return "Verifique os dados informados.";
    });

    return [...new Set(messages)].join(" ");
  }

  return "Não foi possível concluir a operação. Tente novamente.";
}

export async function loginRequest(email, password) {
  try {
    const response = await fetch(`${API_BASE_URL}/auth/login`, {
      method: "POST",
      headers: {
        "Content-Type": "application/json",
      },
      body: JSON.stringify({
        email: email.trim(),
        password,
      }),
    });

    const data = await response.json().catch(() => null);

    if (!response.ok) {
      return {
        success: false,
        message: getErrorMessage(data),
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
  } catch (requestError) {
    console.error("Login request failed:", requestError);

    return {
      success: false,
      message:
        "Não foi possível conectar ao servidor. Verifique se o backend está em execução.",
    };
  }
}

export async function registerRequest(name, email, password) {
  try {
    const response = await fetch(`${API_BASE_URL}/auth/register`, {
      method: "POST",
      headers: {
        "Content-Type": "application/json",
      },
      body: JSON.stringify({
        name: name.trim(),
        email: email.trim(),
        password,
      }),
    });

    const data = await response.json().catch(() => null);

    if (!response.ok) {
      return {
        success: false,
        message: getErrorMessage(data),
      };
    }

    return {
      success: true,
      user: data,
    };
  } catch (requestError) {
    console.error("Registration request failed:", requestError);

    return {
      success: false,
      message:
        "Não foi possível conectar ao servidor. Verifique se o backend está em execução.",
    };
  }
}

export async function authFetch(path, token, options = {}) {
  try {
    const response = await fetch(`${API_BASE_URL}${path}`, {
      ...options,
      headers: {
        ...(options.headers ?? {}),
        Authorization: `Bearer ${token}`,
      },
    });

    // token inválido ou expirado: avisa o AuthContext para encerrar a sessão
    if (response.status === 401) {
      window.dispatchEvent(new Event("auth:unauthorized"));
    }

    return response;
  } catch (requestError) {
    console.error("Authenticated request failed:", requestError);
    throw requestError;
  }
}

async function extractionRequest(path, token, options = {}) {
  const response = await authFetch(path, token, options);

  if (!response.ok) {
    const data = await response.json().catch(() => null);

    throw new Error(
      typeof data?.detail === "string"
        ? data.detail
        : "Não foi possível concluir a extração forense.",
    );
  }

  return response.json();
}

export function startForensicExtraction(caseId, deviceId, token) {
  return extractionRequest("/api/v1/forensic-extractions", token, {
    method: "POST",
    headers: {
      "Content-Type": "application/json",
    },
    body: JSON.stringify({
      case_id: caseId,
      device_id: deviceId,
    }),
  });
}

export function getForensicExtraction(extractionId, token) {
  return extractionRequest(
    `/api/v1/forensic-extractions/${extractionId}`,
    token,
  );
}