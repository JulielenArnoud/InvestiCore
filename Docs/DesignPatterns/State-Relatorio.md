# Padrão de Projeto: State (Estado)

Aplicado no backend, em `app/domain/diligence_report.py` (relatório de diligência, RF02 / UC02).

## O que é

O **State** permite que um objeto mude seu comportamento conforme seu estado interno. Cada estado vira uma classe, e o objeto principal (o *contexto*) delega as ações ao estado atual, sem `if/else` sobre o status.

## Problema

O `DiligenceReport` tem um ciclo de vida com regras próprias:

- **Aguardando aprovação**: pode ser aprovado ou devolvido para revisão.
- **Precisa de revisão**: só pode ser reenviado.
- **Aprovado**: estado final, não aceita mais nada.

Antes, essas regras ficavam em guardas espalhadas (`_ensure_awaiting_approval`, `if status is not NEEDS_REVISION`). Adicionar um estado novo exigia mexer em vários métodos.

## Solução

```
DiligenceReport (contexto)
  ├─ approve()           ──► self.state.approve(...)
  ├─ request_revision()  ──► self.state.request_revision(...)
  └─ resubmit()          ──► self.state.resubmit(...)

ReportState (interface / Protocol)
  ├─ AwaitingApprovalState   aceita approve e request_revision
  ├─ NeedsRevisionState      aceita resubmit
  └─ ApprovedState           estado final, recusa tudo
```

Transições:

```
AWAITING_APPROVAL ──approve──────────► APPROVED
AWAITING_APPROVAL ──request_revision─► NEEDS_REVISION
NEEDS_REVISION    ──resubmit─────────► AWAITING_APPROVAL
```

## Papéis no código

| Papel no padrão | Classe |
| --- | --- |
| Contexto | `DiligenceReport` |
| Interface do estado | `ReportState` (Protocol) |
| Estados concretos | `AwaitingApprovalState`, `NeedsRevisionState`, `ApprovedState` |

Detalhes de implementação:

- `_BaseReportState` recusa todas as ações por padrão. Cada estado concreto sobrescreve só o que aceita.
- `status` (enum) continua sendo o valor persistido no banco. A propriedade `state` busca a classe correspondente em `_STATES`, então repositório, casos de uso e rotas não mudaram.

## Benefícios

- Cada regra de transição fica dentro do estado a que pertence.
- Elimina condicionais sobre o status no contexto.
- Fácil de estender: um novo estado (ex.: "arquivado") é uma nova classe registrada em `_STATES`.
- Compatível com o que já existia: mesma API pública e mesmas mensagens de erro.

## Consequências

- Mais classes para um fluxo pequeno.
- Os estados são sem estado próprio (*stateless*): os dados ficam no relatório, que é passado como argumento.

## Testes

Em `tests/domain/test_diligence_report.py`:

- o estado acompanha o status ao longo do fluxo completo;
- `ApprovedState` recusa `approve`, `request_revision` e `resubmit`;
- reenviar enquanto aguarda aprovação é recusado;
- aprovar direto um relatório em revisão é recusado.

Resultado: 256 testes passando (252 existentes + 4 novos).
