## UC04 – Gerar Faturas

| Campo | Valor |
|---|---|
| **Nome do Caso de Uso** | UC04- Gerar Faturas |
| **Ator** | Analista de Backoffice |
| **Atores Secundários** | N/A |
| **Resumo** | Permite gerar a fatura de um caso, consolidando as despesas registradas e as horas de trabalho apontadas pelos investigadores. |
| **Pré-condições** | Dados financeiros do caso disponíveis (despesas e horas registradas) |
| **Pós-condições** | Fatura gerada |

### Cenário Principal

| Ações do Ator | Ações do Sistema |
|---|---|
| 1. Acessa faturamento | |
| 2. Seleciona caso | |
| 3. Executa Caso de Uso "Registrar Despesas" (include), caso ainda existam despesas pendentes de lançamento | |
| | 4. Sistema coleta os dados financeiros do caso: despesas registradas (UC07) e horas de campo apontadas (UC10) |
| 5. Confirma geração | |
| | 6. Sistema gera fatura |

### Cenário alternativo - Ajuste manual de valores

| Ator | Sistema |
|---|---|
| Ator altera valores antes da confirmação | |

### Cenário de Erro - Dados insuficientes

| Ator | Sistema |
|---|---|
| | Sistema impede geração |

---