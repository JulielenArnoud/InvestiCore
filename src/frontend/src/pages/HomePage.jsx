import { useEffect, useState } from "react";
import { Link } from "react-router-dom";
import "./HomePage.css";

const services = [
  {
    image: "/02-investigacao-conjugal.png",
    title: "Investigação Conjugal",
    description:
      "Coleta e análise de informações para esclarecer situações pessoais com discrição e profissionalismo.",
  },
  {
    image: "/03-verificacao-de-antecedentes.png",
    title: "Verificação de Antecedentes",
    description:
      "Levantamento e organização de informações relevantes para apoiar uma avaliação mais segura.",
  },
  {
    image: "/04-localizacao-de-pessoas.png",
    title: "Localização de Pessoas",
    description:
      "Análise de informações que possam auxiliar na localização de pessoas.",
  },
  {
    image: "/05-monitoramento-e-vigilancia.png",
    title: "Monitoramento e Vigilância",
    description:
      "Acompanhamento e organização de informações coletadas durante atividades investigativas.",
  },
];

const features = [
  {
    icon: "◈",
    title: "Sigilo Absoluto",
    description: "A privacidade e a proteção das informações são prioridades.",
  },
  {
    icon: "⌾",
    title: "Resultados Confiáveis",
    description: "Informações organizadas para apoiar decisões seguras.",
  },
  {
    icon: "♙",
    title: "Equipe Especializada",
    description: "Profissionais preparados para diferentes demandas.",
  },
  {
    icon: "◷",
    title: "Agilidade no Atendimento",
    description: "Atendimento organizado para cada necessidade.",
  },
];

const CONTACT_EMAIL = "investicore@unipampa.edu.br";

function ContactDialog({ service, onClose }) {
  const isContact = service === "contact";
  const title = isContact ? "Fale conosco" : service.title;
  const subject = isContact
    ? "Contato pelo site InvestiCore"
    : `Informações sobre ${service.title}`;
  const emailHref = `mailto:${CONTACT_EMAIL}?subject=${encodeURIComponent(subject)}`;

  useEffect(() => {
    function handleKeyDown(event) {
      if (event.key === "Escape") {
        onClose();
      }
    }

    window.addEventListener("keydown", handleKeyDown);
    return () => window.removeEventListener("keydown", handleKeyDown);
  }, [onClose]);

  return (
    <div
      className="landing-dialog-backdrop"
      onMouseDown={(event) => {
        if (event.target === event.currentTarget) onClose();
      }}
    >
      <section
        className="landing-dialog"
        role="dialog"
        aria-modal="true"
        aria-labelledby="landing-dialog-title"
      >
        <button
          className="landing-dialog-close"
          type="button"
          onClick={onClose}
          aria-label="Fechar"
        >
          ×
        </button>

        <p className="landing-eyebrow">
          {isContact ? "CONTATO" : "NOSSOS SERVIÇOS"}
        </p>
        <h2 id="landing-dialog-title">{title}</h2>

        <p className="landing-dialog-description">
          {isContact
            ? "Entre em contato com a InvestiCore para conversar sobre sua necessidade."
            : service.description}
        </p>

        <div className="landing-dialog-contact">
          <a href={emailHref}>{CONTACT_EMAIL}</a>
          <span>Alegrete, RS</span>
        </div>

        <a className="landing-primary-button" href={emailHref}>
          Enviar e-mail <span aria-hidden="true">→</span>
        </a>
      </section>
    </div>
  );
}

