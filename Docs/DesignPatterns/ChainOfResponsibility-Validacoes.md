# Padrão Chain of Responsibility — Validações

## Objetivo

Documentar a aplicação do padrão de projeto **Chain of Responsibility** (Cadeia de Responsabilidade, GoF, padrão comportamental) nas validações do InvestiCore. O padrão foi aplicado em três fluxos, todos sobre uma mesma base genérica:

| Fluxo | Caso de uso | Onde fica a cadeia |
|---|---|---|
| Envio de evidências | UC16 (RF18) | `src/backend/app/domain/evidence_validation.py` |
| Solicitação de investigação | UC09 (RF09) | `src/backend/app/domain/investigation_request_validation.py` |
| Submissão e reenvio de relatório de diligência | UC02 / UC21 | `src/backend/app/application/use_cases/report_submission_validation.py` |
| **Base genérica** (handler abstrato) | — | `src/backend/app/domain/validation_chain.py` |

## Problema

Os três fluxos precisavam verificar várias regras em sequência, e cada um fazia isso com um bloco de `if`s seguidos dentro da entidade ou do caso de uso. Por exemplo, na entidade `Evidence`:

```python
if not filename: raise ValueError(...)
if self.content_type not in ALLOWED_CONTENT_TYPES: raise UnsupportedFileTypeError(...)
if not self.content: raise CorruptedFileError(...)
if len(self.content) > MAX_FILE_SIZE_BYTES: raise FileTooLargeError(...)
```

Com isso:

- cada regra nova exigia alterar a entidade ou o caso de uso;
- as regras não podiam ser testadas, reaproveitadas ou reordenadas separadamente;
- no relatório de diligência, o caso de uso de reenvio chamava métodos privados do caso de uso de submissão (`_validate_task`, `_validate_expenses`) para reaproveitar as regras.

## Solução

Cada regra virou um **elo** (handler) independente. Os elos são ligados em sequência; a solicitação percorre a cadeia, e cada elo:

- verifica **apenas a sua regra**;
- se a regra for atendida, **repassa** a solicitação para o próximo elo;
- se não for, **interrompe** a cadeia lançando o erro correspondente.

Quem dispara a validação conhece apenas o **primeiro elo**.

### Base genérica

```python
class EloValidacao(ABC, Generic[T]):
    def definir_proximo(self, proximo): ...   # liga o próximo elo
    def validar(self, solicitacao):           # aplica a regra e repassa
        self._verificar(solicitacao)
        if self._proximo is not None:
            self._proximo.validar(solicitacao)
    @abstractmethod
    def _verificar(self, solicitacao): ...    # a regra de cada elo

def encadear(*elos):                          # liga os elos na ordem e devolve o primeiro
```

### Participantes

| Papel no padrão | Classe no InvestiCore |
|---|---|
| **Handler** (abstrato) | `EloValidacao[T]`, especializado em `ValidadorEvidencia`, `ValidadorSolicitacao` e `ValidadorSubmissao` |
| **ConcreteHandler** | os elos de cada cadeia (tabelas abaixo) |
| **Request** (o que percorre a cadeia) | `ArquivoEvidencia`, `DadosSolicitacao`, `SubmissaoRelatorio` |
| **Client** | `Evidence`, `InvestigationRequest`, `SubmitDiligenceReportUseCase` e `UpdateDiligenceReportUseCase` |
| Montagem das cadeias | `montar_cadeia_validacao_evidencia()`, `montar_cadeia_validacao_solicitacao()`, `montar_cadeia_validacao_submissao(repository)` |

## Diagrama de classes

