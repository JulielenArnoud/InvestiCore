# Padrão Strategy — Regras de cobrança da fatura

## Objetivo

Documentar a aplicação do padrão de projeto **Strategy** (GoF, padrão comportamental) no cálculo do valor cobrado do cliente na geração de faturas (UC04 - Gerar Faturas).

## Problema

Antes da mudança, o valor da fatura era sempre a soma direta das despesas do caso, e essa regra ficava escrita dentro do código que emite a fatura:

```python
total = sum(despesa.amount for despesa in despesas_pendentes)
```

Uma agência de investigação, porém, pode cobrar de formas diferentes: repassar o custo exato, acrescentar uma taxa administrativa ou cobrar mais por certas categorias de despesa. Sem um padrão, cada nova regra exigiria alterar a fatura e o repositório, acumulando condicionais (`if/else`) e aumentando o risco de quebrar o que já funciona.

## Solução

O padrão Strategy separa cada regra de cobrança em uma classe própria, todas com a mesma interface. Quem emite a fatura recebe a regra escolhida e apenas pede a ela o valor de cada despesa, sem saber qual regra está sendo usada.

### Participantes

| Papel no padrão | Classe no InvestiCore | Arquivo |
|---|---|---|
| **Strategy** (interface) | `BillingStrategy` | `src/backend/app/domain/billing_strategies.py` |
| **ConcreteStrategy** | `CobrancaIntegral` | `src/backend/app/domain/billing_strategies.py` |
| **ConcreteStrategy** | `CobrancaComTaxaAdministrativa` | `src/backend/app/domain/billing_strategies.py` |
| **ConcreteStrategy** | `CobrancaPorTipo` | `src/backend/app/domain/billing_strategies.py` |
| **Context** | `Invoice` (domínio) e `SqlAlchemyBillingRepository.issue_invoice` (emissão) | `src/backend/app/domain/invoice.py`, `src/backend/app/infrastructure/database/repositories/billing_repository.py` |
| **Client** (escolhe a estratégia) | rotas de faturamento, via `criar_estrategia` | `src/backend/app/presentation/api/v1/billing.py` |

### Regras disponíveis

| Tipo (`billing_type`) | Estratégia | Regra |
|---|---|---|
| `INTEGRAL` (padrão) | `CobrancaIntegral` | Repassa o valor original de cada despesa. |
| `TAXA_ADMINISTRATIVA` | `CobrancaComTaxaAdministrativa` | Acrescenta 10% sobre cada despesa. |
| `POR_TIPO` | `CobrancaPorTipo` | Transporte +20%, hospedagem +15%, demais categorias sem acréscimo. |

Os valores são calculados em `Decimal` e arredondados para centavos (`ROUND_HALF_UP`). Percentuais e multiplicadores negativos são rejeitados.

## Diagrama de classes

```mermaid
classDiagram
    direction LR

    class BillingStrategy {
        <<interface>>
        +calcular(despesa: Expense) Decimal
    }

    class CobrancaIntegral {
        +calcular(despesa: Expense) Decimal
    }

    class CobrancaComTaxaAdministrativa {
        -percentual: Decimal
        +calcular(despesa: Expense) Decimal
    }

    class CobrancaPorTipo {
        -multiplicadores: dict~str, Decimal~
        -padrao: Decimal
        +calcular(despesa: Expense) Decimal
    }

    class Invoice {
        -total_amount: Decimal
        -expenses: list~Expense~
        -billing_strategy: BillingStrategy
        +definir_estrategia_cobranca(estrategia: BillingStrategy)
        +associar_despesa(despesa: Expense)
    }

    class TipoCobranca {
        <<enumeration>>
        INTEGRAL
        TAXA_ADMINISTRATIVA
        POR_TIPO
    }

    class Expense {
        +amount: Decimal
        +expense_type: str
    }

    BillingStrategy <|.. CobrancaIntegral
    BillingStrategy <|.. CobrancaComTaxaAdministrativa
    BillingStrategy <|.. CobrancaPorTipo
    Invoice o--> BillingStrategy : usa
    Invoice o--> "*" Expense
    BillingStrategy ..> Expense : calcula
    TipoCobranca ..> BillingStrategy : criar_estrategia()
```

