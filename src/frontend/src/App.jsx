import { Route, Routes } from "react-router-dom";
import { AppLayout } from "./layouts/AppLayout";
import { Login } from "./pages/Login";
import { Dashboard } from "./pages/Dashboard";
import { ProtectedRoute } from "./components/ProtectedRoute";
import { PROTECTED_ROUTES } from "./data/routesConfig";
import InvestigationRequestForm from "./components/InvestigationRequestForm";
import DossieWorkspace from "./components/DossieWorkspace";
import AssignTaskForm from "./components/AssignTaskForm";
import EvidenceWorkspace from "./pages/EvidenceWorkspace";
import "./App.css";
import { Register } from "./pages/Register";

function Placeholder({ title }) {
  return <h2>{title} (em construção)</h2>;
}

// Telas reais já implementadas, por path.
const PATH_COMPONENTS = {
  "/solicitar-investigacao": InvestigationRequestForm,
  "/criar-dossie": DossieWorkspace,
  "/atribuir-tarefas": AssignTaskForm,
  "/enviar-evidencias": EvidenceWorkspace,
  "/consultar-evidencias": EvidenceWorkspace,
};

// Agrupa caminhos repetidos e reúne os perfis autorizados.
// Ex.: /consultar-evidencias pode ser acessada por Investigador e Perito Forense.
const ROUTES_BY_PATH = Object.values(
  PROTECTED_ROUTES.reduce((routes, route) => {
    if (!routes[route.path]) {
      routes[route.path] = {
        path: route.path,
        label: route.label,
        roles: [],
      };
    }

    routes[route.path].roles.push(route.role);
    return routes;
  }, {}),
);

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

        {ROUTES_BY_PATH.map(({ path, label, roles }) => {
          const Component = PATH_COMPONENTS[path];

          return (
            <Route
              key={path}
              path={path}
              element={
                <ProtectedRoute allowedRoles={roles}>
                  {Component ? <Component /> : <Placeholder title={label} />}
                </ProtectedRoute>
              }
            />
          );
        })}
      </Route>
    </Routes>
  );
}