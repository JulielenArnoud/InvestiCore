import { NavLink } from "react-router-dom";
import { useAuth } from "../context/AuthContext";
import { MENU_BY_ROLE } from "../data/menuConfig";

export function Nav() {
  const { user } = useAuth();
  if (!user) return null;

  const items = MENU_BY_ROLE[user.role] ?? [];

  return (
    <nav className="app-nav">
      <ul>
        {items.map((item) => (
          <li key={item.path}>
            <NavLink
              to={item.path}
              className={({ isActive }) => (isActive ? "active" : "")}
            >
              {item.label}
            </NavLink>
          </li>
        ))}
      </ul>
    </nav>
  );
}
