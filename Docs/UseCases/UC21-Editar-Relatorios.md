## UC21 – Editar relatórios

|  |  |
|---|---|
| **Nome do Caso de Uso** | UC21 - Editar Relatórios |
| **Ator** | Analista de Backoffice |
| **Atores Secundários** | N/A |
| **Resumo** | Permite ao Analista de Backoffice editar o conteúdo de um relatório relacionado a um caso de investigação. |
| **Pré-condições** | O Analista de Backoffice deve estar autenticado.<br>O relatório deve possuir status "Em Elaboração" ou "Necessita de Revisão". |
| **Pós-condições** | As alterações ficam registradas no relatório.<br>O histórico de edição é atualizado. |
| **Restrições/Validações** | Relatórios aprovados não podem ser editados.<br>Somente usuários autorizados podem alterar o relatório. |

### Cenário Principal

| Ações do Ator | Ações do Sistema |
|---|---|
| 1. O Analista de Backoffice acessa "Editar Relatórios". | |
| | 2. O sistema exibe os relatórios disponíveis para edição. |
| 3. O Analista seleciona um relatório. | |
| | 4. O sistema exibe seu conteúdo e os comentários de revisão, quando existirem. |
| 5. O Analista altera o conteúdo e os anexos necessários. | |
| 6. O Analista confirma as alterações. | |
| | 7. O sistema valida os dados. |
| | 8. O sistema salva as alterações, registra o responsável e atualiza o histórico de edição. |
| | 9. O sistema confirma que o relatório foi atualizado. |

### Cenário Alternativo I - Encaminhar para Aprovação

| Ator | Sistema |
|---|---|
| 1. O Analista seleciona "Encaminhar para Aprovação". | |
| | 2. O sistema verifica os campos obrigatórios. |
| | 3. O sistema salva as alterações. |
| | 4. O sistema altera o status para "Aguardando Aprovação". |
| | 5. O sistema disponibiliza o relatório ao Chefe de Investigação. |

### Cenário de Erro I - Relatório não Editável

| Ator | Sistema |
|---|---|
| | 1. Caso o relatório esteja aprovado, excluído ou sendo alterado por outro usuário, o sistema bloqueia a edição. |
| | 2. O sistema informa o motivo do bloqueio ao Analista. |
---