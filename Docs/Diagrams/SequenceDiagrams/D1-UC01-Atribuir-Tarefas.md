# D1 - UC01 - Atribuir Tarefas

## Objetivo

Representar o fluxo de consulta de casos ativos e investigadores, validação dos dados, verificação de sobrecarga e criação e atribuição de uma tarefa. O diagrama foi revisado considerando o Caso de Uso atual e o Diagrama de Classes atualizado do projeto.

## Principais alterações

- Remoção dos elementos de persistência e repositórios.
- Uso de `consultarCasosAtivos()`, `consultarInvestigadores()` e `verificarSobrecarga()`, definidos no Diagrama de Classes atualizado.
- Uso de fragmentos `loop` nas consultas de casos ativos e investigadores.
- Remoção de `salvarTarefa()` e uso de `criarTarefa(...)`.
- Representação do cenário de data limite inválida.
- Representação da verificação de sobrecarga do Investigador.
- Representação da criação de tarefa sem atribuição.
- Uso de `notificarNovaTarefa()` após uma atribuição bem-sucedida.
- Alinhamento dos status ao Caso de Uso atual: "Pendente" e "Não Atribuída".

## Adequação ao feedback da avaliação

A revisão removeu participantes de persistência que não eram necessários, adotou as operações agora definidas nas classes correspondentes e colocou as consultas repetidas em fragmentos `loop`. Também eliminou `salvarTarefa()`, que não pertence à classe Tarefa, e detalhou as validações e alternativas previstas no fluxo atual.

## Consistência com os artefatos atuais

A revisão levou em consideração:

- o Caso de Uso atualizado correspondente;
- o Diagrama de Classes atualizado;
- o Diagrama de Casos de Uso atualizado.

## Diagrama

![D1 - UC01 - Atribuir Tarefas](./D1-UC01-Atribuir-Tarefas.svg)
