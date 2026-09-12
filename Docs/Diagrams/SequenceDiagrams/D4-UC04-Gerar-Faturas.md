# D4 - UC04 - Gerar Faturas

## Objetivo

Representar o fluxo de consolidação dos dados financeiros de um Caso e de criação de uma Fatura, incluindo despesas pendentes, ajustes manuais e dados insuficientes. O diagrama foi revisado considerando o Caso de Uso atual e o Diagrama de Classes atualizado do projeto.

## Principais alterações

- Preservação da lógica anteriormente correta.
- Sincronização do fluxo com o UC04 atualizado e com o novo Diagrama de Classes.
- Uso de `Caso.consolidarDadosFinanceiros()`.
- Uso de `Fatura.criar(...)`.
- Uso de `Fatura.associarDespesas()`.
- Representação de UC07 - Registrar Despesas como interação referenciada quando existem despesas pendentes.
- Representação do ajuste manual de valores.
- Representação do cenário de dados financeiros insuficientes.
- Remoção de detalhes de persistência desnecessários para a lógica de negócio.

## Adequação ao feedback da avaliação

O diagrama anterior recebeu nota máxima; por isso, sua lógica foi preservada. A revisão teve como objetivo sincronizá-lo com o UC04 e os demais artefatos atualizados do projeto, mantendo o foco na lógica de negócio.

## Consistência com os artefatos atuais

A revisão levou em consideração:

- o Caso de Uso atualizado correspondente;
- o Diagrama de Classes atualizado;
- o Diagrama de Casos de Uso atualizado.

## Diagrama

![D4 - UC04 - Gerar Faturas](./D4-UC04-Gerar-Faturas.svg)
