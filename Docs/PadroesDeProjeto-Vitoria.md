# Padrões de Projeto no InvestiCore

Documentação dos padrões de projeto identificados no código do grupo, dos padrões presentes nos frameworks utilizados e dos dois padrões aplicados nesta entrega (**State** e **Adapter**).

| | |
|---|---|
| **Autora** | Vitória Garcia |
| **Branch** | `vitoria` (a partir de `dev`) |
| **Referência** | [Refactoring Guru, Padrões de Projeto](https://refactoring.guru/pt-br/design-patterns) |

## Sumário

1. [Visão geral](#1-visão-geral)
2. [Padrões identificados no código do grupo](#2-padrões-identificados-no-código-do-grupo)
3. [Padrões por trás dos frameworks](#3-padrões-por-trás-dos-frameworks)
4. [Padrão aplicado: State](#4-padrão-aplicado-state)
5. [Padrão aplicado: Adapter](#5-padrão-aplicado-adapter)
6. [Arquivos alterados e testes](#6-arquivos-alterados-e-testes)

---

## 1. Visão geral

| Padrão | Categoria | Origem | Situação |
|---|---|---|---|
| Factory Method | Criacional | Grupo | Aplicado (`Expense`, `Task.criar_tarefa`) |
| Strategy | Comportamental | Grupo | Aplicado (cálculo de cobrança de faturas) |
| Observer | Comportamental | Grupo | Aplicado (eventos de despesas) |
| **State** | Comportamental | Esta entrega | **Aplicado** (status da tarefa) |
| **Adapter** | Estrutural | Esta entrega | **Aplicado** (extração forense) |
| Chain of Responsibility | Comportamental | Identificado | Middlewares |
| Facade | Estrutural | Identificado | Camada de serviços / casos de uso |
| Proxy (de proteção) | Estrutural | Identificado | Rota protegida e `require_role` |

---

## 2. Padrões identificados no código do grupo

| Padrão (GoF) | Onde está | Por que foi usado |
|---|---|---|
| **Factory Method** | `Task.criar_tarefa` (método estático de criação) e entidade `Expense` | Centraliza a criação e as validações do objeto em um único ponto |
| **Strategy** | Cálculo da cobrança de faturas | Permite trocar a regra de cálculo sem alterar quem a utiliza |
| **Observer** | Eventos de despesas | Desacopla quem reage a um evento de quem o dispara |
| **Adapter** | Portas e Adaptadores da extração forense (RF13) | Isola o sistema de ferramentas externas com interfaces diferentes |
| **Chain of Responsibility** | Middlewares (HTTPS, HSTS, nosniff, CORS) | A requisição passa por uma cadeia em que cada elo trata uma preocupação |
| **Facade** | Camada de serviços e casos de uso | Oferece uma interface simples para operações que envolvem vários objetos |
| **Proxy (de proteção)** | Rota protegida (frontend) e `require_role` (backend) | Controla o acesso antes de chegar ao recurso real |
| **Observer (parcial)** | Context/Provider no React | Componentes assinam um estado e são atualizados quando ele muda |

### Padrões arquiteturais (não GoF)

| Padrão | Papel no projeto |
|---|---|
| Camadas (domain, application, infrastructure, presentation) | Separa regra de negócio, orquestração, detalhes técnicos e API |
| Portas e Adaptadores | O domínio define contratos, e a infraestrutura os implementa |
| Repository | Abstrai o acesso a dados |
| Caso de Uso | Uma classe por operação do sistema |
| DTO | Objetos de transferência entre camadas |
| Injeção de Dependência | Dependências recebidas por construtor ou `Depends` |
| Data Mapper | Mapeamento entre entidades e tabelas |

---

## 3. Padrões por trás dos frameworks

| Framework | Padrão | Onde aparece |
|---|---|---|
| **FastAPI** | Injeção de Dependência | `Depends(...)` entrega repositórios e usuário atual às rotas |
| **FastAPI / Starlette** | Chain of Responsibility | `add_middleware` monta a cadeia de middlewares |
| **FastAPI** | Decorator | `@router.get(...)` registra a função como rota sem alterá-la |
| **SQLAlchemy** | Data Mapper | Mapeia classes para tabelas, e a entidade não conhece SQL |
| **SQLAlchemy** | Unit of Work | A `Session` acumula mudanças e grava tudo no `commit()` |
| **SQLAlchemy** | Identity Map | A `Session` devolve o mesmo objeto para o mesmo id |
| **Pydantic** | Validação de modelo de dados | Schemas validam a entrada antes de chegar ao domínio |
| **React** | Observer | `useState` e Context redesenham a tela quando o estado muda |
| **React** | Composite | A árvore de componentes, em que um componente contém outros |

```mermaid
flowchart LR
    R[Requisição] --> M1[HTTPS redirect] --> M2[CORS] --> M3[Headers de segurança] --> D["Depends: usuário e repositório"] --> UC[Caso de Uso] --> DB[(Banco)]
```

---

## 4. Padrão aplicado: State

### Problema

O status da tarefa era um texto comparado em vários pontos do código, por exemplo `if task.status in ["Concluída", "Cancelada"]`. Cada regra nova exigia um novo `if`, e um erro de digitação no texto passava despercebido.

### Solução

Cada status passou a ser um objeto que conhece o que a tarefa pode fazer naquele estado. Quem precisa de uma regra pergunta ao estado, em vez de comparar texto.

### Estrutura

```mermaid
stateDiagram-v2
    [*] --> NaoAtribuida
    NaoAtribuida --> Pendente
    Pendente --> EmAndamento
    EmAndamento --> Concluida
    NaoAtribuida --> Cancelada
    Pendente --> Cancelada
    EmAndamento --> Cancelada
    Concluida --> [*]
    Cancelada --> [*]
```

| Estado | Aceita atividades | Pode ir para |
|---|---|---|
| Não Atribuída | Sim | Pendente, Cancelada |
| Pendente | Sim | Em andamento, Cancelada |
| Em andamento | Sim | Concluída, Cancelada |
| Concluída | Não | (final) |
| Cancelada | Não | (final) |

### Antes e depois

**Antes**
```python
if task.status in ["Concluída", "Cancelada"]:
    raise ValueError("Não é permitido registrar atividades...")
```

**Depois**
```python
if not state_of(task.status).accepts_activities:
    raise ValueError("Não é permitido registrar atividades...")
```

### Prós e contras

| Prós | Contras |
|---|---|
| Elimina comparações de texto espalhadas | Mais classes para um fluxo pequeno |
| Status inválido falha cedo, com mensagem clara | Compensa quando as regras crescem |
| Novo estado = nova classe, sem tocar nos outros | |

### Relação com outros padrões

O State é parecido com o Strategy, mas no State o objeto muda de comportamento conforme o estado, e os estados conhecem as transições entre si.

---

## 5. Padrão aplicado: Adapter

### Problema

O sistema espera a interface `ForensicExtractionAdapter` (`start_extraction` e `get_progress`). Uma ferramenta forense externa expõe outra interface (`submit_job` e `job_status`), com outros argumentos e outros status. O código da ferramenta não pode ser alterado.

### Solução

Uma classe intermediária traduz as chamadas e os status da ferramenta para o contrato do sistema. O caso de uso continua igual.

### Estrutura

```mermaid
flowchart LR
    UC[ForensicExtractionUseCase] -->|"porta: start_extraction / get_progress"| AD[FlorenceForensicExtractionAdapter]
    AD -->|"submit_job / job_status"| FC["FlorenceClient (SDK externo)"]
```

### O que o Adapter traduz

| Sistema | Ferramenta externa (Florence) |
|---|---|
| `case_id = 42` | `case_reference = "CASE-000042"` |
| `start_extraction(...)` | `submit_job(...)` |
| `get_progress(id)` | `job_status(job_id)` |
| `PENDING` | `QUEUED` |
| `RUNNING` | `PROCESSING` |
| `COMPLETED` | `DONE` |
| `FAILED` | `ERROR` |
| `ForensicExtractionReport` | `output = {files_found, sha256}` |

### Prós e contras

| Prós | Contras |
|---|---|
| Nova ferramenta sem alterar o caso de uso (aberto/fechado) | Uma classe a mais por ferramenta |
| Separa a lógica do negócio do detalhe externo | |
| Troca de adaptador sem impacto no restante | |

O projeto já possuía `SimulatedForensicExtractionAdapter`. O novo adaptador é uma segunda implementação da mesma porta, o que demonstra a troca de ferramenta sem alterar o caso de uso.

### Relação com outros padrões

O Facade simplifica uma interface, e o Adapter converte uma interface em outra. A porta do sistema é o alvo do Adapter na arquitetura de Portas e Adaptadores.

---

## 6. Arquivos alterados e testes

| Padrão | Arquivo | Tipo |
|---|---|---|
| State | [`task_state.py`](../src/backend/app/domain/task_state.py) | Novo |
| State | [`register_field_activity_use_case.py`](../src/backend/app/application/use_cases/register_field_activity_use_case.py) | Alterado (2 linhas) |
| State | [`test_task_state.py`](../src/backend/tests/test_task_state.py) | Novo (15 testes) |
| Adapter | [`florence_client.py`](../src/backend/app/infrastructure/adapters/florence_client.py) | Novo |
| Adapter | [`florence_forensic_extraction_adapter.py`](../src/backend/app/infrastructure/adapters/florence_forensic_extraction_adapter.py) | Novo |
| Adapter | [`test_florence_adapter.py`](../src/backend/tests/test_florence_adapter.py) | Novo (6 testes) |
| Ambos | [`PadroesDeProjeto-Vitoria.md`](PadroesDeProjeto-Vitoria.md) | Novo (este documento) |

**Resultado da suíte de testes do backend:** 271 passados (265 existentes e 6 do Adapter).

```powershell
cd src\backend
uv run python -m pytest -q
```