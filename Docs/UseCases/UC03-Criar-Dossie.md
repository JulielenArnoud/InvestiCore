## UC03 – Criar dossiê

|  |  |
|---|---|
| **Nome do Caso de Uso** | UC03 - Criar dossiê |
| **Ator** | Analista de Backoffice |
| **Atores Secundários** | N/A |
| **Resumo** | Permite criar um novo dossiê de investigação, associando as entidades relacionadas ao caso. |
| **Pré-condições** | Usuário autenticado<br>Permissão de analista<br>Deve existir uma solicitação de investigação (UC09) previamente registrada no sistema |
| **Pós-condições** | Dossiê criado<br>Disponível para uso |

### Cenário Principal

| Ações do Ator | Ações do Sistema |
|---|---|
| 1. Seleciona a solicitação de investigação a partir da qual o dossiê será criado. | |
| | 2. Sistema exibe formulário |
| 3. Preenche dados | |
| 4. Executa Caso de Uso "Gerenciar Entidades" (include) | |
| 5. Confirma | |
| | 6. Sistema valida |
| | 7. Sistema salva |
| | 8. Exibe sucesso |

### Cenário de Erro - Dados Inválidos

| Ator | Sistema |
|---|---|
| | 1- Sistema informa erro e solicita correção |

---