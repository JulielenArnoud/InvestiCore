import { Route, Routes } from "react-router-dom";
import { AppLayout } from "./layouts/AppLayout";
import { Login } from "./pages/Login";
import { Register } from "./pages/Register";
import { Dashboard } from "./pages/Dashboard";
import { HomePage } from "./pages/HomePage";
import { ProtectedRoute } from "./components/ProtectedRoute";
import { PROTECTED_ROUTES } from "./data/routesConfig";
import InvestigationRequestForm from "./components/InvestigationRequestForm";
import DossierWorkspace from "./components/DossierWorkspace";
import AssignTaskForm from "./components/AssignTaskForm";
import EvidenceWorkspace from "./pages/EvidenceWorkspace";
import { ForensicExtraction } from "./pages/ForensicExtraction";
import { InvestigatorTasks } from "./pages/InvestigatorTasks";
import { ReportsApproval } from "./pages/ReportsApproval";
import { TriagemSolicitacoes } from "./pages/TriagemSolicitacoes";
import RegisterExpenseWorkspace from "./components/RegisterExpenseWorkspace";
import GenerateInvoiceWorkspace from "./components/GenerateInvoiceWorkspace";
import ClientInvoicesWorkspace from "./components/ClientInvoicesWorkspace";
import RegisterFieldActivityWorkspace from "./components/RegisterFieldActivityWorkspace";
import "./App.css";

function Placeholder({ title }) {
  return <h2>{title} (em construção)</h2>;
}

const PATH_COMPONENTS = {
  "/solicitar-investigacao": InvestigationRequestForm,
  "/criar-dossie": DossierWorkspace,
  "/atribuir-tarefas": AssignTaskForm,
  "/registrar-despesas": RegisterExpenseWorkspace,
  "/gerar-faturas": GenerateInvoiceWorkspace,
  "/consultar-faturas": ClientInvoicesWorkspace,
  "/registrar-atividades": RegisterFieldActivityWorkspace,
  "/enviar-evidencias": EvidenceWorkspace,
  "/consultar-evidencias": EvidenceWorkspace,
  "/extracao-forense": ForensicExtraction,
  "/visualizar-tarefas": InvestigatorTasks,
  "/aprovar-relatorios": ReportsApproval,
  "/triagem-solicitacoes": TriagemSolicitacoes,
};

// Um mesmo caminho pode aparecer no menu de mais de um perfil
// (ex.: /consultar-evidencias); os perfis são agrupados para gerar
// uma única <Route> por caminho.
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
      <Route path="/" element={<HomePage />} />
      <Route path="/login" element={<Login />} />
      <Route path="/register" element={<Register />} />

      <Route
        element={
          <ProtectedRoute>
            <AppLayout />
          </ProtectedRoute>
        }
      >
        <Route path="painel" element={<Dashboard />} />

        {ROUTES_BY_PATH.map(({ path, label, roles }) => {
          const Component = PATH_COMPONENTS[path];

          return (
            <Route
              key={path}
              path={path.replace(/^\//, "")}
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