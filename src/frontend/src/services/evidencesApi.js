import { API_BASE_URL, authFetch } from "../lib/api";

async function readError(response) {
  const data = await response.json().catch(() => null);

  if (response.status === 401) {
    return "Sua sessão expirou. Entre novamente.";
  }

  if (response.status === 403) {
    return "Seu perfil não tem permissão para essa ação.";
  }

  return typeof data?.detail === "string"
    ? data.detail
    : "Não foi possível concluir a operação.";
}

export async function listDossiers(token) {
  const response = await authFetch("/api/v1/dossiers", token);

  if (!response.ok) {
    throw new Error(await readError(response));
  }

  return response.json();
}

export async function listEvidences(token, dossierId) {
  const query = new URLSearchParams({ dossier_id: dossierId });
  const response = await authFetch(`/api/v1/evidences?${query}`, token);

  if (!response.ok) {
    throw new Error(await readError(response));
  }

  return response.json();
}

export function uploadEvidence(
  token,
  { dossierId, file, onProgress },
) {
  return new Promise((resolve, reject) => {
    const formData = new FormData();
    formData.append("dossier_id", dossierId);
    formData.append("file", file);

    // XMLHttpRequest em vez de fetch/authFetch porque só ele expõe o progresso
    // do upload. Por isso um 401 aqui não dispara o evento auth:unauthorized.
    const request = new XMLHttpRequest();
    request.open("POST", `${API_BASE_URL}/api/v1/evidences`);
    request.setRequestHeader("Authorization", `Bearer ${token}`);

    request.upload.addEventListener("progress", (event) => {
      if (event.lengthComputable) {
        onProgress?.(Math.round((event.loaded / event.total) * 100));
      }
    });

    request.addEventListener("load", () => {
      let data = null;

      try {
        data = JSON.parse(request.responseText);
      } catch {
        // O backend pode responder sem JSON em caso de erro inesperado.
      }

      if (request.status >= 200 && request.status < 300) {
        resolve(data);
        return;
      }

      if (request.status === 401) {
        window.dispatchEvent(new Event("auth:unauthorized"));
        reject(new Error("Sua sessão expirou. Entre novamente."));
      } else if (request.status === 403) {
        reject(new Error("Seu perfil não tem permissão para enviar evidências."));
      } else {
        reject(
          new Error(
            typeof data?.detail === "string"
              ? data.detail
              : "Não foi possível enviar a evidência.",
          ),
        );
      }
    });

    request.addEventListener("error", () => {
      reject(new Error("Não foi possível conectar à API."));
    });

    request.send(formData);
  });
}

export async function downloadEvidence(token, evidence) {
  const response = await authFetch(
    `/api/v1/evidences/${evidence.id}/download`,
    token,
  );

  if (!response.ok) {
    throw new Error(await readError(response));
  }

  const blob = await response.blob();
  const objectUrl = URL.createObjectURL(blob);
  const link = document.createElement("a");

  link.href = objectUrl;
  link.download = evidence.filename;
  document.body.appendChild(link);
  link.click();
  link.remove();
  URL.revokeObjectURL(objectUrl);
}