export function HomePage() {
  const [activeDialog, setActiveDialog] = useState(null);

  return (
    <div className="landing-page">
      <header className="landing-header">
        <div className="landing-header-content">
          <a className="landing-brand" href="#inicio" aria-label="InvestiCore — Início">
            <img src="/investicore-logo-transparent.png" alt="InvestiCore" />
          </a>

          <nav className="landing-nav" aria-label="Navegação principal">
            <a href="#inicio">Início</a>
            <a href="#sobre">Sobre Nós</a>
            <a href="#servicos">Serviços</a>
            <a href="#contato">Contato</a>
          </nav>

          <Link className="landing-login-button" to="/login">
            Entrar <span aria-hidden="true">→</span>
          </Link>
        </div>
      </header>

      <main>
        <section className="landing-hero" id="inicio">
          <img
            className="landing-hero-image"
            src="/01-hero-investigacao.png"
            alt=""
          />
          <div className="landing-hero-shade" />
          <div className="landing-container landing-hero-content">
            <p className="landing-eyebrow">INVESTICORE</p>
            <h1>
              Informação é poder.
              <br />
              E nós <span>encontramos.</span>
            </h1>
            <p className="landing-hero-description">
              Investigação, análise e informação para apoiar decisões mais
              seguras, com sigilo e profissionalismo.
            </p>
            <Link className="landing-primary-button" to="/login">
              Entrar no sistema <span aria-hidden="true">→</span>
            </Link>
          </div>
        </section>

        <section className="landing-about" id="sobre">
          <div className="landing-container landing-about-content">
            <div className="landing-about-text">
              <p className="landing-eyebrow">SOBRE NÓS</p>
              <h2>Compromisso com a verdade</h2>
              <p>
                A InvestiCore atua na coleta e análise de informações,
                utilizando tecnologia e métodos de investigação para organizar
                dados e auxiliar na tomada de decisões.
              </p>
              <a className="landing-outline-button" href="#servicos">
                Conheça nossos serviços <span aria-hidden="true">→</span>
              </a>
            </div>

            <div className="landing-features">
              {features.map((feature) => (
                <article className="landing-feature" key={feature.title}>
                  <span className="landing-feature-icon" aria-hidden="true">
                    {feature.icon}
                  </span>
                  <h3>{feature.title}</h3>
                  <p>{feature.description}</p>
                </article>
              ))}
            </div>
          </div>
        </section>

        <section className="landing-services" id="servicos">
          <div className="landing-container landing-services-content">
            <div className="landing-services-heading">
              <p className="landing-eyebrow">NOSSOS SERVIÇOS</p>
              <h2>Tipos de investigação</h2>
              <p>
                Soluções para diferentes necessidades, com organização, sigilo
                e profissionalismo.
              </p>
              <button
                className="landing-outline-button"
                type="button"
                onClick={() => setActiveDialog("contact")}
              >
                Fale conosco <span aria-hidden="true">→</span>
              </button>
            </div>

            <div className="landing-services-grid">
              {services.map((service) => (
                <button
                  className="landing-service-card"
                  type="button"
                  key={service.title}
                  onClick={() => setActiveDialog(service)}
                  aria-label={`Ver detalhes: ${service.title}`}
                >
                  <img src={service.image} alt="" />
                  <span className="landing-service-overlay" />
                  <span className="landing-service-title">{service.title}</span>
                  <span className="landing-service-arrow" aria-hidden="true">
                    →
                  </span>
                </button>
              ))}
            </div>
          </div>
        </section>
      </main>

      <footer className="landing-footer" id="contato">
        <div className="landing-container landing-footer-content">
          <a className="landing-footer-home" href="#inicio" aria-label="Voltar ao início">
            <img
              className="landing-footer-logo"
              src="/investicore-logo-transparent.png"
              alt="InvestiCore"
            />
          </a>

          <p>© 2026 InvestiCore. Todos os direitos reservados.</p>

          <div className="landing-contact">
            <button
              type="button"
              onClick={() => setActiveDialog("contact")}
            >
              {CONTACT_EMAIL}
            </button>
            <span>Alegrete, RS</span>
          </div>
        </div>
      </footer>

      {activeDialog && (
        <ContactDialog
          service={activeDialog}
          onClose={() => setActiveDialog(null)}
        />
      )}
    </div>
  );
}