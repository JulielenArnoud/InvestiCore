## UC14 – Consultar faturas

|  |  |
|---|---|
| **Nome do Caso de Uso** | UC14 - Consultar faturas |
| **Ator:** | Cliente |
| **Atores Secundários:** | N/A |
| **Resumo:** | Permite ao cliente visualizar faturas relacionadas aos serviços prestados. |
| **Pré-condições:** | Usuário autenticado<br>Existência de faturas registradas |
| **Pós-condições:** | Faturas exibidas ao usuário. |
| **Restrições/Validações:** | O cliente só pode visualizar suas próprias faturas.<br>Faturas devem conter detalhes completos.<br>Dados financeiros devem ser protegidos. |

### Cenário Principal

| Ator | Sistema |
|---|---|
| 1. O cliente acessa a opção "Consultar Faturas". | |
| | 2. O sistema recupera as faturas associadas ao cliente. |
| | 3. O sistema exibe a lista de faturas. |
| 4. O cliente seleciona uma fatura. | |
| | 5. O sistema exibe os detalhes da fatura. |

### Cenário Alternativo - Filtrar Faturas

| Ator | Sistema |
|---|---|
| 1. O cliente aplica filtros (data, valor, status). | |
| | 2. O sistema exibe resultados filtrados. |

### Cenário de Erro I - Nenhuma Fatura Encontrada

| Ator | Sistema |
|---|---|
| | 1. O sistema não encontra registros. |
| | 2. O sistema informa ausência de dados. |

### Cenário de Erro II - Acesso não Autorizado

| Ator | Sistema |
|---|---|
| | 1. O sistema detecta tentativa de acesso indevido. |
| | 2. O sistema bloqueia e informa erro. |

---