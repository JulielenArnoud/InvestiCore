# D7 - UC12 - Consultar Evidências

## Objetivo

Representar o fluxo de consulta de evidências, desde a verificação de permissões e listagem até a seleção, visualização ou download e o registro de auditoria. O diagrama foi revisado considerando o Caso de Uso atual e o Diagrama de Classes atualizado do projeto.

## Principais alterações

- Inclusão de `usuario:Usuario`.
- Inclusão de `evidencia:Evidencia`.
- Uso de `Evidencia.buscarEvidencia()`.
- Correção da nomenclatura para `LogForense.registraEvento()`.
- Uso de `LogForense.registraTentativaInfracao()` para tentativas de acesso negadas.
- Representação da verificação de permissões.
- Representação da listagem e catalogação das evidências.
- Representação da seleção de uma Evidência.
- Separação dos fluxos de visualização e download.
- Registro de auditoria antes da disponibilização do material.
- Remoção de detalhes técnicos desnecessários de banco e armazenamento.

## Adequação ao feedback da avaliação

A revisão incluiu as instâncias de Usuario e Evidencia que estavam ausentes e corrigiu a nomenclatura da operação para `registraEvento()`. Também passou a distinguir o registro comum de auditoria do registro de uma tentativa de acesso negada.

## Consistência com os artefatos atuais

A revisão levou em consideração:

- o Caso de Uso atualizado correspondente;
- o Diagrama de Classes atualizado;
- o Diagrama de Casos de Uso atualizado.

## Diagrama

![D7 - UC12 - Consultar Evidências](./D7-UC12-Consultar-Evidencias.svg)
