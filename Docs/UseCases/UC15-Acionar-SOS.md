## UC15 – Acionar SOS

| Campo | Valor |
|---|---|
| **Nome do Caso de Uso** | UC15 - Acionar SOS |
| **Ator** | Investigador |
| **Atores Secundários** | Chefe de Investigação (recebe o alerta) |
| **Resumo** | Permite ao investigador acionar um alerta de emergência durante o trabalho de campo, notificando a chefia e registrando a localização no momento do acionamento. |
| **Pré-condições** | Investigador autenticado e com uma tarefa em andamento<br>Serviço de geolocalização disponível no dispositivo |
| **Pós-condições** | Alerta registrado no sistema com data, hora e localização<br>Chefia notificada |

### Cenário Principal

| Ações do Ator | Ações do Sistema |
|---|---|
| 1. Investigador aciona o botão de SOS. | |
| | 2. Sistema captura a localização atual do investigador. |
| | 3. Sistema registra o alerta com data, hora e localização. |
| | 4. Sistema notifica imediatamente o Chefe de Investigação responsável pelo caso. |
| | 5. Sistema confirma ao investigador que o alerta foi enviado. |

### Cenário de Erro I - Falha na geolocalização

| Ator | Sistema |
|---|---|
| | Sistema não consegue capturar a localização, registra o alerta mesmo assim (sem coordenadas) e notifica a chefia informando a ausência de localização. |

### Cenário de Erro II - Falha no envio da notificação

| Ator | Sistema |
|---|---|
| | Sistema não consegue notificar a chefia, tenta reenviar automaticamente e escala para um canal alternativo (ex.: SMS) até confirmar o recebimento. |

---