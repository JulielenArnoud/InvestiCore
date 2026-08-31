## UC09 – Solicitar Investigação

| Campo | Valor |
|---|---|
| **Nome do Caso de Uso** | UC09 - Solicitar Investigação |
| **Ator** | Cliente |
| **Atores Secundários** | N/A |
| **Resumo** | Permite ao cliente registrar uma solicitação de investigação, fornecendo informações iniciais sobre o caso. |
| **Pré-condições** | Usuário autenticado (quando necessário)<br>Canal de solicitação disponível |
| **Pós-condições** | Solicitação registrada no sistema<br>Caso disponível para análise interna |
| **Restrições/Validações** | O sistema deve permitir envio com informações mínimas<br>Solicitações devem ser registradas com data e hora<br>Dados sensíveis devem ser protegidos |

### Cenário Principal

| Ações do Ator | Ações do Sistema |
|---|---|
| 1. O ator acessa a opção "Solicitar Investigação" | |
| | 2. O sistema exibe formulário de solicitação |
| 3. O ator preenche os dados do caso | |
| 4. O ator envia a solicitação | |
| | 5. O sistema valida os dados |
| | 6. O sistema registra a solicitação |
| | 7. O sistema confirma o envio |

### Cenário alternativo - Solicitação anônima

| Ator | Sistema |
|---|---|
| 1. O ator opta por não se identificar | |
| | 2. O sistema permite envio com dados mínimos |

### Cenário de Erro I - Dados obrigatórios ausentes

| Ator | Sistema |
|---|---|
| | 1. O sistema identifica campos não preenchidos<br>2. O sistema solicita correção |

### Cenário de Erro II - Falha no envio

| Ator | Sistema |
|---|---|
| | 1. O sistema não consegue registrar a solicitação<br>2. O sistema informa erro ao usuário |

---