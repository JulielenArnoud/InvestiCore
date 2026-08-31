# D6 - UC10 - Registrar Atividades de Campo

## Objetivo

Representar o fluxo de registro de atividades de campo, incluindo as validações de horário, restrições da Tarefa, atualização da carga horária e inclusão de observações no Dossiê. O diagrama foi revisado considerando o Caso de Uso atual e o Diagrama de Classes atualizado do projeto.

## Principais alterações

- Preservação da lógica anteriormente correta.
- Sincronização com o UC10 e o Diagrama de Classes atualizados.
- Representação da validação dos horários inicial e final.
- Representação de sobreposição de horários.
- Representação do bloqueio de registro em tarefas concluídas ou canceladas.
- Uso de `Tarefa.validarRestricoes(...)`.
- Uso de `Investigador.atualizarCargaHoraria(...)`.
- Uso de `Dossie.adicionarObservacoes(...)`.
- Manutenção do modelo sem uma entidade Atividade, pois ela não está representada no Diagrama de Classes atual.
- Remoção de detalhes de persistência.

## Adequação ao feedback da avaliação

O diagrama anterior recebeu nota máxima; por isso, sua lógica foi preservada. A revisão teve como objetivo sincronizá-lo com o UC10 e os demais artefatos atualizados, sem introduzir uma entidade que não existe no modelo atual.

## Consistência com os artefatos atuais

A revisão levou em consideração:

- o Caso de Uso atualizado correspondente;
- o Diagrama de Classes atualizado;
- o Diagrama de Casos de Uso atualizado.

## Diagrama

![D6 - UC10 - Registrar Atividades de Campo](./D6-UC10-Registrar-Atividades-de-Campo.svg)
