# D8 - UC08 - Consultar Metadados

## Objetivo

Representar o fluxo de listagem e seleção de uma Evidência para consulta de metadados, incluindo validação de formato, processamento e os possíveis resultados da extração. O diagrama foi revisado considerando o Caso de Uso atual e o Diagrama de Classes atualizado do projeto.

## Principais alterações

- Representação de `buscarEvidencia()` em um fragmento `loop` durante a listagem das evidências.
- Listagem dos arquivos pelo sistema antes da seleção.
- Repasse de `selecionarArquivo(idEvidencia)` da visão para a controladora.
- Reorganização dos fragmentos `alt` para decisões independentes: formato suportado ou não suportado; processamento concluído ou com falha; metadados completos, parciais ou ausentes.
- Remoção do participante `ServicoMetadados`, que não pertence ao Diagrama de Classes atualizado.
- Uso da entidade Evidencia e de `buscarEvidencia()`.
- Sincronização do fluxo com o UC08 atualizado.

## Adequação ao feedback da avaliação

A revisão colocou a busca repetida de evidências em um `loop`, explicitou o repasse da seleção à controladora e separou as alternativas que antes estavam combinadas em um mesmo fragmento. Os participantes também foram ajustados ao modelo atual.

## Consistência com os artefatos atuais

A revisão levou em consideração:

- o Caso de Uso atualizado correspondente;
- o Diagrama de Classes atualizado;
- o Diagrama de Casos de Uso atualizado.

## Diagrama

![D8 - UC08 - Consultar Metadados](./D8-UC08-Consultar-Metadados.svg)
