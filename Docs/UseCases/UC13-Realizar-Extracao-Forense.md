## UC13 – Realizar Extração Forense

| Campo | Valor |
|---|---|
| **Nome do Caso de Uso** | UC13 - Realizar Extração Forense |
| **Ator Principal** | Perito |
| **Atores Secundários** | Ferramenta de Extração Forense |
| **Resumo** | Permite ao perito realizar a coleta controlada de dados de um dispositivo relacionado a um caso de investigação, preservando a integridade do material obtido. |
| **Pré-condições** | O perito deve estar autenticado e autorizado a realizar a extração.<br>O caso de investigação deve estar cadastrado no sistema.<br>O dispositivo deve estar cadastrado, disponível e conectado para análise. |
| **Pós-condições** | O material extraído fica registrado e vinculado ao caso de investigação.<br>As informações de integridade e da cadeia de custódia ficam armazenadas no sistema. |
| **Restrições/Validações** | A extração deve preservar o conteúdo original do dispositivo.<br>Somente peritos autorizados podem executar o procedimento.<br>As etapas da extração devem ser registradas para auditoria. |

### Cenário Principal

| Ações do Ator | Ações do Sistema |
|---|---|
| 1. O perito acessa a opção "Realizar Extração Forense". | |
| | 2. O sistema exibe os casos disponíveis e os dispositivos cadastrados. |
| 3. O perito seleciona o caso e o dispositivo que será analisado. | |
| | 4. O sistema exibe os dados do dispositivo e solicita a confirmação da extração. |
| 5. O perito confirma o início do procedimento. | |
| | 6. O sistema verifica a autorização do perito e as condições do dispositivo. |
| | 7. O sistema inicia a coleta dos dados por meio da ferramenta de extração forense. |
| | 8. O sistema recebe o material extraído e verifica sua integridade. |
| | 9. O sistema registra a data, o responsável e as informações da cadeia de custódia. |
| | 10. O sistema vincula os artefatos extraídos ao caso de investigação. |
| | 11. O sistema informa que a extração foi concluída com sucesso. |

### Cenário de Erro I - Dispositivo Indisponível ou Incompatível

| Ações do Ator | Ações do Sistema |
|---|---|
| 1. No passo 5 do cenário principal, o perito confirma o início da extração. | |
| | 2. O sistema identifica que o dispositivo está desconectado, indisponível ou não é compatível com a ferramenta de extração. |
| | 3. O sistema não inicia o procedimento e informa o motivo ao perito. |
| 4. O perito verifica o dispositivo ou seleciona outro equipamento. | |
| | 5. O fluxo retorna ao passo 3 do cenário principal. |

### Cenário de Erro II - Interrupção Durante a Extração

| Ações do Ator | Ações do Sistema |
|---|---|
| 1. Durante o passo 7 do cenário principal, ocorre uma falha de comunicação ou uma interrupção do procedimento. | |
| | 2. O sistema interrompe a operação de forma controlada. |
| | 3. O sistema registra a falha e informa que a extração não foi concluída. |
| 4. O perito solicita uma nova tentativa. | |
| | 5. O fluxo retorna ao passo 5 do cenário principal. |

### Cenário de Erro III - Falha na Verificação de Integridade

| Ações do Ator | Ações do Sistema |
|---|---|
| 1. No passo 8 do cenário principal, o sistema não consegue confirmar a integridade do material extraído. | |
| | 2. O sistema marca o resultado como inválido e impede sua disponibilização como evidência. |
| | 3. O sistema registra a ocorrência e informa o problema ao perito. |
| 4. O perito solicita uma nova extração. | |
| | 5. O fluxo retorna ao passo 5 do cenário principal. |

---