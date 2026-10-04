import { Link, Navigate, useLocation } from "react-router-dom";
import { useAuth } from "../context/AuthContext";

// allowedRoles: opcional. Se omitido, qualquer usuário autenticado passa.
// Se informado, só os perfis da lista têm acesso.
export function ProtectedRoute({ children, allowedRoles }) {
  const { user } = useAuth();
  const location = useLocation();

  if (!user) {
    return <Navigate to="/login" state={{ from: location.pathname }} replace />;
  }

  if (allowedRoles && !allowedRoles.includes(user.role)) {
    // O registro da tentativa é feito no backend (tabela access_denied_log)
    // quando a API responde 403; aqui só informamos o usuário.
    return (
      <main role="alert" style={{ maxWidth: 520, margin: "4rem auto", padding: "0 1rem" }}>
        <h1>Acesso negado</h1>
        <p>Seu perfil ({user.role}) não tem permissão para acessar esta página.</p>
        <Link to="/">Voltar ao início</Link>
      </main>
    );
  }

  return children;
}