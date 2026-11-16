import { ROLES } from "./roles";

// Cada item vira um link no menu e uma rota protegida em App.jsx.
// Itens fora do escopo do MVP ficam comentados em "Pós-MVP" no fim do arquivo.
export const MENU_BY_ROLE = {
  [ROLES.CLIENT]: [
    { label: "Solicitar Investigação", path: "/solicitar-investigacao" },
    { label: "Consultar Faturas", path: "/consultar-faturas" },
  ],

  [ROLES.BACKOFFICE_ANALYST]: [
    { label: "Triagem de Solicitações", path: "/triagem-solicitacoes" },
    { label: "Criar Dossiê", path: "/criar-dossie" },
    { label: "Registrar Despesas", path: "/registrar-despesas" },
    { label: "Gerar Faturas", path: "/gerar-faturas" },
  ],

  [ROLES.HEAD_OF_INVESTIGATION]: [
    { label: "Atribuir Tarefas", path: "/atribuir-tarefas" },
    { label: "Aprovar Relatórios", path: "/aprovar-relatorios" },
  ],

  [ROLES.INVESTIGATOR]: [
    { label: "Visualizar Tarefas", path: "/visualizar-tarefas" },
    { label: "Registrar Atividades de Campo", path: "/registrar-atividades" },
    { label: "Consultar Evidências", path: "/consultar-evidencias" },
  ],

  [ROLES.FORENSIC_EXPERT]: [
    { label: "Enviar Evidências", path: "/enviar-evidencias" },
    { label: "Realizar Extração Forense", path: "/extracao-forense" },
    { label: "Consultar Evidências", path: "/consultar-evidencias" },
  ],
};

// Pós-MVP (removidos do menu para a demo):
// Gerenciar Casos, Editar Relatórios, Gerenciar Entidades, Monitorar Equipe via GPS,
// Consultar Dados OSINT, Consultar Vínculos, Consultar Metadados,
// Consultar Geolocalização, Acionar SOS, Solicitar/Resultados de Análise de Vídeo.