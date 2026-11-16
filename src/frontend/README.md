<div align="center">
  <h1>InvestiCore Frontend</h1>
  <p>Interface web do sistema InvestiCore, construída com React e Vite.</p>

  <img src="https://img.shields.io/badge/React-19-149eca?logo=react&logoColor=white" alt="React 19" />
  <img src="https://img.shields.io/badge/Vite-8-646CFF?logo=vite&logoColor=white" alt="Vite" />
  <img src="https://img.shields.io/badge/React%20Router-7-CA4245?logo=reactrouter&logoColor=white" alt="React Router" />
  <img src="https://img.shields.io/badge/lint-ESLint-4B32C3?logo=eslint&logoColor=white" alt="ESLint" />
</div>

---

## Sobre

Este diretório contém a interface web do InvestiCore, responsável pelas telas consumidas pelos diferentes perfis de usuário (Cliente, Back Office Analyst, Head of Investigation, Investigador, Forensic Expert). Consome a API do backend via HTTP. Faz parte do projeto acadêmico da disciplina Resolução de Problemas IV, curso de Engenharia de Software da Unipampa. Veja o README da raiz do repositório para a visão geral do sistema.

## Tecnologias

| Categoria | Tecnologia |
| --- | --- |
| Biblioteca de UI | React 19 |
| Bundler e dev server | Vite |
| Roteamento | React Router |
| Estilização | CSS |
| Qualidade de código | ESLint |

## Estrutura de pastas

```text
src/frontend/
├── public/
│   ├── investicore-logo.png
│   └── favicon.svg
├── src/
│   ├── pages/           Telas da aplicação (uma por rota principal).
│   ├── components/      Componentes reutilizáveis, formulários e navegação.
│   ├── layouts/          Estrutura compartilhada das páginas autenticadas.
│   ├── context/           Estado de autenticação e sessão.
│   ├── services/           Funções que chamam a API do backend.
│   ├── lib/                 Utilitários compartilhados.
│   ├── data/                  Configuração de menus, rotas e dados de apoio.
│   ├── App.jsx
│   └── main.jsx
├── package.json
└── vite.config.js
```

## Páginas principais

| Página | Arquivo | Descrição |
| --- | --- | --- |
| Início | `HomePage.jsx` | Apresentação pública da agência |
| Login | `Login.jsx` | Autenticação de usuários |
| Registro | `Register.jsx` | Cadastro de novos clientes |
| Painel | `Dashboard.jsx` | Painel inicial, adaptado ao perfil logado |
| Tarefas do investigador | `InvestigatorTasks.jsx` | Visualização e registro de atividades de campo |
| Extração forense | `ForensicExtraction.jsx` | Fluxo de extração forense de dispositivos |
| Evidências | `EvidenceWorkspace.jsx` | Envio e consulta de evidências |

## Serviços de API

Cada arquivo em `src/services` concentra as chamadas HTTP de um recurso específico: `dossiersApi.js`, `evidencesApi.js`, `investigatedEntitiesApi.js`, `investigationRequestsApi.js` e `tasksApi.js`. A URL base da API vem da variável `VITE_API_URL` (veja `.env.example`) e, se ela não existir, aponta para `http://localhost:8000`. Todos os serviços usam a constante `API_BASE_URL` de `src/lib/api.js`.

O fluxo de despesas e faturamento usa `services/billingApi.js` e as telas
protegidas por perfil:

| Rota | Perfil | Função |
| --- | --- | --- |
| `/registrar-despesas` | Back-office | Registrar despesas reais e consultar os lançamentos do caso; comprovante opcional |
| `/gerar-faturas` | Back-office | Revisar despesas pendentes e emitir fatura; horas aparecem separadas e não são cobradas |
| `/consultar-faturas` | Cliente | Consultar apenas as faturas vinculadas ao cliente autenticado e abrir o detalhe |

O cliente não envia `client_id`: o backend filtra os resultados usando a sessão
JWT. As telas atualizam o conteúdo após registro/emissão sem recarregar a página.

## Como executar

Pré requisito: Node.js e npm instalados.

```powershell
cd src/frontend
npm install
npm run dev
```

O Vite exibe o endereço local da interface, normalmente `http://localhost:5173`. É necessário que o backend esteja rodando em paralelo para que as telas consigam carregar dados de verdade.

## Build de produção

```powershell
npm run build
```

Os arquivos gerados ficam em `dist/`.

## Lint

```powershell
npm run lint
```
