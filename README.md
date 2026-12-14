<div align="center">
<picture>
    <source media="(prefers-color-scheme: dark)" srcset="src/frontend/public/investicore-logo-transparent.png" />
    <img src="src/frontend/public/investicore-logo.png" alt="Logo InvestiCore" width="420" />
  </picture>

  <p><strong>Mais que informação, resultados.</strong></p>
  <p>Sistema web para organizar e acompanhar o fluxo de investigações corporativas.</p>

  <a href="https://github.com/JulielenArnoud/InvestiCore"><img src="https://img.shields.io/badge/status-em%20desenvolvimento-1688e8" alt="Status: em desenvolvimento" /></a>
  <img src="https://img.shields.io/badge/backend-FastAPI-009688?logo=fastapi&logoColor=white" alt="Backend FastAPI" />
  <img src="https://img.shields.io/badge/frontend-React-149eca?logo=react&logoColor=white" alt="Frontend React" />
  <img src="https://img.shields.io/badge/arquitetura-em%20camadas-6d28d9" alt="Arquitetura em camadas" />
  <img src="https://img.shields.io/badge/licença-acadêmico-64748b" alt="Projeto acadêmico" />
</div>

---

## Sobre o projeto

O InvestiCore é um sistema web para apoiar uma agência de investigação corporativa na organização de solicitações, dossiês, tarefas, evidências e atividades relacionadas aos casos.

O MVP foi pensado para conectar as etapas principais do trabalho, desde a solicitação de uma investigação até o acompanhamento das tarefas, o registro de evidências com trilha de auditoria, o controle de despesas e a geração e consulta de faturas.

## Contexto acadêmico

Este projeto é desenvolvido como trabalho da disciplina Resolução de Problemas IV, do curso de Engenharia de Software da Universidade Federal do Pampa (Unipampa), Campus Alegrete.

