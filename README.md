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
  <img src="https://img.shields.io/badge/arquitetura-hexagonal-6d28d9" alt="Arquitetura hexagonal" />
  <img src="https://img.shields.io/badge/licença-acadêmico-64748b" alt="Projeto acadêmico" />
</div>

---

## Sobre o projeto

O InvestiCore é um sistema web que organiza o trabalho de uma agência de investigação corporativa: solicitações, dossiês, tarefas, evidências e atividades de cada caso.

O MVP foi pensado para conectar as etapas principais do trabalho, desde a solicitação de uma investigação até o acompanhamento das tarefas, o registro de evidências com trilha de auditoria, o controle de despesas e a geração e consulta de faturas.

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
| Backend | Python 3.12+, FastAPI, Pydantic, SQLAlchemy, Alembic |
| Autenticação | JWT, hash de senha com Argon2 |
| Persistência | SQLite no ambiente local, com estrutura preparada para banco relacional |
| Qualidade | Pytest e Ruff no backend, ESLint e Vitest no frontend |
| Integração contínua | GitHub Actions (testes, lint, build e varredura de segredos com Gitleaks) |
| Gerenciamento de dependências | uv no backend e npm no frontend |
| Documentação | Markdown, diagramas de casos de uso e diagramas de sequência |

## Arquitetura

O sistema é dividido em frontend e backend. O frontend apresenta as telas e consome a API HTTP. O backend segue uma arquitetura hexagonal (portas e adaptadores), organizada em camadas: as rotas recebem as requisições, validam os dados com schemas e chamam os casos de uso. Os casos de uso dependem de portas (interfaces), e não do banco. As portas são implementadas por adaptadores na camada de infraestrutura, como os repositórios SQLAlchemy, os repositórios em memória usados nos testes e o adaptador de extração forense. As regras centrais ficam isoladas na camada de domínio, sem depender de banco ou framework.

Padrões de projeto aplicados:

| Padrão | Onde aparece |
| --- | --- |
| Repository | Portas de repositório com versões SQLAlchemy e em memória |
| Adapter | Extração forense simulada e armazenamento de arquivos |
| Strategy | Cálculo de cobrança das faturas |
| Chain of Responsibility | Validações de evidência e de solicitação |
| Observer | Eventos de despesa registrada |
| Factory Method | Criação de despesas |
| State | Status de tarefa, solicitação e relatório |
| Builder | Criação de evidências e tarefas |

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
├── .github/
│   └── workflows/
│       └── ci.yml
├── Docs/
│   ├── DesignPatterns/
│   ├── Diagrams/
│   │   ├── ClassDiagrams/
│   │   ├── ComponentDiagram/
│   │   ├── ExecutableComponentDiagram/
│   │   ├── PackageDiagram/
│   │   ├── SequenceDiagrams/
│   │   └── UseCases/
│   ├── Requirements/
│   │   ├── MVP.md
│   │   ├── FunctionalRequirements.md
│   │   ├── NonfunctionalRequirements.md
│   │   ├── RequirementsPrioritization.md
│   │   └── LGPD-Finalidade-Tratamento.md
│   ├── UseCases/
│   └── PadroesDeProjeto-Vitoria.md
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
│   │   │   ├── main.py
│   │   │   ├── seed.py
│   │   │   └── seed_cases.py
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
│       ├── .env.example
│       ├── package.json
│       └── vite.config.js
├── .gitignore
├── .gitleaks.toml
├── dev.py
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

Para criar também casos de demonstração, usados nas telas de despesas e faturas:

```powershell
uv run python -m app.seed_cases
```

### 2. Iniciar o frontend

Abra outro terminal na raiz do repositório:

```powershell
cd src/frontend
Copy-Item .env.example .env
npm install
npm run dev
```

O Vite exibe o endereço local da interface, normalmente `http://localhost:5173`.

### Atalho: backend e frontend juntos

Depois de preparar os dois uma vez (passos 1 e 2), dá para iniciar tudo com um comando só, na raiz do repositório:

```powershell
python dev.py
```

Para encerrar os dois, use Ctrl+C.

### Comandos úteis

```powershell
# Backend: testes
cd src/backend
uv run pytest tests/

# Frontend: lint, testes e build de produção
cd src/frontend
npm run lint
npm test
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
- [Padrão de projeto State (relatório de diligência)](Docs/DesignPatterns/State-Relatorio.md)
- [Padrões de projeto State e Adapter](Docs/PadroesDeProjeto-Vitoria.md)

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
  <sub>InvestiCore. Projeto acadêmico desenvolvido pelo grupo no curso de Engenharia de Software da Unipampa.</sub>
</div>