## UC14 – Consultar Faturas

| Campo | Valor |
|---|---|
| **Nome do Caso de Uso** | UC14 - Consultar Faturas |
| **Ator** | Cliente |
| **Atores Secundários** | N/A |
| **Resumo** | Permite ao cliente visualizar faturas relacionadas aos serviços prestados. |
| **Pré-condições** | Usuário autenticado<br>Existência de faturas registradas |
| **Pós-condições** | Faturas exibidas ao usuário |
| **Restrições/Validações** | O cliente só pode visualizar suas próprias faturas<br>Faturas devem conter detalhes completos<br>Dados financeiros devem ser protegidos |

### Cenário Principal

| Ações do Ator | Ações do Sistema |
|---|---|
| 1. O ator acessa a opção "Consultar Faturas" | |
| | 2. O sistema recupera as faturas associadas ao usuário |
| | 3. O sistema exibe a lista de faturas |
| 4. O ator seleciona uma fatura | |
| | 5. O sistema exibe os detalhes da fatura |

### Cenário alternativo - Filtrar faturas

| Ator | Sistema |
|---|---|
| 1. O ator aplica filtros (data, valor, status) | |
| | 2. O sistema exibe resultados filtrados |

### Cenário de Erro I - Nenhuma fatura encontrada

| Ator | Sistema |
|---|---|
| | 1. O sistema não encontra registros<br>2. O sistema informa ausência de dados |

### Cenário de Erro II - Acesso não autorizado

| Ator | Sistema |
|---|---|
| | 1. O sistema detecta tentativa de acesso indevido<br>2. O sistema bloqueia e informa erro |

---