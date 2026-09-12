# D5 - UC09 - Solicitar Investigação

## Objetivo

Representar o fluxo de solicitação de investigação, tanto identificada quanto anônima, incluindo a validação dos dados e possíveis falhas de registro. O diagrama foi revisado considerando o Caso de Uso atual e o Diagrama de Classes atualizado do projeto.

## Principais alterações

- Inclusão de `cliente:Cliente` como instância da classe de domínio, separada do ator Cliente.
- Uso de `Caso(solicitacaoDTO)`.
- Uso de `Caso.validarDados()`.
- Representação da solicitação identificada e da solicitação anônima.
- Representação do cenário de dados obrigatórios ausentes.
- Representação de falha no registro.
- Remoção de repositórios e de persistência desnecessários.
- Remoção de decisões do modelo antigo que não fazem parte do UC09 atualizado.

## Adequação ao feedback da avaliação

A ausência apontada na avaliação foi tratada com a inclusão explícita de `cliente:Cliente`, distinguindo a instância de domínio do ator Cliente. O restante do fluxo foi sincronizado com o UC09 atualizado, com suas alternativas de identificação, validação e falha.

## Consistência com os artefatos atuais

A revisão levou em consideração:

- o Caso de Uso atualizado correspondente;
- o Diagrama de Classes atualizado;
- o Diagrama de Casos de Uso atualizado.

## Diagrama

![D5 - UC09 - Solicitar Investigação](./D5-UC09-Solicitar-Investigacao.svg)
