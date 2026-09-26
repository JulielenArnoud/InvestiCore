import { Link } from "react-router-dom";
import { useAuth } from "../context/AuthContext";
import { MENU_BY_ROLE } from "../data/menuConfig";
import { ROLES } from "../data/mockUsers";

const ACTION_DETAILS = {
  "/atribuir-tarefas": {
    icon: "person-add",
    description: "Distribua investigações para sua equipe.",
    quickDescription: "Gerencie novas solicitações de investigação.",
  },
  "/aprovar-relatorios": {
    icon: "report",
    description: "Revise e aprove os relatórios enviados pela equipe.",
    quickDescription: "Revise os relatórios da equipe e mantenha o controle.",
  },
  "/monitorar-equipe": {
    icon: "location",
    description: "Acompanhe a localização da sua equipe.",
    quickDescription: "Visualize a localização da equipe.",
  },
};

function DashboardIcon({ name }) {
  const commonProps = {
    viewBox: "0 0 24 24",
    "aria-hidden": true,
    focusable: false,
  };

  if (name === "person-add") {
    return (
      <svg {...commonProps}>
        <circle cx="9" cy="8" r="3.5" />
        <path d="M2.5 20v-1.5a6.5 6.5 0 0 1 13 0V20" />
        <path d="M19 8v7M15.5 11.5h7" />
      </svg>
    );
  }

  if (name === "report") {
    return (
      <svg {...commonProps}>
        <path d="M6 2.5h8l4 4V21H6z" />
        <path d="M14 2.5v5h5M9 12h6M9 16h6" />
      </svg>
    );
  }

  return (
    <svg {...commonProps}>
      <path d="M20 10c0 5-8 12-8 12S4 15 4 10a8 8 0 1 1 16 0Z" />
      <circle cx="12" cy="10" r="2.5" />
    </svg>
  );
}

export function Dashboard() {
  const { user } = useAuth();
  const items = MENU_BY_ROLE[user?.role] ?? [];
  const isHead = user?.role === ROLES.HEAD_OF_INVESTIGATION;
  const isClient = user?.role === ROLES.CLIENT;
  const isForensicExpert = user?.role === "Forensic Expert";
  const isBackOfficeAnalyst = user?.role === "Back-Office Analyst";

  const greeting = isHead
    ? "Olá, Chefe"
    : isClient
      ? "Olá, Cliente"
      : isForensicExpert
        ? "Olá, Perito"
        : isBackOfficeAnalyst
          ? "Olá, Analista"
          : `Olá, ${user?.name ?? ""}`;

  return (
    <main className="dashboard">
      <section className="dashboard-intro">
        <p className="dashboard-greeting">{greeting}</p>

        <h1>
          Bem-vindo ao <span>InvestiCore</span>
        </h1>

        <p className="dashboard-description">
          {isHead
            ? "Aqui você gerencia as atividades da equipe e acompanha o andamento das investigações."
            : "Acesse as funcionalidades disponíveis para o seu perfil."}
        </p>
      </section>

      <section
        className="dashboard-actions"
        aria-label="Funcionalidades disponíveis"
      >
        {items.map((item) => {
          const details = ACTION_DETAILS[item.path] ?? {
            icon: "report",
            description: "Acesse esta funcionalidade do InvestiCore.",
            quickDescription: item.label,
          };

          return (
            <Link
              className="dashboard-action-card"
              to={item.path}
              key={item.path}
            >
              <span className="dashboard-action-icon">
                <DashboardIcon name={details.icon} />
              </span>

              <span className="dashboard-action-copy">
                <strong>{item.label}</strong>
                <span>{details.description}</span>
              </span>

              <span className="dashboard-arrow" aria-hidden="true">
                →
              </span>
            </Link>
          );
        })}
      </section>

      {items.length > 0 && (
        <section className="dashboard-quick-panel">
          <h2>Acesso rápido</h2>

          <div className="dashboard-quick-content">
            <div className="dashboard-quick-links">
              {items.slice(0, 3).map((item) => {
                const details = ACTION_DETAILS[item.path] ?? {
                  icon: "report",
                  quickDescription: item.label,
                };

                return (
                  <Link
                    className="dashboard-quick-link"
                    to={item.path}
                    key={item.path}
                  >
                    <span className="dashboard-quick-icon">
                      <DashboardIcon name={details.icon} />
                    </span>

                    <span className="dashboard-quick-copy">
                      <strong>{item.label}</strong>
                      <span>{details.quickDescription}</span>
                    </span>

                    <span className="dashboard-arrow" aria-hidden="true">
                      →
                    </span>
                  </Link>
                );
              })}
            </div>

            <div className="dashboard-tagline" aria-label="InvestiCore">
              <img
                className="dashboard-watermark"
                src="/favicon.png"
                alt=""
                aria-hidden="true"
              />
              <p>
                Mais que informação,
                <strong> resultados.</strong>
              </p>
            </div>
          </div>
        </section>
      )}
    </main>
  );
}