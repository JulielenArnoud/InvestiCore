## UC17 – Solicitar Análise de Vídeo

| Campo | Valor |
|---|---|
| **Nome do Caso de Uso** | UC17 - Solicitar Análise de Vídeo |
| **Ator** | Perito |
| **Atores Secundários** | N/A |
| **Resumo** | Permite ao perito solicitar uma análise técnica aprofundada sobre um vídeo já vinculado ao caso. |
| **Pré-condições** | Vídeo previamente enviado e disponível no sistema<br>Perito autenticado |
| **Pós-condições** | Solicitação de análise registrada com status "Pendente"<br>Vídeo colocado na fila de análise |

### Cenário Principal

| Ações do Ator | Ações do Sistema |
|---|---|
| 1. Perito seleciona o vídeo desejado. | |
| 2. Perito solicita a opção "Solicitar Análise de Vídeo". | |
| | 3. Sistema exibe formulário para especificar o tipo de análise desejada (ex.: reconhecimento facial, aprimoramento de imagem). |
| 4. Perito preenche e confirma a solicitação. | |
| | 5. Sistema valida os dados. |
| | 6. Sistema registra a solicitação com status "Pendente" e a coloca na fila de análise. |
| | 7. Sistema confirma o registro ao perito. |

### Cenário Alternativo I - Priorizar análise

| Ator | Sistema |
|---|---|
| 1. Perito marca a solicitação como urgente. | |
| | 2. Sistema reordena a fila de análise, dando prioridade a essa solicitação. |

### Cenário de Erro I - Vídeo indisponível/corrompido

| Ator | Sistema |
|---|---|
| | Sistema identifica que o vídeo não pode ser processado e informa o erro ao perito. |

---