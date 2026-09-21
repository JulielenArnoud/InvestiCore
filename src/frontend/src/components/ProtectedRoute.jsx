import { Navigate, useLocation } from "react-router-dom";
import { useAuth } from "../context/AuthContext";

// allowedRoles: opcional. Se omitido, qualquer usuário autenticado passa.
// e se informado, só os perfis da lista tmm acesso.
export function ProtectedRoute({ children, allowedRoles }) {
  const { user } = useAuth();
  const location = useLocation();

  if (!user) {
    return <Navigate to="/login" state={{ from: location.pathname }} replace />;
  }

  if (allowedRoles && !allowedRoles.includes(user.role)) {
    // registrar aqui a tentativa de acesso fora do perfil autorizado
    return <Navigate to="/" replace />;
  }

  return children;
}
