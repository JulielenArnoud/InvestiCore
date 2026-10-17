<div align="center">
  <h1>InvestiCore Backend</h1>
  <p>API do sistema InvestiCore, construída com FastAPI e organizada em arquitetura em camadas.</p>

  <img src="https://img.shields.io/badge/python-3.12%2B-3776AB?logo=python&logoColor=white" alt="Python 3.12+" />
  <img src="https://img.shields.io/badge/FastAPI-009688?logo=fastapi&logoColor=white" alt="FastAPI" />
  <img src="https://img.shields.io/badge/SQLAlchemy-D71F00?logo=sqlalchemy&logoColor=white" alt="SQLAlchemy" />
  <img src="https://img.shields.io/badge/gerenciador-uv-de4c4c" alt="uv" />
  <img src="https://img.shields.io/badge/testes-pytest-0A9EDC?logo=pytest&logoColor=white" alt="Pytest" />
</div>

---

## Sobre

Este diretório contém a API do InvestiCore, responsável pelas regras de negócio, autenticação, persistência e exposição dos endpoints HTTP consumidos pelo frontend. Faz parte do projeto acadêmico da disciplina Resolução de Problemas IV, curso de Engenharia de Software da Unipampa. Veja o README da raiz do repositório para a visão geral do sistema.

## Tecnologias

| Categoria | Tecnologia |
| --- | --- |
| Linguagem | Python 3.12 ou superior |
| Framework web | FastAPI |
| Validação de dados | Pydantic |
| ORM | SQLAlchemy e SQLModel |
| Autenticação | JWT (python jose), hash de senha com Argon2 (passlib) |
| Banco de dados | SQLite (ambiente local) |
| Testes | Pytest e httpx |
| Qualidade de código | Ruff |
| Migrações | Alembic |
| Gerenciador de dependências | uv |

## Arquitetura

O backend segue uma organização em camadas, separando regra de negócio, aplicação e infraestrutura:

```text
app/
├── domain/               Entidades, regras de negócio e perfis de usuário.
│   └── profiles/         Perfis específicos por papel (Cliente, Investigador etc).
├── application/
│   ├── use_cases/        Operações da aplicação: criar dossiê, atribuir tarefa, submeter evidência etc.
│   ├── ports/             Contratos (interfaces) que os casos de uso usam para acessar repositórios.
│   └── dtos/               Objetos de transferência de dados entre camadas.
├── infrastructure/
│   ├── adapters/           Adaptadores para serviços externos (ex.: extração forense simulada).
│   ├── database/
│   │   └── models/         Modelos SQLAlchemy, sessão e base do banco.
│   └── repositories/       Único pacote de repositórios (em memória e SQL) que seguem as portas.
├── presentation/
│   └── api/v1/               Rotas HTTP versionadas (prefixo /api/v1).
│       └── schemas/           Schemas Pydantic de entrada e saída da API.
├── auth/                     Login, registro, geração e validação de token JWT, controle de acesso por perfil.
├── core/                     Configurações centrais e segurança (hash de senha).
├── seed.py                   Script que popula usuários de teste, um por perfil.
└── main.py                   Ponto de entrada da aplicação FastAPI.
```

A regra geral: os endpoints de `presentation/api/v1` recebem a requisição, validam com um schema, chamam um caso de uso de `application/use_cases`, e esse caso de uso trabalha só com as entidades de `domain` e com as portas de `application/ports`. Quem implementa essas portas de verdade fica em `infrastructure`, então trocar de repositório em memória para SQL não exige mudar nada na regra de negócio.

## Como executar

