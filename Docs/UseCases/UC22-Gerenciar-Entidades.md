## UC22 – Gerenciar Entidades

|  |  |
|---|---|
| **Nome do Caso de Uso** | UC22 - Gerenciar Entidades |
| **Ator** | Analista de Backoffice |
| **Atores Secundários** | N/A |
| **Resumo** | Permite ao Analista de Backoffice cadastrar, consultar, editar e vincular pessoas, organizações, veículos e outros elementos relevantes a um dossiê. |
| **Pré-condições** | O Analista de Backoffice deve estar autenticado.<br>Deve existir um dossiê quando o objetivo for vincular uma entidade. |
| **Pós-condições** | A entidade fica cadastrada ou atualizada.<br>Quando solicitado, fica vinculada ao dossiê selecionado. |
| **Restrições/Validações** | O sistema deve verificar possíveis duplicidades antes de cadastrar uma entidade.<br>A remoção de um vínculo não deve excluir os registros históricos da entidade. |

### Cenário Principal - Cadastrar e Vincular Entidade

| Ações do Ator | Ações do Sistema |
|---|---|
| 1. O Analista acessa as entidades de um dossiê. | |
| | 2. O sistema exibe as entidades vinculadas e as opções disponíveis. |
| 3. O Analista seleciona "Cadastrar Entidade". | |
| | 4. O sistema exibe o formulário. |
| 5. O Analista informa o tipo da entidade e seus dados. | |
| 6. O Analista confirma o cadastro. | |
| | 7. O sistema valida os dados e verifica possíveis duplicidades. |
| | 8. O sistema cadastra a entidade e a vincula ao dossiê. |
| | 9. O sistema confirma o cadastro e o vínculo. |

### Cenário Alternativo I - Vincular Entidade Existente

| Ator | Sistema |
|---|---|
| 1. O Analista pesquisa uma entidade já cadastrada. | |
| | 2. O sistema apresenta as entidades correspondentes à pesquisa. |
| 3. O Analista seleciona o registro desejado e confirma o vínculo ao dossiê. | |
| | 4. O sistema registra o vínculo da entidade ao dossiê. |

### Cenário Alternativo II - Editar Entidade

| Ator | Sistema |
|---|---|
| 1. O Analista seleciona uma entidade cadastrada. | |
| | 2. O sistema exibe os dados da entidade. |
| 3. O Analista altera os dados necessários e confirma as alterações. | |
| | 4. O sistema valida e salva as alterações. |
| | 5. O sistema registra o responsável pela edição. |

### Cenário de Erro I - Possível Duplicidade

| Ator | Sistema |
|---|---|
| | 1. O sistema identifica uma entidade com dados semelhantes e apresenta a possível duplicidade. |
| 2. O Analista opta por vincular a entidade existente ou retornar ao formulário para corrigir os dados. | |
---