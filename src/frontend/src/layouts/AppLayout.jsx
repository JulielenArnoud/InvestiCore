import { Outlet } from "react-router-dom";
import { Nav } from "../components/Nav";
import { useAuth } from "../context/AuthContext";
import "./AppLayout.css";

export function AppLayout() {
  const { user, logout } = useAuth();

  return (
    <div className="app-layout">
      <header className="app-header">
        <span className="app-title">InvestiCore</span>
        <div className="app-user">
          <span>
            {user?.name} · {user?.role}
          </span>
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
