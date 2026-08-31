## UC03 – Criar Dossiê

| Campo | Valor |
|---|---|
| **Nome do Caso de Uso** | UC03 - Criar Dossiê |
| **Ator** | Analista de Backoffice |
| **Atores Secundários** | N/A |
| **Resumo** | Permite criar um novo dossiê de investigação, associando as entidades relacionadas ao caso. |
| **Pré-condições** | Usuário autenticado<br>Permissão de analista |
| **Pós-condições** | Dossiê criado<br>Disponível para uso |

### Cenário Principal

| Ações do Ator | Ações do Sistema |
|---|---|
| 1. Acessa "Criar Dossiê" | |
| | 2. Sistema exibe formulário |
| 3. Preenche dados | |
| 4. Executa Caso de Uso "Gerenciar Entidades" (include) | |
| 5. Confirma | |
| | 6. Sistema valida |
| | 7. Sistema salva |
| | 8. Exibe sucesso |

### Cenário de Erro - Dados inválidos

| Ator | Sistema |
|---|---|
| | 1- Sistema informa erro e solicita correção |

---