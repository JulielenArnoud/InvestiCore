import { NavLink } from "react-router-dom";
import { useAuth } from "../context/AuthContext";
import { MENU_BY_ROLE } from "../data/menuConfig";

function NavIcon({ path, label }) {
  const commonProps = {
    viewBox: "0 0 24 24",
    "aria-hidden": true,
    focusable: false,
  };

  // Remove acentos para que rótulos como "Relatórios" casem com "relatorio".
  // A ordem dos ifs importa: caminhos específicos vêm antes das buscas por palavra.
  const normalized = `${path} ${label ?? ""}`
    .normalize("NFD")
    .replace(/[\u0300-\u036f]/g, "")
    .toLowerCase();

  if (path === "/painel") {
    return (
      <svg {...commonProps}>
        <path d="m3 10 9-7 9 7v10a1 1 0 0 1-1 1h-5v-6H9v6H4a1 1 0 0 1-1-1z" />
      </svg>
    );
  }

  if (normalized.includes("solicitar-investigacao")) {
    return (
      <svg {...commonProps}>
        <path d="M7 3h7l5 5v13H7a2 2 0 0 1-2-2V5a2 2 0 0 1 2-2Z" />
        <path d="M14 3v5h5M9 13h7M9 17h7M3 7v13a2 2 0 0 0 2 2" />
      </svg>
    );
  }

  if (normalized.includes("fatura")) {
    return (
      <svg {...commonProps}>
        <path d="M6 3h12v18l-3-2-3 2-3-2-3 2z" />
        <path d="M9 8h6M9 12h6M9 16h3" />
      </svg>
    );
  }

    if (path === "/triagem-solicitacoes") {
    return (
      <svg {...commonProps}>
        <path d="M4 13V6a2 2 0 0 1 2-2h12a2 2 0 0 1 2 2v7" />
        <path d="M4 13h4.5l1.5 3h4l1.5-3H20v5a2 2 0 0 1-2 2H6a2 2 0 0 1-2-2z" />
      </svg>
    );
  }

  if (path === "/atribuir-tarefas") {
    return (
      <svg {...commonProps}>
        <circle cx="9" cy="8" r="3.5" />
        <path d="M2.5 20v-1.5a6.5 6.5 0 0 1 13 0V20M19 8v7M15.5 11.5h7" />
      </svg>
    );
  }

  if (path === "/aprovar-relatorios") {
    return (
      <svg {...commonProps}>
        <path d="M6 2.5h8l4 4V21H6z" />
        <path d="M14 2.5v5h5M9 12h6M9 16h6" />
      </svg>
    );
  }

  if (path === "/monitorar-equipe") {
    return (
      <svg {...commonProps}>
        <path d="M20 10c0 5-8 12-8 12S4 15 4 10a8 8 0 1 1 16 0Z" />
        <circle cx="12" cy="10" r="2.5" />
      </svg>
    );
  }

  if (path === "/visualizar-tarefas") {
    return (
      <svg {...commonProps}>
        <path d="M8 6h12M8 12h12M8 18h12" />
        <path d="m3 6 1 1 2-2M3 12l1 1 2-2M3 18l1 1 2-2" />
      </svg>
    );
  }

  if (path === "/enviar-evidencias") {
    return (
      <svg {...commonProps}>
        <path d="M12 16V3M7 8l5-5 5 5M5 14v6a1 1 0 0 0 1 1h12a1 1 0 0 0 1-1v-6" />
      </svg>
    );
  }

  if (path === "/consultar-evidencias") {
    return (
      <svg {...commonProps}>
        <circle cx="10.5" cy="10.5" r="6.5" />
        <path d="m16 16 5 5M8 10.5h5M10.5 8v5" />
      </svg>
    );
  }

  if (normalized.includes("dossie")) {
    return (
      <svg {...commonProps}>
        <path d="M7 3h7l5 5v13H7a2 2 0 0 1-2-2V5a2 2 0 0 1 2-2Z" />
        <path d="M14 3v5h5M9 13h7M9 17h7" />
      </svg>
    );
  }

  if (normalized.includes("caso")) {
    return (
      <svg {...commonProps}>
        <path d="M3 7h7l2 2h9v10a2 2 0 0 1-2 2H5a2 2 0 0 1-2-2z" />
        <path d="M3 7V5a2 2 0 0 1 2-2h5l2 2" />
      </svg>
    );
  }

  if (normalized.includes("despesa")) {
    return (
      <svg {...commonProps}>
        <rect x="3" y="5" width="18" height="14" rx="2" />
        <path d="M3 10h18M7 15h4" />
      </svg>
    );
  }

  if (normalized.includes("relatorio")) {
    return (
      <svg {...commonProps}>
        <path d="M6 2.5h8l4 4V21H6z" />
        <path d="M14 2.5v5h5M9 12h6M9 16h6" />
      </svg>
    );
  }

  if (normalized.includes("entidade")) {
    return (
      <svg {...commonProps}>
        <circle cx="9" cy="8" r="3.5" />
        <path d="M2.5 20v-1.5a6.5 6.5 0 0 1 13 0V20M18 8v6M15 11h6" />
      </svg>
    );
  }

  if (normalized.includes("extracao-forense")) {
    return (
      <svg {...commonProps}>
        <path d="M12 16V3M7 8l5-5 5 5M5 14v6a1 1 0 0 0 1 1h12a1 1 0 0 0 1-1v-6" />
      </svg>
    );
  }

  if (
    normalized.includes("solicitar-analise-de-video") ||
    normalized.includes("solicitar-analise-video")
  ) {
    return (
      <svg {...commonProps}>
        <rect x="3" y="6" width="13" height="12" rx="2" />
        <path d="m16 10 5-3v10l-5-3z" />
      </svg>
    );
  }

  if (
    normalized.includes("resultados-de-analise-de-video") ||
    normalized.includes("resultados-analise-video")
  ) {
    return (
      <svg {...commonProps}>
        <path d="M6 2.5h8l4 4V21H6z" />
        <path d="M14 2.5v5h5M9 12h6M9 16h6" />
      </svg>
    );
  }

  return null;
}

export function Nav() {
  const { user } = useAuth();

  if (!user) return null;

  const items = [
    { label: "Início", path: "/painel" },
    ...(MENU_BY_ROLE[user.role] ?? []),
  ];

  return (
    <nav className="app-nav" aria-label="Navegação do sistema">
      <ul>
        {items.map((item) => (
          <li key={item.path}>
            <NavLink
              to={item.path}
              end={item.path === "/painel"}
              className={({ isActive }) =>
                isActive ? "app-nav-link active" : "app-nav-link"
              }
            >
              <span className="app-nav-icon" aria-hidden="true">
                <NavIcon path={item.path} label={item.label} />
              </span>
              <span>{item.label}</span>
            </NavLink>
          </li>
        ))}
      </ul>
    </nav>
  );
}