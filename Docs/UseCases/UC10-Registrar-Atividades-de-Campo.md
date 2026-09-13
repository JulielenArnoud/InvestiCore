## UC10 – Registrar atividades de campo

|  |  |
|---|---|
| **Nome do Caso de Uso** | UC10 - Registrar atividades de campo |
| **Ator Principal** | Investigador |
| **Atores Secundários** | N/A |
| **Resumo** | Permite ao investigador registrar as atividades realizadas durante uma investigação, incluindo a descrição dos acontecimentos e o período trabalhado. |
| **Pré-condições** | O investigador deve estar autenticado no sistema.<br>A tarefa deve estar atribuída ao investigador e possuir o status "Em andamento". |
| **Pós-condições** | A atividade e as horas trabalhadas ficam registradas e vinculadas à tarefa e ao caso de investigação.<br>As horas registradas ficam disponíveis para a composição da fatura do caso. |
| **Restrições/Validações** | O horário final deve ser posterior ao horário inicial.<br>O período informado não pode coincidir com outro registro de atividade do investigador.<br>Não é permitido registrar atividades em tarefas concluídas ou canceladas. |

### Cenário Principal

| Ações do Ator | Ações do Sistema |
|---|---|
| 1. O investigador acessa uma tarefa que está em andamento. | |
| | 2. O sistema exibe os detalhes da tarefa e a opção "Registrar Atividade". |
| 3. O investigador seleciona a opção "Registrar Atividade". | |
| | 4. O sistema exibe o formulário, solicitando a descrição da atividade, a data, o horário inicial e o horário final. |
| 5. O investigador preenche a descrição da atividade e a data. | |
| 6. O investigador preenche o horário inicial e o horário final. | |
| 7. O investigador confirma o registro. | |
| | 8. O sistema valida os dados informados. |
| | 9. O sistema verifica se o período informado coincide com outro registro de atividade do investigador. |
| | 10. O sistema registra a atividade e as horas trabalhadas, vinculando-as à tarefa e ao caso de investigação. |
| | 11. O sistema informa que a atividade foi registrada com sucesso. |

### Cenário de Erro I - Dados Inválidos

| Ações do Ator | Ações do Sistema |
|---|---|
| 1. No passo 7 do cenário principal, o investigador confirma o registro com dados incompletos ou um horário final anterior ou igual ao horário inicial. | |
| | 2. O sistema identifica os campos inválidos. |
| | 3. O sistema informa o problema e mantém o formulário aberto para correção. |
| 4. O investigador corrige os dados e confirma novamente. | |
| | 5. O fluxo retorna ao passo 8 do cenário principal. |

### Cenário de Erro II - Bloqueio de Sobreposição de Horários

| Ações do Ator | Ações do Sistema |
|---|---|
| 1. No passo 7 do cenário principal, o investigador confirma um registro cujo período coincide com outra atividade já registrada. | |
| | 2. O sistema identifica a sobreposição de horários. |
| | 3. O sistema informa o conflito, não registra a atividade e mantém o formulário aberto para correção. |
| 4. O investigador altera o período informado e confirma novamente. | |
| | 5. O fluxo retorna ao passo 8 do cenário principal. |

---