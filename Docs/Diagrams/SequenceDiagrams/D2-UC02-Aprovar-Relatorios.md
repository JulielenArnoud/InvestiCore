# D2 - UC02 - Aprovar Relatórios

## Objetivo

Representar o fluxo de consulta, seleção e avaliação de relatórios pendentes, incluindo aprovação, solicitação de revisão e cancelamento antes da confirmação. O diagrama foi revisado considerando o Caso de Uso atual e o Diagrama de Classes atualizado do projeto.

## Principais alterações

- Remoção dos elementos de persistência.
- Uso de `consultarPendentes()`, definido no modelo atualizado.
- Representação da consulta dos relatórios em um fragmento `loop`.
- Uso de `obterPorId()` para obtenção do relatório.
- Atualização do status do Relatório no cenário de aprovação.
- Atualização da Tarefa associada para "Concluído".
- Uso de `notificarAprovacao()`.
- Uso de `setComentarioRevisao()` no cenário de revisão.
- Uso de `notificarRevisao()`.
- Representação do cenário em que o relatório é excluído ou cancelado antes da confirmação.

## Adequação ao feedback da avaliação

A revisão removeu a persistência desnecessária, substituiu a chamada incorreta de obtenção do relatório por `obterPorId()` e passou a representar `consultarPendentes()` dentro de um `loop`. As operações utilizadas agora correspondem ao modelo atualizado, e os resultados de aprovação e revisão foram explicitados no fluxo.

## Consistência com os artefatos atuais

A revisão levou em consideração:

- o Caso de Uso atualizado correspondente;
- o Diagrama de Classes atualizado;
- o Diagrama de Casos de Uso atualizado.

## Diagrama

![D2 - UC02 - Aprovar Relatórios](./D2-UC02-Aprovar-Relatorios.svg)
