# Requisitos Funcionais — InvestiCore

## Requisitos de Produto

### 1. Gerenciamento de Investigações (Investigation Management)

Requisitos relacionados à criação, solicitação, atribuição e gerenciamento das investigações e tarefas.

| ID       | Requisito                                                                                                                   | Ator(es)              | UC   |
| :------- | :-------------------------------------------------------------------------------------------------------------------------- | :-------------------- | :--- |
| **RF01** | O sistema deve permitir que o Head of Investigation atribua uma tarefa a um investigador, vinculando-a a um caso existente. | Head of Investigation | UC01 |
| **RF03** | O sistema deve permitir que o Back-Office Analyst crie um dossiê de investigação, disponibilizando-o para uso.              | Back-Office Analyst   | UC03 |
| **RF06** | O sistema deve permitir que o Back-Office Analyst altere o status de um caso para em andamento, concluído ou arquivado.     | Back-Office Analyst   | UC06 |
| **RF09** | O sistema deve permitir que os Clientes enviem uma solicitação de Investigação fornecendo informações iniciais do caso.     | Client                | UC09 |
| **RF15** | O sistema deve permitir que o Investigador visualize a lista de tarefas atribuídas a ele.                                   | Investigator          | UC20 |
| **RF22** | O sistema deve permitir que o Back-Office Analyst gerencie (crie, edite) entidades investigadas.                            | Back-Office Analyst   | UC22 |
| **RF23** | O sistema deve permitir que o Head of Investigation monitore a localização da equipe via GPS.                               | Head of Investigation | UC23 |

---

### 2. Evidências e Análise Forense (Evidence and Forensic Analysis)

Requisitos relacionados à coleta, consulta, extração e análise de evidências digitais.

| ID       | Requisito                                                                                                                                                                                   | Ator(es)                      | UC   |
| :------- | :------------------------------------------------------------------------------------------------------------------------------------------------------------------------------------------ | :---------------------------- | :--- |
| **RF08** | O sistema deve permitir que o Investigador analise metadados de arquivos (imagens, documentos, vídeos), permitindo a extração de informações como localização, data, dispositivo e autoria. | Investigator                  | UC08 |
| **RF12** | O sistema deve permitir que investigadores e peritos forenses visualizem evidências digitais armazenadas no cofre digital, gerando um registro de auditoria para cada acesso.               | Investigator, Forensic Expert | UC12 |
| **RF13** | O sistema deve permitir que o perito forense realize a extração forense de dispositivos apreendidos, recuperando arquivos excluídos e gerando um relatório automático.                      | Forensic Expert               | UC13 |
| **RF17** | O sistema deve permitir que o Investigador visualize a análise de geolocalização relacionada a uma entidade ou caso investigado.                                                            | Investigator                  | UC19 |
| **RF18** | O sistema deve permitir que o Perito Forense envie evidências coletadas para um caso.                                                                                                       | Forensic Expert               | UC16 |
| **RF19** | O sistema deve permitir que o Perito Forense solicite uma análise de vídeo para uma evidência.                                                                                              | Forensic Expert               | UC17 |
| **RF20** | O sistema deve permitir que o Perito Forense visualize os resultados de uma análise de vídeo solicitada.                                                                                    | Forensic Expert               | UC18 |

---

### 3. Relatórios e Atividades (Reports and Activities)

Requisitos relacionados ao registro, revisão e edição das informações produzidas durante as investigações.

| ID       | Requisito                                                                                                                                           | Ator(es)              | UC   |
| :------- | :-------------------------------------------------------------------------------------------------------------------------------------------------- | :-------------------- | :--- |
| **RF02** | O sistema deve permitir que o Head of Investigation revise os relatórios enviados pelos investigadores, aprovando-os ou devolvendo-os para revisão. | Head of Investigation | UC02 |
| **RF10** | O sistema deve permitir que os Investigadores registrem atividades de campo, registrando notas factuais e o tempo gasto em uma tarefa atribuída.    | Investigator          | UC10 |
| **RF21** | O sistema deve permitir que o Back-Office Analyst edite um relatório antes ou depois do envio.                                                      | Back-Office Analyst   | UC21 |

---

### 4. Consulta e Inteligência (Query and Intelligence)

Requisitos relacionados à consulta de informações públicas e aos vínculos entre entidades e investigações anteriores.

| ID       | Requisito                                                                                                                                  | Ator(es)     | UC   |
| :------- | :----------------------------------------------------------------------------------------------------------------------------------------- | :----------- | :--- |
| **RF05** | O sistema deve permitir que o Investigador consulte dados disponíveis publicamente coletados automaticamente.                              | Investigator | UC05 |
| **RF11** | O sistema deve permitir que os Investigadores consultem vínculos entre uma entidade investigada e casos anteriores armazenados no sistema. | Investigator | UC11 |

---

### 5. Operações de Campo (Field Operations)

Requisitos relacionados ao suporte às atividades realizadas durante as operações de campo.

| ID       | Requisito                                                                                   | Ator(es)     | UC   |
| :------- | :------------------------------------------------------------------------------------------ | :----------- | :--- |
| **RF16** | O sistema deve permitir que o Investigador acione um alerta SOS durante operações de campo. | Investigator | UC15 |

---

### 6. Faturamento e Despesas (Billing and Expenses)

Requisitos relacionados ao registro de despesas, geração de faturas e consulta de informações financeiras.

| ID       | Requisito                                                                                                          | Ator(es)            | UC   |
| :------- | :----------------------------------------------------------------------------------------------------------------- | :------------------ | :--- |
| **RF04** | O sistema deve permitir que o Back-Office Analyst gere uma fatura para um caso, com base nas despesas registradas. | Back-Office Analyst | UC04 |
| **RF07** | O sistema deve permitir que o Back-Office Analyst registre despesas relacionadas aos casos.                        | Back-Office Analyst | UC07 |
| **RF14** | O sistema deve permitir que os Clientes visualizem as faturas referentes aos serviços prestados.                   | Client              | UC14 |

---

## Resumo

| Categoria                          | Total de Requisitos |
| :--------------------------------- | :------------------ |
| **Gerenciamento de Investigações** | 7                   |
| **Evidências e Análise Forense**   | 7                   |
| **Relatórios e Atividades**        | 3                   |
| **Consulta e Inteligência**        | 2                   |
| **Operações de Campo**             | 1                   |
| **Faturamento e Despesas**         | 3                   |
| ***Total***                        | 23                  |
