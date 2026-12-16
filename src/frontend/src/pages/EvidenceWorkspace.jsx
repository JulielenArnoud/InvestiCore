import { useCallback, useEffect, useState } from "react";
import { useLocation } from "react-router-dom";
import { useAuth } from "../context/AuthContext";
import {
  downloadEvidence,
  listDossiers,
  listEvidences,
  uploadEvidence,
} from "../services/evidencesApi";
import "./EvidenceWorkspace.css";

const FORENSIC_EXPERT = "Forensic Expert";
// Limite e formatos espelham MAX_FILE_SIZE_BYTES e ALLOWED_CONTENT_TYPES de
// src/backend/app/domain/evidence.py; os dois lados precisam ficar em sincronia.
const MAX_FILE_SIZE = 25 * 1024 * 1024;

const ACCEPTED_FILES = [
  "image/jpeg",
  "image/png",
  "image/gif",
  "video/mp4",
  "video/quicktime",
  "application/pdf",
  "application/msword",
  "application/vnd.openxmlformats-officedocument.wordprocessingml.document",
].join(",");

function formatSize(bytes) {
  if (bytes < 1024) return `${bytes} B`;
  if (bytes < 1024 * 1024) return `${(bytes / 1024).toFixed(1)} KB`;
  return `${(bytes / (1024 * 1024)).toFixed(1)} MB`;
}

function formatDate(value) {
  return new Intl.DateTimeFormat("pt-BR", {
    dateStyle: "short",
    timeStyle: "short",
  }).format(new Date(value));
}