```mermaid
classDiagram
    direction TB

    class EloValidacao~T~ {
        <<abstract>>
        -_proximo: EloValidacao~T~
        +definir_proximo(proximo) EloValidacao~T~
        +validar(solicitacao: T)
        #_verificar(solicitacao: T)*
    }

    class ValidadorEvidencia
    class ValidadorSolicitacao
    class ValidadorSubmissao

    EloValidacao <|-- ValidadorEvidencia
    EloValidacao <|-- ValidadorSolicitacao
    EloValidacao <|-- ValidadorSubmissao
    EloValidacao o--> EloValidacao : próximo

    ValidadorEvidencia <|-- NomeObrigatorio
    ValidadorEvidencia <|-- FormatoPermitido
    ValidadorEvidencia <|-- ArquivoNaoVazio
    ValidadorEvidencia <|-- TamanhoMaximo

    ValidadorSolicitacao <|-- DescricaoObrigatoria
    ValidadorSolicitacao <|-- DescricaoComTexto
    ValidadorSolicitacao <|-- DescricaoTamanhoMaximo
    ValidadorSolicitacao <|-- NomeClienteTamanhoMaximo
    ValidadorSolicitacao <|-- ConsentimentoLGPD

    ValidadorSubmissao <|-- TarefaExiste
    ValidadorSubmissao <|-- TarefaDoInvestigador
    ValidadorSubmissao <|-- TarefaEmAndamento
    ValidadorSubmissao <|-- DespesasSemDuplicidade
    ValidadorSubmissao <|-- DespesasDoMesmoCaso
```

## Cadeia 1 — Envio de evidências (UC16)

Disparada pela entidade `Evidence` ao ser criada.

| Ordem | Elo | Regra | Erro | HTTP |
|---|---|---|---|---|
| 1 | `NomeObrigatorio` | nome do arquivo preenchido | `ValueError` | 400 |
| 2 | `FormatoPermitido` | formato na lista de aceitos | `UnsupportedFileTypeError` (Erro I) | 415 |
| 3 | `ArquivoNaoVazio` | arquivo com conteúdo | `CorruptedFileError` (Erro II) | 422 |
| 4 | `TamanhoMaximo` | até 25 MB | `FileTooLargeError` (Erro III) | 413 |

```mermaid
sequenceDiagram
    actor Perito as Perito forense
    participant API as POST /api/v1/evidences
    participant E as Evidence
    participant N as NomeObrigatorio
    participant F as FormatoPermitido
    participant V as ArquivoNaoVazio
    participant T as TamanhoMaximo

    Perito->>API: envia arquivo
    API->>E: cria Evidence(...)
    E->>N: validar(arquivo)
    N->>F: ok, repassa
    F->>V: ok, repassa
    V->>T: ok, repassa
    T-->>E: ok (fim da cadeia)
    E-->>API: evidência válida
    API-->>Perito: 201 Created

    Note over F: Formato não aceito: F lança<br/>UnsupportedFileTypeError e os elos<br/>seguintes não executam (HTTP 415).
```

## Cadeia 2 — Solicitação de investigação (UC09)

Disparada pela entidade `InvestigationRequest` ao ser criada. Os campos são normalizados (espaços removidos) antes de entrar na cadeia.

| Ordem | Elo | Regra |
|---|---|---|
| 1 | `DescricaoObrigatoria` | a descrição do caso é obrigatória |
| 2 | `DescricaoComTexto` | a descrição não pode ter apenas números |
| 3 | `DescricaoTamanhoMaximo` | no máximo 5000 caracteres |
| 4 | `NomeClienteTamanhoMaximo` | nome do cliente (opcional) com no máximo 200 caracteres |
| 5 | `ConsentimentoLGPD` | consentimento com o tratamento de dados obrigatório |

## Cadeia 3 — Submissão e reenvio de relatório de diligência (UC02 / UC21)

Montada pelo `SubmitDiligenceReportUseCase` e reaproveitada pelo `UpdateDiligenceReportUseCase`. Fica na camada de aplicação porque o último elo consulta o repositório.

| Ordem | Elo | Regra | Erro |
|---|---|---|---|
| 1 | `TarefaExiste` | a tarefa existe | `LookupError` |
| 2 | `TarefaDoInvestigador` | a tarefa é do investigador que envia | `PermissionError` |
| 3 | `TarefaEmAndamento` | a tarefa está em andamento | `ValueError` |
| 4 | `DespesasSemDuplicidade` | sem despesas repetidas | `ValueError` |
| 5 | `DespesasDoMesmoCaso` | despesas existem e são do caso da tarefa (consulta o banco) | `ValueError` |

Como os elos baratos vêm primeiro, uma submissão com despesas duplicadas é barrada **antes** de qualquer consulta ao banco.

