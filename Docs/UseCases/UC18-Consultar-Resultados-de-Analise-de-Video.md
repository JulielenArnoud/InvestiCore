## UC18 – Consultar resultados de análise de vídeo

|  |  |
|---|---|
| **Nome do Caso de Uso** | UC18 - Consultar Resultados de Análise de Vídeo |
| **Ator** | Perito |
| **Atores Secundários** | N/A |
| **Resumo** | Permite ao Perito consultar os resultados produzidos por uma análise de vídeo vinculada a uma evidência. |
| **Pré-condições** | O Perito deve estar autenticado e possuir acesso ao caso.<br>Deve existir uma solicitação de análise de vídeo concluída. |
| **Pós-condições** | Os resultados da análise são exibidos ao Perito.<br>A consulta fica registrada para auditoria. |
| **Restrições/Validações** | O material original não pode ser alterado durante a consulta. |

### Cenário Principal

| Ações do Ator | Ações do Sistema |
|---|---|
| 1. O Perito acessa a opção "Consultar Resultados da Análise de Vídeo". | |
| | 2. O sistema exibe as análises concluídas dos casos aos quais o Perito possui acesso. |
| 3. O Perito seleciona uma análise. | |
| | 4. O sistema exibe o vídeo relacionado, os critérios utilizados e os resultados encontrados. |
| 5. O Perito seleciona um resultado específico. | |
| | 6. O sistema exibe os detalhes e o trecho correspondente do vídeo. |
| | 7. O sistema registra a consulta para auditoria. |

### Cenário Alternativo I - Filtrar Resultados

| Ator | Sistema |
|---|---|
| 1. Após a exibição dos resultados, o Perito informa filtros por tipo de resultado ou período do vídeo. | |
| | 2. O sistema exibe somente os resultados correspondentes aos filtros. |

### Cenário de Erro I - Resultado Indisponível

| Ator | Sistema |
|---|---|
| | 1. Caso o resultado não esteja disponível ou a análise ainda não tenha sido concluída, o sistema informa a situação ao Perito. |
| | 2. O sistema retorna à lista de análises. |
---
