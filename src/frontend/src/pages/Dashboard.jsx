import { useAuth } from "../context/AuthContext";
import { MENU_BY_ROLE } from "../data/menuConfig";

export function Dashboard() {
  const { user } = useAuth();
  const items = MENU_BY_ROLE[user.role] ?? [];

  return (
    <div>
      <h2>Bem-vindo, {user.name}</h2>
      <p>Perfil: {user.role}</p>
      <p>Funcionalidades disponíveis para o seu perfil:</p>
      <ul>
        {items.map((item) => (
          <li key={item.path}>{item.label}</li>
        ))}
      </ul>
    </div>
  );
}