```mermaid
sequenceDiagram
    actor Inv as Investigador
    participant UC as SubmitDiligenceReportUseCase
    participant C as Cadeia (5 elos)
    participant R as Repositório

    Inv->>UC: submete relatório
    UC->>R: get_task_context(task_id)
    UC->>C: validar(SubmissaoRelatorio)
    Note over C: TarefaExiste → TarefaDoInvestigador →<br/>TarefaEmAndamento → DespesasSemDuplicidade
    C->>R: get_expense_contexts(ids) (elo DespesasDoMesmoCaso)
    C-->>UC: ok
    UC->>R: create_report(...)
    UC-->>Inv: relatório aguardando aprovação
```

## Comportamento preservado

A ordem das regras, as mensagens, os tipos de erro e os códigos HTTP são os mesmos da implementação anterior. Os testes que já existiam para os três fluxos continuaram passando sem alteração.

## Benefícios

- **Responsabilidade Única (SRP):** cada elo cuida de uma única regra.
- **Aberto/Fechado (OCP):** uma regra nova é uma classe nova encaixada na montagem da cadeia; a entidade, o caso de uso e os outros elos não mudam.
- **Baixo acoplamento:** quem valida conhece apenas o primeiro elo.
- **Reaproveitamento:** a base `EloValidacao` serve às três cadeias, e a cadeia do relatório é compartilhada entre submissão e reenvio, sem chamar métodos privados de outra classe.
- **Flexibilidade:** a ordem dos elos pode mudar e vários elos aceitam configuração (`TamanhoMaximo(limite_bytes=...)`, `FormatoPermitido({...})`, `DescricaoTamanhoMaximo(limite=...)`).
- **Testabilidade:** cada elo é testado sozinho e cada cadeia é testada como um todo.

## Como adicionar uma nova regra

1. Criar uma subclasse do validador da cadeia (por exemplo, `ValidadorEvidencia`) e implementar `_verificar(...)`, lançando um erro quando a regra não for atendida.
2. Incluí-la, na posição desejada, na função `montar_cadeia_...` correspondente.
3. Se o erro for novo, mapeá-lo para o código HTTP adequado na rota.
4. Escrever os testes do novo elo.

## Onde não foi aplicado (e por quê)

| Fluxo | Motivo |
|---|---|
| Registrar atividade de campo (UC10) | Bom candidato (5 regras), mas o arquivo está sendo alterado em outras branches do grupo (padrão State e repository de atividades). Fica para depois da integração, para evitar conflito. |
| Atribuir tarefa (UC01) | Apenas 3 regras simples; a cadeia seria excesso de estrutura. |
| Criar despesa (`Expense.create`) | É onde está aplicado o Factory Method; misturar os padrões ali prejudicaria os dois. |

## Testes

- `src/backend/tests/domain/test_validation_chain.py`: base genérica (ordem, interrupção, casos-limite de `encadear`).
- `src/backend/tests/domain/test_evidence_validation_chain.py`: cadeia de evidências.
- `src/backend/tests/domain/test_investigation_request_validation_chain.py`: cadeia de solicitações e integração com a entidade.
- `src/backend/tests/application/test_report_submission_validation_chain.py`: cadeia de relatórios, incluindo a garantia de que o banco não é consultado quando um elo anterior barra.
- Testes já existentes dos três fluxos (`test_submit_evidence.py`, `test_create_investigation_request.py`, `test_diligence_report_use_cases.py` e outros) continuam passando sem alteração.

## Relação com outros padrões do projeto

- **Strategy (regras de cobrança):** no Strategy, **uma** estratégia é escolhida para fazer o trabalho inteiro. Na Chain of Responsibility, **vários** elos participam em sequência, e cada um decide se aprova e repassa ou se interrompe.
- **Middlewares do FastAPI:** o framework usa uma cadeia de responsabilidade para as requisições HTTP (HTTPS, HSTS, CORS). Aqui o padrão foi aplicado nas **regras de negócio** do próprio sistema.
- **Template Method:** `EloValidacao.validar()` define o esqueleto fixo (verificar e repassar) e deixa a etapa variável (`_verificar`) para as subclasses.
