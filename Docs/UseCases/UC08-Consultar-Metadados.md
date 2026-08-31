## UC08 – Consultar Metadados

| Campo | Valor |
|---|---|
| **Nome do Caso de Uso** | UC08 - Consultar Metadados |
| **Ator** | Investigador |
| **Atores Secundários** | N/A |
| **Resumo** | Permite ao investigador analisar metadados de arquivos (imagens, documentos, vídeos), extraindo informações como localização, data, dispositivo e autoria. |
| **Pré-condições** | Usuário autenticado<br>Arquivo previamente disponível no sistema |
| **Pós-condições** | Metadados exibidos ao usuário |
| **Restrições/Validações** | Apenas arquivos válidos podem ser analisados<br>O sistema deve preservar a integridade do arquivo original<br>A análise não altera o conteúdo do arquivo |

### Cenário Principal

| Ações do Ator | Ações do Sistema |
|---|---|
| | 1. O sistema lista os arquivos disponíveis vinculados ao caso |
| 2. O ator seleciona um arquivo da lista | |
| 3. O ator solicita a opção "Consultar Metadados" | |
| | 4. O sistema processa o arquivo |
| | 5. O sistema extrai os metadados disponíveis |
| | 6. O sistema exibe as informações ao usuário |

### Cenário alternativo - Metadados parciais

| Ator | Sistema |
|---|---|
| | 1. O sistema identifica que nem todos os dados estão disponíveis<br>2. O sistema exibe apenas os metadados encontrados<br>3. O sistema informa limitação ao usuário |

### Cenário de Erro I - Arquivo sem metadados

| Ator | Sistema |
|---|---|
| | 1. O sistema não encontra informações no arquivo<br>2. O sistema informa que não há metadados disponíveis |

### Cenário de Erro II - Formato não suportado

| Ator | Sistema |
|---|---|
| | 1. O sistema identifica formato incompatível<br>2. O sistema exibe mensagem de erro |

### Cenário de Erro III - Falha no processamento

| Ator | Sistema |
|---|---|
| | 1. O sistema não consegue analisar o arquivo<br>2. O sistema informa erro ao usuário |

---