import { Route, Routes } from "react-router-dom";
import { AppLayout } from "./layouts/AppLayout";
import { Login } from "./pages/Login";
import { Dashboard } from "./pages/Dashboard";
import { InvestigatorTasks } from "./pages/InvestigatorTasks";
import { ProtectedRoute } from "./components/ProtectedRoute";
import { PROTECTED_ROUTES } from "./data/routesConfig";
import "./App.css";

function Placeholder({ title }) {
  return <h2>{title} (em construção)</h2>;
}

export default function App() {
  return (
    <Routes>
      <Route path="/login" element={<Login />} />

      <Route
        path="/"
        element={
          <ProtectedRoute>
            <AppLayout />
          </ProtectedRoute>
        }
      >
        {/* Painel inicial: qualquer perfil autenticado pode ver */}
        <Route index element={<Dashboard />} />
        <Route path="/visualizar-tarefas" element={<ProtectedRoute allowedRoles={["Investigator"]}><InvestigatorTasks /></ProtectedRoute>} />

        {PROTECTED_ROUTES.filter(({ path }) => path !== "/visualizar-tarefas").map(({ path, label, role }) => (
          <Route
            key={path}
            path={path}
            element={
              <ProtectedRoute allowedRoles={[role]}>
                <Placeholder title={label} />
              </ProtectedRoute>
            }
          />
        ))}
      </Route>
    </Routes>
  );
}
