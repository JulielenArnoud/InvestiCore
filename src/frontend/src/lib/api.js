const API_BASE_URL =
  import.meta.env.VITE_API_URL ?? "http://localhost:8000";


function getErrorMessage(data) {
  if (typeof data?.detail === "string") {
    return data.detail;
  }

  if (Array.isArray(data?.detail)) {
    const emailError = data.detail.some(
      (error) => error?.loc?.includes("email")
    );

    if (emailError) {
      return "Informe um endereço de e-mail válido.";
    }

    return "Os dados informados são inválidos. Verifique os campos e tente novamente.";
  }

  return "Não foi possível entrar. Tente novamente.";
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
        message:
          "O servidor retornou uma resposta de autenticação inválida.",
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


export async function authFetch(path, token, options = {}) {
  try {
    return await fetch(`${API_BASE_URL}${path}`, {
      ...options,
      headers: {
        ...(options.headers ?? {}),
        Authorization: `Bearer ${token}`,
      },
    });
  } catch (requestError) {
    console.error("Authenticated request failed:", requestError);
    throw requestError;
  }
}