Pré requisito: Python 3.12 ou superior e uv instalado (https://docs.astral.sh/uv/).

```powershell
cd src/backend
Copy-Item .env.example .env
uv sync
uv run uvicorn app.main:app --reload
```

A API sobe em `http://localhost:8000`. A documentação interativa (Swagger) fica em `http://localhost:8000/docs`, e a documentação alternativa (ReDoc) em `http://localhost:8000/redoc`.

Ao subir, as tabelas do banco `investicore.db` são criadas automaticamente. Para ter usuários de teste disponíveis para login (um por perfil, senha `123456`), rode:

```powershell
uv run python -m app.seed
```

### Despesas e faturamento (UC07, UC04 e UC14)

Em banco SQLite já existente, aplique primeiro a migração que associa as
despesas legadas ao caso da fatura, permite despesas ainda não faturadas e
adiciona os metadados de comprovante e as horas informativas da fatura:

```powershell
uv run alembic upgrade head
```

Banco novo continua sendo criado pela inicialização normal da API. Não apague o
banco para aplicar a migração: os lançamentos e faturas existentes são
preservados. Comprovantes são guardados fora do banco em `var/expense-receipts`
(ou no caminho definido por `EXPENSE_RECEIPT_DIR`) e cifrados com AES-256-GCM.
Configure `FIELD_ENCRYPTION_KEY` no `.env` com uma chave Fernet persistente e
faça backup seguro dela; sem essa chave não será possível abrir comprovantes ou
campos pessoais cifrados.

As rotas versionadas exigem JWT. Somente Back-office pode listar casos,
registrar/listar despesas, emitir faturas e baixar comprovantes; somente o
perfil Client pode consultar faturas. O cliente é obtido exclusivamente do
token, portanto enviar `client_id` pelo navegador não amplia o acesso.

| Método e rota | Perfil | Uso |
| --- | --- | --- |
| `GET /api/v1/cases` | Back-office | Casos disponíveis para faturamento |
| `GET /api/v1/expenses?case_id={id}` | Back-office | Lançamentos do caso |
| `POST /api/v1/expenses` | Back-office | Registrar despesa como `multipart/form-data`; comprovante opcional (PDF/JPEG/PNG, até 25 MB) |
| `GET /api/v1/billing/cases/{id}/preview` | Back-office | Despesas pendentes, total e horas informativas |
| `POST /api/v1/invoices` | Back-office | Emitir com JSON `{"case_id": 123}` |
| `GET /api/v1/invoices` e `GET /api/v1/invoices/{id}` | Client | Listagem e detalhe das próprias faturas |
| `GET /api/v1/expenses/{id}/receipt` | Back-office | Baixar comprovante autorizado |

Para um teste manual sem dados fictícios na aplicação: entre com uma conta
Back-office, registre uma despesa real em um caso existente, abra “Gerar
Faturas” e confira que o total considera despesas (não as horas). Emita a
fatura e depois entre com o cliente dono do caso para vê-la em “Consultar
Faturas”. As horas do caso são exibidas apenas para informação.

## Testes

```powershell
uv run pytest tests/
```

Os testes cobrem entidades de domínio, casos de uso isolados e os endpoints da API através do `TestClient` do FastAPI.

## Qualidade de código

```powershell
uv run ruff check .
```

## Estrutura de pastas

```text
src/backend/
├── app/
├── tests/
│   ├── application/
│   └── domain/
├── .env.example
├── pyproject.toml
├── uv.lock
└── README.md
```

## Principais rotas da API

| Recurso | Prefixo | Descrição |
| --- | --- | --- |
| Autenticação | `/auth` | Login, registro, usuário atual (`/auth/me`) e emissão de token JWT |
| Solicitações de investigação | `/api/v1/investigation-requests` | Registro e consulta de solicitações feitas pelo cliente |
| Dossiês | `/api/v1/dossiers` | Criação de dossiês e vínculo de entidades investigadas |
| Entidades investigadas | `/api/v1/investigated-entities` | Cadastro e consulta de pessoas, organizações e outros alvos de investigação |
| Evidências | `/api/v1/evidences` | Envio, consulta, download e trilha de auditoria de evidências |
| Tarefas | `/api/v1/tasks` e `/api/v1/task-assignments` | Atribuição e acompanhamento de tarefas |
| Extração forense | `/api/v1/forensic-extractions` | Início e acompanhamento de extrações forenses |
| Faturas | `/api/v1/invoices` | Consulta de faturas do cliente |
| Despesas e faturamento | `/api/v1/cases`, `/api/v1/expenses`, `/api/v1/billing` | Registro de despesas e emissão de fatura pelo Back-office |

A lista completa, com todos os parâmetros e modelos de resposta, está sempre disponível em `/docs` com o servidor rodando.
