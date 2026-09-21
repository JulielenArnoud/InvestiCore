## UC20 – Visualizar tarefas

|  |  |
|---|---|
| **Nome do Caso de Uso** | UC20 - Visualizar Tarefas |
| **Ator** | Investigador |
| **Atores Secundários** | N/A |
| **Resumo** | Permite ao Investigador consultar as tarefas que lhe foram atribuídas e visualizar seus detalhes. |
| **Pré-condições** | O Investigador deve estar autenticado no sistema. |
| **Pós-condições** | As tarefas atribuídas ao Investigador são exibidas.<br>A consulta não altera os dados das tarefas. |
| **Restrições/Validações** | O Investigador só pode visualizar tarefas que lhe foram atribuídas ou para as quais possua permissão de acesso. |

### Cenário Principal

| Ações do Ator | Ações do Sistema |
|---|---|
| 1. O Investigador acessa a opção "Visualizar Tarefas". | |
| | 2. O sistema recupera as tarefas atribuídas ao Investigador. |
| | 3. O sistema exibe a lista de tarefas com título, caso relacionado, prioridade, prazo e status. |
| 4. O Investigador seleciona uma tarefa. | |
| | 5. O sistema exibe os detalhes da tarefa e as ações disponíveis de acordo com seu status. |

### Cenário Alternativo I - Filtrar Tarefas

| Ator | Sistema |
|---|---|
| 1. O Investigador informa filtros de status, prioridade, caso ou prazo. | |
| | 2. O sistema aplica os filtros informados. |
| | 3. O sistema exibe as tarefas correspondentes. |
---