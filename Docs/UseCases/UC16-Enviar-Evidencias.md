## UC16 – Enviar Evidências

| Campo | Valor |
|---|---|
| **Nome do Caso de Uso** | UC16 - Enviar Evidências |
| **Ator** | Perito |
| **Atores Secundários** | N/A |
| **Resumo** | Permite ao perito enviar (fazer upload de) arquivos de evidência digital — imagens, vídeos, documentos — para o dossiê do caso. |
| **Pré-condições** | Caso/dossiê existente<br>Perito autenticado e com permissão sobre o caso |
| **Pós-condições** | Evidência armazenada no sistema, vinculada ao caso<br>Registro de cadeia de custódia criado (data, hora e usuário responsável pelo envio) |

### Cenário Principal

| Ações do Ator | Ações do Sistema |
|---|---|
| 1. Perito acessa o caso e seleciona "Enviar Evidências". | |
| | 2. Sistema exibe a área de upload. |
| 3. Perito seleciona o(s) arquivo(s) e confirma o envio. | |
| | 4. Sistema valida o(s) arquivo(s) (formato e tamanho permitidos). |
| | 5. Sistema armazena o(s) arquivo(s) e gera o registro de cadeia de custódia. |
| | 6. Sistema confirma o envio ao perito. |

### Cenário de Erro I - Formato não suportado

| Ator | Sistema |
|---|---|
| | Sistema rejeita o arquivo e informa os formatos aceitos. |

### Cenário de Erro II - Arquivo corrompido

| Ator | Sistema |
|---|---|
| | Sistema detecta falha na integridade do arquivo durante o upload e solicita novo envio. |

### Cenário de Erro III - Tamanho excedido

| Ator | Sistema |
|---|---|
| | Sistema informa o limite de tamanho permitido e recusa o envio. |

---