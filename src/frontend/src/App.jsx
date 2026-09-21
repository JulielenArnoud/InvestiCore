import { Route, Routes } from "react-router-dom";
import { AppLayout } from "./layouts/AppLayout";
import { Login } from "./pages/Login";
import { Dashboard } from "./pages/Dashboard";
import { ProtectedRoute } from "./components/ProtectedRoute";
import { PROTECTED_ROUTES } from "./data/routesConfig";
import "./App.css";
import { Register } from "./pages/Register";

function Placeholder({ title }) {
  return <h2>{title} (em construção)</h2>;
}

export default function App() {
  return (
    <Routes>
      <Route path="/login" element={<Login />} />
      <Route path="/register" element={<Register />} />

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

        {PROTECTED_ROUTES.map(({ path, label, role }) => (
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