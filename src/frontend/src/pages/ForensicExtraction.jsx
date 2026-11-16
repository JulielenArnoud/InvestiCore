import { useEffect, useState } from "react";
import { useAuth } from "../context/AuthContext";
import { getForensicExtraction, startForensicExtraction } from "../lib/api";
import "./ForensicExtraction.css";

export function ForensicExtraction() {
  const { token } = useAuth();
  const [caseId, setCaseId] = useState("42");
  const [deviceId, setDeviceId] = useState("DEVICE-001");
  const [progress, setProgress] = useState(null);
  const [error, setError] = useState("");
  const running = progress && !["completed", "failed"].includes(progress.status);

  useEffect(() => {
    if (!running) return undefined;
    const timer = setInterval(async () => {
      try { setProgress(await getForensicExtraction(progress.extraction_id, token)); }
      catch { setError("Não foi possível atualizar o progresso da extração."); }
    }, 400);
    return () => clearInterval(timer);
  }, [progress, running, token]);

  async function handleSubmit(event) {
    event.preventDefault(); setError("");
    try { setProgress(await startForensicExtraction(Number(caseId), deviceId, token)); }
    catch { setError("Não foi possível iniciar a extração."); }
  }

  return <section className="extraction-page"><p className="eyebrow">UC13 · Extração forense</p><h1>Realizar extração forense</h1><p>Inicie a coleta simulada e acompanhe cada etapa sem bloquear a operação.</p>
    <form className="extraction-card" onSubmit={handleSubmit}><label>Caso<input value={caseId} onChange={(e) => setCaseId(e.target.value)} required /></label><label>Dispositivo<input value={deviceId} onChange={(e) => setDeviceId(e.target.value)} required /></label><button disabled={running}>{running ? "Extração em andamento" : "Iniciar extração"}</button></form>
    {error && <p className="extraction-error" role="alert">{error}</p>}
    {progress && <section className="extraction-card" aria-live="polite"><div className="status-row"><strong>Status: {progress.status}</strong><span>{progress.percentage}%</span></div><progress value={progress.percentage} max="100">{progress.percentage}%</progress>{progress.report && <div className="report"><h2>Relatorio gerado</h2><p>{progress.report.summary}</p><p>Arquivos recuperados: {progress.report.recovered_files}</p><code>{progress.report.integrity_hash}</code></div>}</section>}
  </section>;
}
