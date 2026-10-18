import { useEffect, useMemo, useState } from "react";
import { useAuth } from "../context/AuthContext";
import { authFetch } from "../lib/api";
import "./InvestigatorTasks.css";

const SESSION_ERROR = "Sua sessão está desatualizada. Saia e entre novamente.";
const LOAD_ERROR = "Não foi possível carregar suas tarefas.";

export function InvestigatorTasks() {
  const { token, user } = useAuth();
  const [tasks, setTasks] = useState([]);
  const [filter, setFilter] = useState("Todas");
  const userId = user?.id;
  const [loading, setLoading] = useState(userId !== undefined);
  const [loadError, setLoadError] = useState("");

  useEffect(() => {
    if (userId === undefined) {
      return;
    }

    authFetch(`/api/v1/tasks/?investigator_id=${userId}`, token)
      .then(async (response) => {
        if (!response.ok) {
          throw new Error(LOAD_ERROR);
        }
        return response.json();
      })
      .then(setTasks)
      .catch(() => setLoadError(LOAD_ERROR))
      .finally(() => setLoading(false));
  }, [token, userId]);

  // Sem user.id na sessão salva não há como buscar as tarefas; o usuário
  // precisa sair e entrar de novo para renovar a sessão.
  const error = userId === undefined ? SESSION_ERROR : loadError;

  const visible = useMemo(
    () =>
      filter === "Todas"
        ? tasks
        : tasks.filter((task) => task.status === filter),
    [tasks, filter],
  );

  return (
    <section className="tasks-page">
      <header className="tasks-hero">
        <div>
          <p>ÁREA DO INVESTIGADOR</p>
          <h1>Minhas tarefas</h1>
          <span>Acompanhe suas responsabilidades e prazos de investigação.</span>
        </div>
        <aside>
          <strong>{tasks.length}</strong>
          <span>tarefas atribuídas</span>
        </aside>
      </header>

      <div className="tasks-toolbar">
        <label>
          Filtrar por status{" "}
          <select
            value={filter}
            onChange={(event) => setFilter(event.target.value)}
          >
            <option>Todas</option>
            <option>Pendente</option>
            <option>Em andamento</option>
            <option>Concluída</option>
          </select>
        </label>
      </div>

      {loading && <p className="tasks-state">Carregando tarefas...</p>}
      {error && (
        <p className="tasks-error" role="alert">
          {error}
        </p>
      )}

      {!loading && !error && visible.length === 0 && (
        <section className="tasks-empty">
          <span>✓</span>
          <h2>Nenhuma tarefa para exibir</h2>
          <p>Quando uma tarefa for atribuída a você, ela aparecerá aqui.</p>
        </section>
      )}

      <div className="tasks-grid">
        {visible.map((task) => (
          <article className="task-card" key={task.id}>
            <div>
              <small>{task.status}</small>
              <h2>{task.title || task.description}</h2>
              {task.title && <p>{task.description}</p>}
              <p>Prazo: {task.deadline}</p>
            </div>
          </article>
        ))}
      </div>
    </section>
  );
}
