## UC01 – Atribuir Tarefas

| Campo | Valor |
|---|---|
| **Nome do Caso de Uso** | UC01 - Atribuir Tarefas |
| **Ator Principal** | Chefe de Investigação |
| **Atores Secundários** | Investigador |
| **Resumo** | Permite ao Chefe de Investigação criar uma tarefa ou diligência, vinculá-la a um caso de investigação e atribuí-la a um Investigador. |
| **Pré-condições** | O Chefe de Investigação deve estar autenticado no sistema.<br>Deve existir pelo menos um caso de investigação ativo. |
| **Pós-condições** | A tarefa fica registrada e vinculada ao caso selecionado.<br>Quando houver atribuição, a tarefa fica vinculada ao Investigador e recebe o status "Pendente".<br>Quando não houver atribuição, a tarefa recebe o status "Não Atribuída". |
| **Restrições/Validações** | A data limite não pode ser anterior à data atual.<br>Um Investigador pode possuir no máximo três tarefas ativas. |

### Cenário Principal

| Ações do Ator | Ações do Sistema |
|---|---|
| 1. O Chefe de Investigação acessa a opção "Atribuir Tarefa". | |
| | 2. O sistema exibe a lista de casos de investigação ativos. |
| 3. O Chefe de Investigação seleciona o caso desejado. | |
| | 4. O sistema exibe o formulário da tarefa, solicitando título, descrição, prioridade e data limite, além da lista de Investigadores. disponíveis. |
| 5. O Chefe de Investigação preenche os dados, seleciona um Investigador e confirma a atribuição. | |
| | 6. O sistema valida os dados informados. |
| | 7. O sistema registra a tarefa e a vincula ao caso e ao Investigador selecionados. |
| | 8. O sistema define o status da tarefa como "Pendente". |
| | 9. O sistema confirma o registro e notifica o Investigador sobre a nova atribuição. |

### Cenário Alternativo - Salvar Tarefa sem Atribuição

| Ações do Ator | Ações do Sistema |
|---|---|
| 1. No passo 5 do cenário principal, o Chefe de Investigação preenche os dados, não seleciona um Investigador e escolhe a opção "Salvar sem atribuição". | |
| | 2. O sistema valida os dados informados. |
| | 3. O sistema registra a tarefa, vincula-a ao caso e define seu status como "Não Atribuída". |
| | 4. O sistema confirma o registro e encerra o caso de uso. |

### Cenário de Exceção I - Data Limite Inválida

| Ações do Ator | Ações do Sistema |
|---|---|
| 1. No passo 5 do cenário principal, o Chefe de Investigação informa uma data limite anterior à data atual. | |
| | 2. O sistema identifica que a data limite é inválida. |
| | 3. O sistema informa que a data não pode ser anterior à data atual e mantém o formulário aberto para correção. |
| 4. O Chefe de Investigação corrige a data e confirma novamente. | |
| | 5. O fluxo retorna ao passo 6 do cenário principal. |

### Cenário de Exceção II - Limite de Tarefas do Investigador

| Ações do Ator | Ações do Sistema |
|---|---|
| 1. No passo 5 do cenário principal, o Chefe de Investigação seleciona um Investigador que já possui três tarefas ativas. | |
| | 2. O sistema identifica que o Investigador atingiu o limite de tarefas ativas. |
| | 3. O sistema informa que o Investigador está indisponível para uma nova atribuição e solicita a seleção de outro profissional. |
| 4. O Chefe de Investigação seleciona outro Investigador e confirma novamente. | |
| | 5. O fluxo retorna ao passo 6 do cenário principal. |

---