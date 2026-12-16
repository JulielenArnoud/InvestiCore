import { Outlet } from "react-router-dom";
import { Nav } from "../components/Nav";
import { useAuth } from "../context/AuthContext";
import "./AppLayout.css";

const ROLE_LABELS = {
  Client: "Cliente",
  "Back-Office Analyst": "Analista Back-Office",
  "Head of Investigation": "Chefe de Investigação",
  Investigator: "Investigador",
  "Forensic Expert": "Perito Forense",
};

const HEADER_LABELS = {
  Client: "Cliente",
  "Back-Office Analyst": "Analista",
  "Head of Investigation": "Chefe · Chefe de Investigação",
  "Forensic Expert": "Perito",
};

export function AppLayout() {
  const { user, logout } = useAuth();

  const displayRole = ROLE_LABELS[user?.role] ?? user?.role ?? "";
  const displayUserLabel =
    HEADER_LABELS[user?.role] ??
    `${user?.name ?? ""} · ${displayRole}`;

  return (
    <div className="app-layout">
      <header className="app-header">
        <span className="app-title">InvestiCore</span>

        <div className="app-user">
          <span className="app-user-avatar" aria-hidden="true">
            <svg viewBox="0 0 24 24">
              <circle cx="12" cy="8" r="4" />
              <path d="M4 21v-2a8 8 0 0 1 16 0v2" />
            </svg>
          </span>

          <span className="app-user-label">{displayUserLabel}</span>

          <button onClick={logout}>Sair</button>
        </div>
      </header>

      <div className="app-body">
        <Nav />
        <main className="app-content">
          <Outlet />
        </main>
      </div>
    </div>
  );
}