## Diagrama de sequência — emissão de fatura

```mermaid
sequenceDiagram
    actor Analista as Analista de Back Office
    participant UI as Tela Gerar Fatura
    participant API as POST /api/v1/invoices
    participant UC as GenerateInvoiceUseCase
    participant Repo as SqlAlchemyBillingRepository
    participant S as BillingStrategy

    Analista->>UI: escolhe caso e regra de cobrança
    UI->>API: { case_id, billing_type }
    API->>API: estrategia = criar_estrategia(billing_type)
    API->>UC: execute(case_id, data, estrategia)
    UC->>Repo: issue_invoice(case_id, data, estrategia)
    loop para cada despesa pendente
        Repo->>S: calcular(despesa)
        S-->>Repo: valor cobrado
    end
    Repo-->>UC: Invoice (total = soma dos valores cobrados)
    UC-->>API: Invoice
    API-->>UI: fatura emitida
```

A prévia (`GET /api/v1/billing/cases/{case_id}/preview?billing_type=...`) usa a mesma estratégia e devolve, além do `expense_total` (soma original), o `billing_total` (valor que será cobrado), para o analista conferir antes de emitir.

## Exemplo

Caso com uma despesa de transporte de R$ 100,00 e uma de alimentação de R$ 50,00:

| Regra | Cálculo | Total cobrado |
|---|---|---|
| Integral | 100,00 + 50,00 | R$ 150,00 |
| Taxa administrativa | 110,00 + 55,00 | R$ 165,00 |
| Por categoria | 120,00 + 50,00 | R$ 170,00 |

## Benefícios

- **Princípio Aberto/Fechado (OCP):** uma nova regra (por exemplo, desconto para clientes recorrentes) é uma nova classe; `Invoice`, caso de uso e repositório não mudam.
- **Responsabilidade Única (SRP):** a fatura cuida das despesas e do total; cada estratégia cuida apenas da sua regra de cálculo.
- **Composição em vez de herança:** não existem subclasses como `FaturaComTaxa`; a fatura *tem* uma estratégia, que pode ser trocada em tempo de execução.
- **Sem condicionais espalhadas:** a única escolha por tipo acontece em `criar_estrategia`, no ponto de entrada.
- **Testabilidade:** cada estratégia é uma classe pequena e pura, testada isoladamente.
- **Compatibilidade:** sem regra informada, vale `INTEGRAL`, que mantém o comportamento anterior.

## Como adicionar uma nova regra

1. Criar a classe em `billing_strategies.py` com o método `calcular(despesa) -> Decimal`.
2. Adicionar o valor correspondente em `TipoCobranca` e o caso em `criar_estrategia`.
3. Adicionar a opção em `BILLING_TYPES` (`src/frontend/src/services/billingApi.js`).
4. Escrever os testes da nova estratégia.

## Testes

- `src/backend/tests/domain/test_billing_strategies.py` — cada estratégia isolada e integração com `Invoice`.
- `src/backend/tests/application/test_billing_use_cases.py` — prévia e emissão com a estratégia escolhida.
- `src/backend/tests/test_billing_api.py` — rotas de prévia e emissão com `billing_type`, incluindo tipo inválido (422).
- `src/frontend/src/services/billingApi.test.js` e `src/frontend/src/pages/BillingPages.test.jsx` — envio da regra escolhida e recálculo da prévia na tela.

## Limitações conhecidas

- A regra escolhida não é gravada na fatura. Na consulta do cliente (UC14), as despesas aparecem com o valor original e o total da fatura com o valor cobrado; registrar a regra na fatura exigiria uma nova coluna e migração.
- Os percentuais e multiplicadores são fixos no código (`TAXA_ADMINISTRATIVA_PADRAO` e `MULTIPLICADORES_POR_TIPO_PADRAO`); torná-los configuráveis por cliente ou contrato é uma evolução possível.
