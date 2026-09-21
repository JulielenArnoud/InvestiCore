## UC08 – Consultar metadados

|  |  |
|---|---|
| **Nome do Caso de Uso** | UC08 - Consultar metadados |
| **Ator:** | Investigador |
| **Atores Secundários:** | N/A |
| **Resumo:** | Permite ao investigador analisar metadados de arquivos (imagens, documentos, vídeos), extraindo informações como localização, data, dispositivo e autoria. |
| **Pré-condições:** | Usuário autenticado<br>Arquivo previamente disponível no sistema |
| **Pós-condições:** | Metadados exibidos ao usuário. |
| **Restrições/Validações:** | Apenas arquivos válidos podem ser analisados.<br>O sistema deve preservar a integridade do arquivo original.<br>A análise não altera o conteúdo do arquivo. |

### Cenário Principal

| Ações do Ator | Ações do Sistema |
|---|---|
| 1. O investigador acessa a área de arquivos do caso. | |
| | 2. O sistema lista os arquivos disponíveis vinculados ao caso. |
| 3. O investigador seleciona um arquivo da lista. | |
| 4. O investigador solicita a opção "Consultar Metadados". | |
| | 5. O sistema processa o arquivo. |
| | 6. O sistema extrai os metadados disponíveis. |
| | 7. O sistema exibe as informações ao investigador. |

### Cenário Alternativo - Metadados Parciais

| Ator | Sistema |
|---|---|
| | 1. O sistema identifica que nem todos os dados estão disponíveis. |
| | 2. O sistema exibe apenas os metadados encontrados. |
| | 3. O sistema informa limitação ao usuário. |

### Cenário de Erro I - Arquivo sem Metadados

| Ator | Sistema |
|---|---|
| | 1. O sistema não encontra informações no arquivo. |
| | 2. O sistema informa que não há metadados disponíveis. |

### Cenário de Erro II - Formato não Suportado

| Ator | Sistema |
|---|---|
| | 1. O sistema identifica formato incompatível. |
| | 2. O sistema exibe mensagem de erro. |

### Cenário de Erro III - Falha no Processamento

| Ator | Sistema |
|---|---|
| | 1. O sistema não consegue analisar o arquivo. |
| | 2. O sistema informa erro ao usuário. |

---