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
| **State** | Comportamental | Esta entrega | **Aplicado** (atividades de campo, aprovação da tarefa e solicitação de investigação) |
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

> **4.1 Uso original** (entrega anterior): status da tarefa no registro de atividades de campo. Os **novos usos** estão em **4.2** (aprovação da tarefa) e **4.3** (solicitação de investigação).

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

### 4.2 Novo uso: aprovação da tarefa

**Onde:** [`task.py`](../src/backend/app/domain/task.py) e [`task_state.py`](../src/backend/app/domain/task_state.py)

#### Problema

Os métodos `submit_for_approval`, `return_for_revision` e `complete_after_approval` comparavam o status diretamente (`!= TaskStatus.IN_PROGRESS`, `!= TaskStatus.AWAITING_APPROVAL`). Além disso, o estado **Aguardando aprovação** existia no enum, mas **não existia** no `task_state.py`: o `state_of` recusava esse valor.

#### Solução

Foi criado o estado `AwaitingApproval` e cada estado passou a declarar o que permite: `can_submit_for_approval` (só Em andamento) e `can_be_reviewed` (só Aguardando aprovação).

```mermaid
stateDiagram-v2
    EmAndamento --> AguardandoAprovacao: submit_for_approval
    AguardandoAprovacao --> EmAndamento: return_for_revision
    AguardandoAprovacao --> Concluida: complete_after_approval
```

#### Antes

```python
def submit_for_approval(self) -> None:
    if self.status != TaskStatus.IN_PROGRESS:
        raise ValueError("Somente tarefas em andamento podem ir para aprovação.")
    self.status = TaskStatus.AWAITING_APPROVAL

def return_for_revision(self) -> None:
    if self.status != TaskStatus.AWAITING_APPROVAL:
        raise ValueError("Somente tarefas aguardando aprovação podem voltar para revisão.")
    self.status = TaskStatus.IN_PROGRESS
```

#### Depois

```python
def submit_for_approval(self) -> None:
    if not state_of(self.status).can_submit_for_approval:
        raise ValueError("Somente tarefas em andamento podem ir para aprovação.")
    self.status = TaskStatus.AWAITING_APPROVAL

def return_for_revision(self) -> None:
    if not state_of(self.status).can_be_reviewed:
        raise ValueError("Somente tarefas aguardando aprovação podem voltar para revisão.")
    self.status = TaskStatus.IN_PROGRESS
```

```python
class AwaitingApproval(TaskState):
    name = "Aguardando aprovação"
    can_be_reviewed = True
    next_states = ("Em andamento", "Concluída")
```

| Melhoria | Detalhe |
|---|---|
| Regra em um só lugar | As permissões ficam nas classes de estado, e não em `if` dentro do `Task` |
| Estado que faltava | `state_of` agora reconhece Aguardando aprovação |
| Mesmo comportamento | Mensagens de erro preservadas |

### 4.3 Novo uso: solicitação de investigação

**Onde:** [`investigation_request.py`](../src/backend/app/domain/investigation_request.py) e [`request_state.py`](../src/backend/app/domain/request_state.py) (novo)

#### Problema

A regra "uma solicitação já aceita ou recusada não pode ser decidida de novo" era uma comparação de status dentro do `_ensure_can_be_decided`.

#### Solução

Cada status da solicitação virou um objeto com a propriedade `can_be_decided`.

| Estado | Pode ser decidida |
|---|---|
| pending | Sim |
| under_review | Sim |
| accepted | Não |
| rejected | Não |

#### Antes

```python
def _ensure_can_be_decided(self) -> None:
    if self.status in (RequestStatus.ACCEPTED, RequestStatus.REJECTED):
        raise RequestAlreadyDecidedError("Esta solicitação já foi decidida.")
```

#### Depois

```python
def _ensure_can_be_decided(self) -> None:
    if not request_state_of(self.status).can_be_decided:
        raise RequestAlreadyDecidedError("Esta solicitação já foi decidida.")
```

```python
class Accepted(RequestState):
    name = "accepted"
    can_be_decided = False
```

| Melhoria | Detalhe |
|---|---|
| Sem lista de status no `if` | Um novo estado final é só uma nova classe |
| Status inválido falha cedo | `request_state_of` rejeita valores desconhecidos |
| Mesmo comportamento | A exceção e a mensagem continuam iguais |

**Testes dos dois usos:** [`test_state_new_usages.py`](../src/backend/tests/test_state_new_usages.py) (13 testes).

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

### Antes e depois

#### Antes (hipotético, sem o Adapter)

O caso de uso teria que conhecer a ferramenta externa e fazer a tradução por conta própria.

```python
class ForensicExtractionUseCase:
    def __init__(self, florence_client):
        self._client = florence_client

    def start(self, case_id, device_id):
        response = self._client.submit_job(
            device_serial=device_id,
            case_reference=f"CASE-{case_id:06d}",
        )
        return response["job_id"]
```

#### Depois (com o Adapter)

O caso de uso continua igual e só conhece a porta. A tradução fica isolada no adaptador.

```python
class ForensicExtractionUseCase:
    def __init__(self, extraction_adapter: ForensicExtractionAdapter):
        self._extraction_adapter = extraction_adapter

    def start(self, case_id, device_id):
        return self._extraction_adapter.start_extraction(case_id, device_id)

use_case = ForensicExtractionUseCase(
    FlorenceForensicExtractionAdapter(FlorenceClient())
)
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
| State (novo uso) | [`task_state.py`](../src/backend/app/domain/task_state.py) | Alterado (estado Aguardando aprovação) |
| State (novo uso) | [`task.py`](../src/backend/app/domain/task.py) | Alterado (3 condições) |
| State (novo uso) | [`request_state.py`](../src/backend/app/domain/request_state.py) | Novo |
| State (novo uso) | [`investigation_request.py`](../src/backend/app/domain/investigation_request.py) | Alterado (1 condição) |
| State (novo uso) | [`test_state_new_usages.py`](../src/backend/tests/test_state_new_usages.py) | Novo (13 testes) |
| Ambos | [`PadroesDeProjeto-Vitoria.md`](PadroesDeProjeto-Vitoria.md) | Atualizado (este documento) |

**Resultado da suíte de testes do backend:** 284 passados (271 anteriores e 13 dos novos usos do State).

```powershell
cd src\backend
uv run python -m pytest -q
```