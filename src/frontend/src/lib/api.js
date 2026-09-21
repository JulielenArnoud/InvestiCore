const API_BASE_URL =
  import.meta.env.VITE_API_URL ?? "http://localhost:8000";


function getErrorMessage(data) {
  if (typeof data?.detail === "string") {
    return data.detail;
  }

  if (Array.isArray(data?.detail)) {
    const messages = data.detail.map((error) => {
      const field = error?.loc?.at(-1);
      const message = error?.msg ?? "";

      /*
       * Erros gerados pelos validadores personalizados do backend.
       * O Pydantic adiciona "Value error, " antes da mensagem.
       */
      if (message.startsWith("Value error, ")) {
        return message.replace("Value error, ", "");
      }

      /*
       * Erros de validação padrão do Pydantic.
       */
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

    /*
     * Remove mensagens duplicadas antes de exibir.
     */
    const uniqueMessages = [...new Set(messages)];

    return uniqueMessages.join(" ");
  }

  return "Não foi possível concluir a operação. Tente novamente.";
}


export async function loginRequest(email, password) {
  try {
    const response = await fetch(
      `${API_BASE_URL}/auth/login`,
      {
        method: "POST",
        headers: {
          "Content-Type": "application/json",
        },
        body: JSON.stringify({
          email: email.trim(),
          password,
        }),
      }
    );

    const data = await response
      .json()
      .catch(() => null);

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
    console.error(
      "Login request failed:",
      requestError
    );

    return {
      success: false,
      message:
        "Não foi possível conectar ao servidor. Verifique se o backend está em execução.",
    };
  }
}


export async function registerRequest(
  name,
  email,
  password
) {
  try {
    const response = await fetch(
      `${API_BASE_URL}/auth/register`,
      {
        method: "POST",
        headers: {
          "Content-Type": "application/json",
        },
        body: JSON.stringify({
          name: name.trim(),
          email: email.trim(),
          password,
        }),
      }
    );

    const data = await response
      .json()
      .catch(() => null);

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
    console.error(
      "Registration request failed:",
      requestError
    );

    return {
      success: false,
      message:
        "Não foi possível conectar ao servidor. Verifique se o backend está em execução.",
    };
  }
}


export async function authFetch(
  path,
  token,
  options = {}
) {
  try {
    return await fetch(
      `${API_BASE_URL}${path}`,
      {
        ...options,
        headers: {
          ...(options.headers ?? {}),
          Authorization: `Bearer ${token}`,
        },
      }
    );
  } catch (requestError) {
    console.error(
      "Authenticated request failed:",
      requestError
    );

    throw requestError;
  }
}