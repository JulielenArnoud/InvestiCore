import { useCallback, useEffect, useState } from "react";
import { useLocation } from "react-router-dom";
import { useAuth } from "../context/AuthContext";
import {
  downloadEvidence,
  listDossies,
  listEvidences,
  uploadEvidence,
} from "../services/evidencesApi";
import "./EvidenceWorkspace.css";

const FORENSIC_EXPERT = "Forensic Expert";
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

  const [dossies, setDossies] = useState([]);
  const [selectedDossieId, setSelectedDossieId] = useState("");
  const [evidences, setEvidences] = useState([]);
  const [selectedFile, setSelectedFile] = useState(null);
  const [progress, setProgress] = useState(0);
  const [loadingDossies, setLoadingDossies] = useState(true);
  const [loadingEvidences, setLoadingEvidences] = useState(true);
  const [uploading, setUploading] = useState(false);
  const [error, setError] = useState("");
  const [notice, setNotice] = useState("");

  useEffect(() => {
    let active = true;

    listDossies(token)
      .then((items) => {
        if (!active) return;

        setDossies(items);

        if (items.length > 0) {
          setSelectedDossieId(items[0].id);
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
        if (active) setLoadingDossies(false);
      });

    return () => {
      active = false;
    };
  }, [token]);

  const refreshEvidences = useCallback(async () => {
    if (!selectedDossieId) {
      setEvidences([]);
      setLoadingEvidences(false);
      return;
    }

    setLoadingEvidences(true);
    setError("");

    try {
      const items = await listEvidences(token, selectedDossieId);
      setEvidences(items);
    } catch (requestError) {
      setError(requestError.message);
    } finally {
      setLoadingEvidences(false);
    }
  }, [selectedDossieId, token]);

  useEffect(() => {
    if (!selectedDossieId) return undefined;

    let active = true;

    listEvidences(token, selectedDossieId)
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
  }, [selectedDossieId, token]);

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

    if (!selectedDossieId || !selectedFile) {
      setError("Selecione um dossiê e um arquivo.");
      return;
    }

    setUploading(true);
    setProgress(0);

    try {
      await uploadEvidence(token, {
        dossieId: selectedDossieId,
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
          disabled={!selectedDossieId || loadingEvidences}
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
        <label className="evidence-field" htmlFor="evidence-dossie">
          <span>Dossiê</span>
          <select
            id="evidence-dossie"
            value={selectedDossieId}
            onChange={(event) => {
              setSelectedDossieId(event.target.value);
              setEvidences([]);
              setLoadingEvidences(true);
              setNotice("");
            }}
            disabled={loadingDossies || dossies.length === 0}
          >
            {loadingDossies ? (
              <option value="">Carregando dossiês...</option>
            ) : dossies.length === 0 ? (
              <option value="">Nenhum dossiê disponível</option>
            ) : (
              dossies.map((dossie) => (
                <option key={dossie.id} value={dossie.id}>
                  {dossie.registration_number}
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
              disabled={uploading || !selectedDossieId}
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
            disabled={uploading || !selectedDossieId || !selectedFile}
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