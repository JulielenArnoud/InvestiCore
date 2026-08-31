## UC02 – Aprovar Relatórios

| Campo | Valor |
|---|---|
| **Nome do Caso de Uso** | UC02 - Aprovar Relatórios |
| **Ator Principal** | Chefe de Investigação |
| **Atores Secundários** | N/A |
| **Resumo** | Este caso de uso descreve os passos realizados pelo Chefe de Investigação para avaliar um relatório de diligência submetido por um Investigador, podendo aprová-lo para encerrar a tarefa ou devolvê-lo solicitando revisões e correções. |
| **Pré-condições** | O Chefe de Investigação deve estar autenticado no sistema.<br>Deve existir pelo menos um relatório submetido por um investigador com o status "Aguardando Aprovação". |
| **Pós-condições** | O status do relatório é atualizado no banco de dados para "Aprovado" ou "Necessita-se de Revisão". |

### Cenário Principal

| Ações do Ator | Ações do Sistema |
|---|---|
| 1. O Chefe de Investigação solicita a visualização de relatórios pendentes. | |
| | 2. O sistema exibe uma lista de todas as tarefas e relatórios com status "Aguardando Aprovação". |
| 3. O Chefe seleciona um relatório específico. | |
| | 4. O sistema exibe os detalhes do relatório (texto, fotos anexadas, áudios, despesas da diligência). |
| 5. O Chefe de Investigação clica na opção de "Aprovar Relatório". | |
| | 6. O sistema atualiza o status do relatório e da tarefa associada para "Concluído". |
| | 7. O sistema notifica o Investigador responsável sobre a aprovação e retorna à lista de pendências. |

### Cenário Alternativo - Solicitar Revisão do Relatório

| Ações do Ator | Ações do Sistema |
|---|---|
| 1. No passo 5, em vez de aprovar, o Chefe seleciona a opção "Solicitar Revisão". | |
| | 2. O sistema exige o preenchimento de um campo de "Comentários/Motivo da Recusa". |
| 3. O Chefe preenche os apontamentos do que deve ser corrigido e confirma. | |
| | 4. O sistema altera o status do relatório para "Necessita-se de Revisão". |
| | 5. O sistema notifica o Investigador com as observações do Chefe, liberando o relatório para edição novamente. |

### Cenário de Exceção - Relatório Excluído ou Cancelado

| Ações do Ator | Ações do Sistema |
|---|---|
| 1. O Chefe clica em aprovar, mas o relatório foi excluído ou cancelado pelo investigador instantes antes. | |
| | 2. O sistema informa que o relatório já não se encontra disponível no banco de dados. |
| | 3. O sistema aborta a aprovação e retorna à tela inicial de pendências. |

---