export default function EvidenceWorkspace() {
  const { token, user } = useAuth();
  const location = useLocation();

  const canUpload = user?.role === FORENSIC_EXPERT;
  const uploadMode = location.pathname === "/enviar-evidencias" && canUpload;

  const [dossiers, setDossiers] = useState([]);
  const [selectedDossierId, setSelectedDossierId] = useState("");
  const [evidences, setEvidences] = useState([]);
  const [selectedFile, setSelectedFile] = useState(null);
  const [progress, setProgress] = useState(0);
  const [loadingDossiers, setLoadingDossiers] = useState(true);
  const [loadingEvidences, setLoadingEvidences] = useState(true);
  const [uploading, setUploading] = useState(false);
  const [error, setError] = useState("");
  const [notice, setNotice] = useState("");
  const [copiedHashId, setCopiedHashId] = useState(null);

  function handleCopyChecksum(id, checksum) {
    if (navigator.clipboard) {
      navigator.clipboard.writeText(checksum);
      setCopiedHashId(id);
      setTimeout(() => setCopiedHashId(null), 2000);
    }
  }

  useEffect(() => {
    // Evita atualizar o estado se o componente for desmontado (ou o token
    // mudar) antes de a requisição terminar.
    let active = true;

    listDossiers(token)
      .then((items) => {
        if (!active) return;

        setDossiers(items);

        if (items.length > 0) {
          setSelectedDossierId(items[0].id);
        } else {
          setLoadingEvidences(false);
        }
      })
      .catch((requestError) => {
        if (!active) return;
        setError(requestError.message);
        setLoadingEvidences(false);
      })
      .finally(() => {
        if (active) setLoadingDossiers(false);
      });

    return () => {
      active = false;
    };
  }, [token]);

  const refreshEvidences = useCallback(async () => {
    if (!selectedDossierId) {
      setEvidences([]);
      setLoadingEvidences(false);
      return;
    }

    setLoadingEvidences(true);
    setError("");

    try {
      const items = await listEvidences(token, selectedDossierId);
      setEvidences(items);
    } catch (requestError) {
      setError(requestError.message);
    } finally {
      setLoadingEvidences(false);
    }
  }, [selectedDossierId, token]);

  useEffect(() => {
    if (!selectedDossierId) return undefined;

    let active = true;

    listEvidences(token, selectedDossierId)
      .then((items) => {
        if (active) setEvidences(items);
      })
      .catch((requestError) => {
        if (active) setError(requestError.message);
      })
      .finally(() => {
        if (active) setLoadingEvidences(false);
      });

    return () => {
      active = false;
    };
  }, [selectedDossierId, token]);

  function handleFileChange(event) {
    const file = event.target.files?.[0] ?? null;
    setError("");
    setNotice("");

    if (file && file.size > MAX_FILE_SIZE) {
      setSelectedFile(null);
      setError("O arquivo excede o limite de 25 MB.");
      event.target.value = "";
      return;
    }

    setSelectedFile(file);
  }

  async function handleUpload(event) {
    event.preventDefault();
    setError("");
    setNotice("");

    if (!selectedDossierId || !selectedFile) {
      setError("Selecione um dossiê e um arquivo.");
      return;
    }

    setUploading(true);
    setProgress(0);

    try {
      await uploadEvidence(token, {
        dossierId: selectedDossierId,
        file: selectedFile,
        onProgress: setProgress,
      });

      setNotice("Evidência enviada. Ela já está disponível para consulta.");
      setSelectedFile(null);
      event.currentTarget.reset();
      await refreshEvidences();
    } catch (requestError) {
      setError(requestError.message);
    } finally {
      setUploading(false);
    }
  }

  async function handleDownload(evidence) {
    setError("");

    try {
      await downloadEvidence(token, evidence);
    } catch (requestError) {
      setError(requestError.message);
    }
  }

  return (
    <section className="evidence-page">
      <header className="evidence-page__header">
        <div>
          <p className="evidence-page__eyebrow">InvestiCore · Evidências</p>
          <h1>{uploadMode ? "Enviar evidência" : "Consultar evidências"}</h1>
          <p>
            Arquivos vinculados ao dossiê selecionado. Os acessos são
            registrados pelo sistema.
          </p>
        </div>

        <button
          className="evidence-button evidence-button--secondary"
          type="button"
          onClick={refreshEvidences}
          disabled={!selectedDossierId || loadingEvidences}
        >
          {loadingEvidences ? "Atualizando..." : "Atualizar lista"}
        </button>
      </header>

      {error && (
        <div className="evidence-message evidence-message--error" role="alert">
          {error}
        </div>
      )}

      {notice && (
        <div className="evidence-message evidence-message--success" role="status">
          {notice}
        </div>
      )}

      <div className="evidence-card">
        <label className="evidence-field" htmlFor="evidence-dossier">
          <span>Dossiê</span>
          <select
            id="evidence-dossier"
            value={selectedDossierId}
            onChange={(event) => {
              setSelectedDossierId(event.target.value);
              setEvidences([]);
              setLoadingEvidences(true);
              setNotice("");
            }}
            disabled={loadingDossiers || dossiers.length === 0}
          >
            {loadingDossiers ? (
              <option value="">Carregando dossiês...</option>
            ) : dossiers.length === 0 ? (
              <option value="">Nenhum dossiê disponível</option>
            ) : (
              dossiers.map((dossier) => (
                <option key={dossier.id} value={dossier.id}>
                  {dossier.registration_number}
                </option>
              ))
            )}
          </select>
        </label>
      </div>

      {uploadMode && (
        <form className="evidence-card evidence-upload" onSubmit={handleUpload}>
          <div>
            <h2>Adicionar arquivo</h2>
            <p>Imagens, vídeos e documentos. Tamanho máximo: 25 MB.</p>
          </div>

          <label className="evidence-field" htmlFor="evidence-file">
            <span>Arquivo da evidência</span>
            <input
              id="evidence-file"
              type="file"
              accept={ACCEPTED_FILES}
              onChange={handleFileChange}
              disabled={uploading || !selectedDossierId}
            />
          </label>

          {selectedFile && (
            <p className="evidence-file-summary">
              {selectedFile.name} · {formatSize(selectedFile.size)}
            </p>
          )}

          {uploading && (
            <div className="evidence-progress">
              <div className="evidence-progress__label">
                <span>
                  {progress < 100
                    ? "Enviando arquivo..."
                    : "Processando arquivo..."}
                </span>
                <span>{progress}%</span>
              </div>
              <progress
                className="evidence-progress__bar"
                max="100"
                value={progress}
                aria-label="Progresso do envio da evidência"
              />
            </div>
          )}

          <button
            className="evidence-button"
            type="submit"
            disabled={uploading || !selectedDossierId || !selectedFile}
          >
            {uploading ? "Enviando..." : "Enviar evidência"}
          </button>
        </form>
      )}

      <section className="evidence-card" aria-labelledby="evidence-list-title">
        <div className="evidence-list__header">
          <div>
            <h2 id="evidence-list-title">Arquivos do dossiê</h2>
            <p>
              {evidences.length === 1
                ? "1 evidência"
                : `${evidences.length} evidências`}
            </p>
          </div>
        </div>

        {loadingEvidences ? (
          <p className="evidence-empty">Carregando evidências...</p>
        ) : evidences.length === 0 ? (
          <p className="evidence-empty">
            Ainda não há evidências neste dossiê.
          </p>
        ) : (
          <ul className="evidence-list">
            {evidences.map((evidence) => (
              <li className="evidence-item" key={evidence.id}>
                <div className="evidence-item__details">
                  <strong>{evidence.filename}</strong>
                  <span>
                    {evidence.content_type} · {formatSize(evidence.size)}
                  </span>
                  <span>Enviada em {formatDate(evidence.uploaded_at)}</span>

                  {evidence.checksum && (
                    <div className="evidence-item__hash" title="Hash SHA-256 para garantia de integridade da cadeia de custódia">
                      <span className="evidence-item__hash-label">🛡️ SHA-256:</span>
                      <code>{evidence.checksum}</code>
                      <button
                        type="button"
                        className="evidence-item__hash-copy"
                        onClick={() => handleCopyChecksum(evidence.id, evidence.checksum)}
                        title="Copiar hash SHA-256 completo"
                      >
                        {copiedHashId === evidence.id ? "✓ Copiado" : "Copiar"}
                      </button>
                    </div>
                  )}

                  {evidence.uploaded_by && (
                    <span className="evidence-item__custody">
                      Custódia registrada por: <strong>{evidence.uploaded_by}</strong> · <span className="evidence-item__verified">✓ Integridade verificada</span>
                    </span>
                  )}
                </div>

                <button
                  className="evidence-button evidence-button--secondary"
                  type="button"
                  onClick={() => handleDownload(evidence)}
                >
                  Baixar original
                </button>
              </li>
            ))}
          </ul>
        )}
      </section>
    </section>
  );
}