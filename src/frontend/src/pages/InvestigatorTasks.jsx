import { useEffect, useMemo, useState } from "react";
import { useAuth } from "../context/AuthContext";
import { authFetch } from "../lib/api";
import "./InvestigatorTasks.css";

export function InvestigatorTasks() {
  const { token } = useAuth();
  const [tasks, setTasks] = useState([]); const [filter, setFilter] = useState("Todas");
  const [loading, setLoading] = useState(true); const [error, setError] = useState("");
  useEffect(() => { authFetch("/investigator/tasks", token).then(async (r) => { if (!r.ok) throw new Error(); return r.json(); }).then(setTasks).catch(() => setError("Nao foi possivel carregar suas tarefas.")).finally(() => setLoading(false)); }, [token]);
  const visible = useMemo(() => filter === "Todas" ? tasks : tasks.filter((task) => task.status === filter), [tasks, filter]);
  return <section className="tasks-page"><header className="tasks-hero"><div><p>AREA DO INVESTIGADOR</p><h1>Minhas tarefas</h1><span>Acompanhe suas responsabilidades e prazos de investigacao.</span></div><aside><strong>{tasks.length}</strong><span>tarefas atribuidas</span></aside></header><div className="tasks-toolbar"><label>Filtrar por status <select value={filter} onChange={(event) => setFilter(event.target.value)}><option>Todas</option><option>Pendente</option><option>Em andamento</option><option>Concluida</option></select></label></div>{loading && <p className="tasks-state">Carregando tarefas...</p>}{error && <p className="tasks-error" role="alert">{error}</p>}{!loading && !error && visible.length === 0 && <section className="tasks-empty"><span>✓</span><h2>Nenhuma tarefa para exibir</h2><p>Quando uma tarefa for atribuida a voce, ela aparecera aqui.</p></section>}<div className="tasks-grid">{visible.map((task) => <article className="task-card" key={task.id}><div><small>{task.status}</small><h2>{task.title}</h2><p>Prazo: {task.deadline}</p></div><button>Ver detalhes</button></article>)}</div></section>;
}
