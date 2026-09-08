## UC23 – Monitorar Equipe via GPS

|  |  |
|---|---|
| **Nome do Caso de Uso** | UC23 - Monitorar Equipe via GPS |
| **Ator** | Chefe de Investigação |
| **Atores Secundários** | Investigador |
| **Resumo** | Permite ao Chefe de Investigação acompanhar a localização dos Investigadores durante tarefas de campo em andamento. |
| **Pré-condições** | O Chefe de Investigação deve estar autenticado e autorizado.<br>Deve existir pelo menos uma tarefa de campo em andamento com compartilhamento de localização ativo. |
| **Pós-condições** | As localizações disponíveis são exibidas ao Chefe de Investigação.<br>O acesso ao monitoramento fica registrado. |
| **Restrições/Validações** | O monitoramento só pode ocorrer durante tarefas autorizadas e em andamento.<br>O sistema deve indicar a data e a hora da última localização recebida. |

### Cenário Principal

| Ações do Ator | Ações do Sistema |
|---|---|
| 1. O Chefe de Investigação acessa a opção "Monitorar Equipe via GPS". | |
| | 2. O sistema verifica a autorização do Chefe de Investigação. |
| | 3. O sistema exibe os Investigadores com tarefas de campo em andamento e localização disponível. |
| 4. O Chefe de Investigação seleciona um Investigador. | |
| | 5. O sistema exibe a última localização recebida, data, hora, tarefa e caso relacionados. |
| | 6. O sistema atualiza a localização enquanto o monitoramento estiver ativo. |
| | 7. O sistema registra o acesso ao monitoramento. |

### Cenário Alternativo I - Visualizar Toda a Equipe

| Ator | Sistema |
|---|---|
| 1. O Chefe de Investigação seleciona a opção "Visualizar Toda a Equipe". | |
| | 2. O sistema exibe simultaneamente as localizações disponíveis dos Investigadores em atividade. |
---