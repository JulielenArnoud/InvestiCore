## UC19 – Consultar Análise de Geolocalização

|  |  |
|---|---|
| **Nome do Caso de Uso** | UC19 - Consultar Análise de Geolocalização |
| **Ator** | Investigador |
| **Atores Secundários** | N/A |
| **Resumo** | Permite ao Investigador consultar informações de geolocalização relacionadas a um caso, como posições, trajetos e períodos registrados. |
| **Pré-condições** | O Investigador deve estar autenticado e possuir acesso ao caso.<br>Devem existir dados de geolocalização vinculados ao caso. |
| **Pós-condições** | A análise de geolocalização é exibida ao Investigador.<br>A consulta não altera os dados originais. |
| **Restrições/Validações** | Somente dados autorizados e relacionados ao caso podem ser consultados. |

### Cenário Principal

| Ações do Ator | Ações do Sistema |
|---|---|
| 1. O Investigador acessa um caso e seleciona "Consultar Análise de Geolocalização". | |
| | 2. O sistema verifica a permissão de acesso e exibe os dados de geolocalização disponíveis. |
| 3. O Investigador informa o período e seleciona as entidades que deseja analisar. | |
| | 4. O sistema processa os critérios informados. |
| | 5. O sistema exibe as posições e os trajetos encontrados em ordem cronológica. |
| 6. O Investigador seleciona um registro. | |
| | 7. O sistema exibe os detalhes de localização, data, hora e entidade relacionada. |

### Cenário Alternativo I - Alterar Critérios

| Ator | Sistema |
|---|---|
| 1. O Investigador altera o período ou as entidades selecionadas. | |
| | 2. O sistema processa novamente os critérios informados. |
| | 3. O sistema atualiza os resultados apresentados. |

### Cenário de Erro I - Nenhum Dado Encontrado

| Ator | Sistema |
|---|---|
| | 1. Caso não existam registros para os critérios informados, o sistema informa a ausência de dados. |
| | 2. O sistema permite que os critérios sejam alterados. |
----
