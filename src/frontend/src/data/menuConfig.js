import { ROLES } from "./mockUsers";

// Cada item vira um link no menu e uma rota protegida em App.jsx.
export const MENU_BY_ROLE = {
  [ROLES.CLIENT]: [
    { label: "Solicitar Investigação", path: "/solicitar-investigacao" },
    { label: "Consultar Faturas", path: "/consultar-faturas" },
  ],

  [ROLES.BACKOFFICE_ANALYST]: [
    { label: "Criar Dossiê", path: "/criar-dossie" },
    { label: "Gerenciar Casos", path: "/gerenciar-casos" },
    { label: "Registrar Despesas", path: "/registrar-despesas" },
    { label: "Gerar Faturas", path: "/gerar-faturas" },
    { label: "Editar Relatórios", path: "/editar-relatorios" },
    { label: "Gerenciar Entidades", path: "/gerenciar-entidades" },
  ],

  [ROLES.HEAD_OF_INVESTIGATION]: [
    { label: "Atribuir Tarefas", path: "/atribuir-tarefas" },
    { label: "Aprovar Relatórios", path: "/aprovar-relatorios" },
    { label: "Monitorar Equipe via GPS", path: "/monitorar-equipe" },
  ],

  [ROLES.INVESTIGATOR]: [
    { label: "Visualizar Tarefas", path: "/visualizar-tarefas" },
    { label: "Registrar Atividades de Campo", path: "/registrar-atividades" },
    { label: "Consultar Dados OSINT", path: "/consultar-osint" },
    { label: "Consultar Vínculos", path: "/consultar-vinculos" },
    { label: "Consultar Metadados", path: "/consultar-metadados" },
    { label: "Consultar Geolocalização", path: "/consultar-geolocalizacao" },
    { label: "Acionar SOS", path: "/acionar-sos" },
    { label: "Consultar Evidências", path: "/consultar-evidencias" },
  ],

  [ROLES.FORENSIC_EXPERT]: [
    { label: "Enviar Evidências", path: "/enviar-evidencias" },
    { label: "Realizar Extração Forense", path: "/extracao-forense" },
    { label: "Consultar Evidências", path: "/consultar-evidencias" },
    { label: "Solicitar Análise de Vídeo", path: "/solicitar-analise-video" },
    { label: "Resultados de Análise de Vídeo", path: "/resultados-analise-video" },
  ],
};