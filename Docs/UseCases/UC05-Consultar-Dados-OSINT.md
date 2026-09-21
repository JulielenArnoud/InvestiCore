## UC05 – Consultar dados OSINT

|  |  |
|---|---|
| **Nome do Caso de Uso** | UC05 - Consultar dados OSINT |
| **Ator:** | Investigador |
| **Atores Secundários:** | Fontes OSINT (sistema externo) |
| **Resumo:** | Permite consultar, em fontes públicas externas (redes sociais, bases públicas, mecanismos de busca — OSINT), dados sobre uma entidade relacionada ao caso, complementando a base interna do sistema. |
| **Pré-condições:** | Usuário autenticado<br>Fonte OSINT (sistema externo) disponível/acessível |
| **Pós-condições:** | Dados exibidos. |

### Cenário Principal

| Ator | Sistema |
|---|---|
| 1. Acessa consulta OSINT. | |
| 2. Informa critérios. | |
| | 3. Sistema envia a consulta às fontes OSINT (sistema externo) e aguarda o retorno. |
| | 4. Sistema exibe resultados consolidados. |

### Cenário Alternativo - Analisar Metadados

| Ator | Sistema |
|---|---|
| 1. O investigador solicita análise detalhada. | |
| | 2. Executa Caso de Uso "Consultar Metadados". |

### Cenário de Erro I - Nenhum Dado Encontrado

| Ator | Sistema |
|---|---|
| | Sistema informa ausência de resultados. |

### Cenário de Erro II - Falha na Fonte Externa

| Ator | Sistema |
|---|---|
| | Sistema informa indisponibilidade da fonte OSINT e sugere nova tentativa. |

---