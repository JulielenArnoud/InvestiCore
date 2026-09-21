import { useEffect, useState } from "react";
import { useAuth } from "../context/AuthContext";
import { authFetch } from "../lib/api";

export function InvestigatorTasks() {
  const { token } = useAuth(); const [tasks, setTasks] = useState([]); const [message, setMessage] = useState("");
  useEffect(() => { authFetch("/investigator/tasks", token).then((r) => r.json()).then(setTasks); }, [token]);
  async function submit(event) { event.preventDefault(); const data = Object.fromEntries(new FormData(event.currentTarget)); const response = await authFetch("/investigator/field-activities", token, { method:"POST", headers:{"Content-Type":"application/json"}, body:JSON.stringify({ ...data, task_id:Number(data.task_id) }) }); const body = await response.json(); setMessage(response.ok ? body.message : body.detail); if(response.ok) event.currentTarget.reset(); }
  return <section><h1>Minhas tarefas</h1>{tasks.map((task) => <article key={task.id}><h2>{task.title}</h2><p>{task.status} · Prioridade {task.priority} · Prazo {task.deadline}</p>{task.status === "Em andamento" && <form onSubmit={submit}><input type="hidden" name="task_id" value={task.id}/><input name="description" placeholder="Descricao da atividade" required/><input name="date" type="date" required/><input name="start_time" type="time" required/><input name="end_time" type="time" required/><button>Registrar atividade</button></form>}</article>)}{message && <p role="status">{message}</p>}</section>;
}