O acompanhamento da disciplina é feito por entregas semanais, com o [quadro de issues do repositório](https://github.com/JulielenArnoud/InvestiCore/issues) servindo como registro de progresso do grupo ao longo do desenvolvimento do MVP.

## Funcionalidades no escopo do MVP

- Acesso ao sistema com perfis e permissões por função (RBAC), controle de acesso por dono do recurso (ABAC), registro das tentativas de acesso negado e limite de tentativas de login.
- Apresentação pública da agência e acesso à tela de login.
- Registro de solicitações de investigação.
- Criação e organização de dossiês e entidades investigadas.
- Atribuição e visualização de tarefas.
- Registro de atividades de campo.
- Envio e consulta de evidências, com trilha de auditoria imutável.
- Registro e exclusão de despesas, geração, consulta, impressão e baixa de faturas, com pagamento via PIX e hash SHA-256.
- Interface adaptada aos diferentes perfis de usuário (Cliente, Back Office Analyst, Head of Investigation, Investigador, Forensic Expert).

O projeto está em desenvolvimento. O [quadro de issues](https://github.com/JulielenArnoud/InvestiCore/issues) indica o andamento de cada funcionalidade.

## Tecnologias

| Camada | Tecnologias |
| --- | --- |
| Frontend | React, JavaScript, Vite, React Router e CSS |
| Backend | Python 3.12+, FastAPI, Pydantic, SQLAlchemy/SQLModel |
| Autenticação | JWT, hash de senha com Argon2 |
| Persistência | SQLite no ambiente local, com estrutura preparada para banco relacional |
| Qualidade | Pytest e Ruff no backend, ESLint no frontend |
| Gerenciamento de dependências | uv no backend e npm no frontend |
| Documentação | Markdown, diagramas de casos de uso e diagramas de sequência |

## Arquitetura

O sistema segue uma arquitetura em camadas, dividida em frontend e backend. O frontend apresenta as telas e consome a API HTTP. No backend, as rotas recebem as requisições, validam os dados com schemas e encaminham as operações para os casos de uso, que acessam os repositórios. As listagens de tarefas e de atividades de campo seguem esse fluxo de rota, caso de uso e repositório, sem acesso direto ao banco pela rota. As regras centrais ficam isoladas na camada de domínio, onde também estão os padrões de projeto aplicados: Factory Method na criação de despesas, Observer nos eventos de despesas e Strategy no cálculo de cobrança das faturas. Em algumas partes, como atividades de campo e faturamento, portas (interfaces) desacoplam os casos de uso da persistência, que é implementada na camada de infraestrutura.

```mermaid
flowchart LR
    U[Pessoa usuária] --> FE[Frontend React]
    FE -->|HTTP / JSON| API[API FastAPI]
    API --> S[Rotas e schemas]
    S --> UC[Casos de uso]
    UC --> D[Domínio]
    UC --> P[Portas de repositório]
    P --> R[Repositórios e adaptadores]
    R --> DB[(Banco de dados)]
```

Detalhes específicos de cada parte estão nos READMEs próprios, em `src/backend/README.md` e `src/frontend/README.md`.

## Estrutura do repositório

```text
InvestiCore/
├── Docs/
│   ├── DesignPatterns/
│   ├── Diagrams/
│   │   ├── ClassDiagrams/
│   │   ├── SequenceDiagrams/
│   │   └── UseCases/
│   ├── Requirements/
│   │   ├── MVP.md
│   │   ├── FunctionalRequirements.md
│   │   ├── NonfunctionalRequirements.md
│   │   ├── RequirementsPrioritization.md
│   │   └── LGPD-Finalidade-Tratamento.md
│   └── UseCases/
├── src/
│   ├── backend/
│   │   ├── app/
│   │   │   ├── application/
│   │   │   │   ├── dtos/
│   │   │   │   ├── ports/
│   │   │   │   └── use_cases/
│   │   │   ├── auth/
│   │   │   ├── core/
│   │   │   ├── domain/
│   │   │   │   └── profiles/
│   │   │   ├── infrastructure/
│   │   │   │   ├── adapters/
│   │   │   │   ├── database/
│   │   │   │   │   ├── models/
│   │   │   │   │   └── repositories/
│   │   │   │   ├── repositories/
│   │   │   │   └── storage/
│   │   │   ├── presentation/
│   │   │   │   └── api/v1/
│   │   │   │       └── schemas/
│   │   │   └── main.py
│   │   ├── tests/
│   │   ├── .env.example
│   │   ├── pyproject.toml
│   │   └── uv.lock
│   ├── database/
│   └── frontend/
│       ├── public/
│       │   ├── investicore-logo.png
│       │   ├── investicore-logo-transparent.png
│       │   └── favicon.svg
│       ├── src/
│       │   ├── components/
│       │   ├── context/
│       │   ├── data/
│       │   ├── layouts/
│       │   ├── lib/
│       │   ├── pages/
│       │   └── services/
│       ├── package.json
│       └── vite.config.js
├── .gitignore
└── README.md
```

## Como executar localmente

### Pré-requisitos

- Python 3.12 ou superior.
- uv (https://docs.astral.sh/uv/).
- Node.js e npm.

### 1. Preparar e iniciar o backend

No PowerShell, a partir da pasta raiz do repositório:

```powershell
cd src/backend
Copy-Item .env.example .env
uv sync
uv run uvicorn app.main:app --reload
```

A API fica disponível em `http://localhost:8000`. A documentação interativa (Swagger) fica em `http://localhost:8000/docs`.

Na primeira execução, o banco `investicore.db` é criado automaticamente. Para popular usuários de teste, um por perfil, rode:

```powershell
uv run python -m app.seed
```

### 2. Iniciar o frontend

Abra outro terminal na raiz do repositório:

```powershell
cd src/frontend
npm install
npm run dev
```

O Vite exibe o endereço local da interface, normalmente `http://localhost:5173`.

### Comandos úteis

```powershell
# Backend: testes
cd src/backend
uv run pytest tests/

# Frontend: lint e build de produção
cd src/frontend
npm run lint
npm run build
```

## Documentação

- [Proposta do MVP](Docs/Requirements/MVP.md)
- [Requisitos funcionais](Docs/Requirements/FunctionalRequirements.md)
- [Requisitos não funcionais](Docs/Requirements/NonfunctionalRequirements.md)
- [Priorização MoSCoW](Docs/Requirements/RequirementsPrioritization.md)
- [Finalidade do tratamento de dados (LGPD)](Docs/Requirements/LGPD-Finalidade-Tratamento.md)
- [Casos de uso](Docs/UseCases/)
- [Diagramas](Docs/Diagrams/)
- [Padrão de projeto Strategy (regras de cobrança)](Docs/DesignPatterns/Strategy-Cobranca.md)
- [Padrão de projeto Chain of Responsibility (validações)](Docs/DesignPatterns/ChainOfResponsibility-Validacoes.md)

## Colaboradores

- Vitória Garcia - vitoriapg.aluno@unipampa.edu.br
- Guilherme Jaques - guilhermejaques.aluno@unipampa.edu.br
- Roger Barros - rogerbarros.aluno@unipampa.edu.br
- Julielen Arnoud - julielendorneles.aluno@unipampa.edu.br
- Juliano Sobroza - julianosobroza.aluno@unipampa.edu.br
- Gustavo Almeida - gustavodoa.aluno@unipampa.edu.br

## Repositório

github.com/JulielenArnoud/InvestiCore

<div align="center">
  <sub>InvestiCore. Projeto acadêmico desenvolvido pelo grupo para a disciplina Resolução de Problemas IV, Engenharia de Software, Unipampa.</sub>
</div>