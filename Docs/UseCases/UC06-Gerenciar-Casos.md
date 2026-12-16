## UC06 – Gerenciar casos

|  |  |
|---|---|
| **Nome do Caso de Uso** | UC06 - Gerenciar Casos |
| **Ator** | Analista de Backoffice |
| **Atores Secundários** | N/A |
| **Resumo** | Permite gerenciar o ciclo de vida de um caso de investigação: consultar, editar dados cadastrais e alterar o status (em andamento, concluído, arquivado). |
| **Pré-condições** | Caso existente<br>Usuário com permissão de analista |
| **Pós-condições** | Status ou dados do caso atualizados |

### Cenário Principal

| Ações do Ator | Ações do Sistema |
|---|---|
| 1. Seleciona caso | |
| 2. Escolhe a ação: editar dados cadastrais ou alterar status | |
| 3. Confirma | |
| | 4. Sistema valida e atualiza |

### Cenário Alternativo - Alterar Apenas o Status do Caso

| Ator | Sistema |
|---|---|
| 1. Escolhe novo status (em andamento, concluído, arquivado) | |
| 2. Confirma | |
| | 3. Sistema atualiza o status |

### Cenário de Erro I - Status Inválido

| Ator | Sistema |
|---|---|
| | Sistema rejeita |

### Cenário de Erro II - Caso já Encerrado

| Ator | Sistema |
|---|---|
| | Sistema bloqueia |

---