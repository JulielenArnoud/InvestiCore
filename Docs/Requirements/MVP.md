# Proposta de MVP - InvestiCore

MVP (Minimum Viable Product, ou Produto Mínimo Viável) é a primeira versão de um sistema que contém apenas as funcionalidades essenciais para que ele consiga cumprir seu objetivo principal e entregar valor ao usuário.

No caso do InvestiCore, o MVP deve permitir que uma investigação seja iniciada, organizada, atribuída a um investigador, tenha atividades registradas, evidências coletadas e registradas, e que essas informações possam ser posteriormente consultadas. O MVP também contempla o registro das despesas e a geração de faturas, permitindo representar o fluxo básico do serviço de investigação.

A definição do MVP foi baseada na priorização dos requisitos utilizando o modelo MoSCoW, considerando principalmente os requisitos classificados como Must Have, que são essenciais para o funcionamento do sistema. Alguns requisitos classificados como Should Have também foram incluídos quando contribuem para completar um fluxo essencial.

## 1. Fluxo Central do MVP

O fluxo mínimo viável do InvestiCore será:

**Solicitação → Criação do dossiê → Atribuição → Visualização da tarefa → Coleta de evidência → Registro da atividade → Registro das despesas → Geração da fatura → Consulta das evidências e faturas**

### 1.1 Solicitação

O fluxo começa quando o cliente envia uma solicitação de investigação com as informações iniciais do caso.

Essa etapa corresponde ao RF09, classificado como Must Have, pois é o requisito que inicia todo o processo de investigação.

### 1.2 Criação do Dossiê

Após a solicitação, o Back-Office Analyst cria o dossiê da investigação e o disponibiliza para utilização.

Essa etapa corresponde ao RF03, classificado como Must Have, pois o dossiê é a base onde a investigação, as entidades, as evidências e as tarefas são organizadas.

O gerenciamento das entidades investigadas, definido pelo RF22, também será incluído como parte de apoio à criação e organização do dossiê.

### 1.3 Atribuição

O Head of Investigation atribui uma tarefa a um investigador, vinculando-a a um caso existente.

Essa etapa corresponde ao RF01, classificado como Must Have, pois sem a atribuição nenhum investigador recebe o trabalho necessário para dar continuidade à investigação.

### 1.4 Visualização das Tarefas

O Investigador poderá visualizar as tarefas que foram atribuídas a ele.

Essa funcionalidade corresponde ao RF15, classificado como Must Have, pois permite que o Investigador saiba quais atividades deve executar.

### 1.5 Coleta de Evidências

A coleta de evidências é uma das principais etapas do MVP. O Forensic Expert poderá realizar a extração forense de dispositivos e submeter as evidências coletadas ao caso.

Essa etapa envolve o RF13 e o RF18, ambos classificados como Must Have. O RF13 trata da extração forense de dispositivos, enquanto o RF18 permite que as evidências coletadas sejam enviadas para um caso.

### 1.6 Registro das Atividades

Durante a investigação, o Investigador poderá registrar as atividades realizadas, incluindo notas factuais e o tempo gasto na execução da tarefa.

Essa etapa corresponde ao RF10, classificado como Must Have, por representar o registro central do trabalho realizado pelo Investigador.

### 1.7 Registro das Despesas

O Back-Office Analyst poderá registrar as despesas relacionadas aos casos.

Essa etapa corresponde ao RF07, classificado como Must Have, pois as despesas são utilizadas como base para a geração das faturas.

### 1.8 Geração de Faturas

O Back-Office Analyst poderá gerar uma fatura para um caso com base nas despesas registradas.

Essa etapa corresponde ao RF04, classificado como Must Have, pois o faturamento faz parte do escopo mínimo para representar o fluxo comercial do serviço de investigação.

### 1.9 Consulta das Evidências e Faturas

Investigadores e peritos poderão consultar as evidências armazenadas no sistema. O cliente também poderá consultar as faturas referentes aos serviços prestados.

A consulta das evidências corresponde ao RF12, classificado como Must Have. O acesso às evidências deve gerar um registro de auditoria.

A consulta das faturas corresponde ao RF14, classificado como Should Have. Esse requisito foi incluído no MVP para completar o fluxo básico de faturamento para o cliente.

## 2. Requisitos Funcionais do MVP

Para facilitar a consulta durante a avaliação, os requisitos funcionais são apresentados em ordem numérica. As caixas abaixo permitem visualizar a descrição do requisito sem precisar consultar outro arquivo.

| ID | Prioridade | Status no MVP | UC |
| :--- | :--- | :--- | :--- |
| RF01 | Must Have | Incluído | UC01 |
| RF02 | Should Have | Adiado | UC02 |
| RF03 | Must Have | Incluído | UC03 |
| RF04 | Must Have | Incluído | UC04 |
| RF05 | Should Have | Adiado | UC05 |
| RF06 | Should Have | Adiado | UC06 |
| RF07 | Must Have | Incluído | UC07 |
| RF08 | Should Have | Adiado | UC08 |
| RF09 | Must Have | Incluído | UC09 |
| RF10 | Must Have | Incluído | UC10 |
| RF11 | Could Have | Adiado | UC11 |
| RF12 | Must Have | Incluído | UC12 |
| RF13 | Must Have | Incluído | UC13 |
| RF14 | Should Have | Incluído | UC14 |
| RF15 | Must Have | Incluído | UC15 |
| RF16 | Should Have | Adiado | UC16 |
| RF17 | Could Have | Adiado | UC17 |
| RF18 | Must Have | Incluído | UC18 |
| RF19 | Could Have | Adiado | UC19 |
| RF20 | Could Have | Adiado | UC20 |
| RF21 | Should Have | Adiado | UC21 |
| RF22 | Must Have | Incluído | UC22 |
| RF23 | Could Have | Adiado | UC23 |

### RF01

<details>
<summary><strong>Ver descrição do RF01</strong></summary>

**Requisito:** O sistema deve permitir que o Head of Investigation atribua uma tarefa a um investigador, vinculando-a a um caso existente.

**Ator:** Head of Investigation  
**UC:** UC01  
**Prioridade:** Must Have  
**Status:** Incluído no MVP

</details>

### RF02

<details>
<summary><strong>Ver descrição do RF02</strong></summary>

**Requisito:** O sistema deve permitir que o Head of Investigation revise os relatórios enviados pelos investigadores, aprovando-os ou devolvendo-os para revisão.

**Ator:** Head of Investigation  
**UC:** UC02  
**Prioridade:** Should Have  
**Status:** Adiado

</details>

### RF03

<details>
<summary><strong>Ver descrição do RF03</strong></summary>

**Requisito:** O sistema deve permitir que o Back-Office Analyst crie um dossiê de investigação, disponibilizando-o para uso.

**Ator:** Back-Office Analyst  
**UC:** UC03  
**Prioridade:** Must Have  
**Status:** Incluído no MVP

</details>

### RF04

<details>
<summary><strong>Ver descrição do RF04</strong></summary>

**Requisito:** O sistema deve permitir que o Back-Office Analyst gere uma fatura para um caso, com base nas despesas registradas.

**Ator:** Back-Office Analyst  
**UC:** UC04  
**Prioridade:** Must Have  
**Status:** Incluído no MVP

</details>

### RF05

<details>
<summary><strong>Ver descrição do RF05</strong></summary>

**Requisito:** O sistema deve permitir que o Investigador consulte dados disponíveis publicamente coletados automaticamente.

**Ator:** Investigator  
**UC:** UC05  
**Prioridade:** Should Have  
**Status:** Adiado

</details>

### RF06

<details>
<summary><strong>Ver descrição do RF06</strong></summary>

**Requisito:** O sistema deve permitir que o Back-Office Analyst altere o status de um caso para em andamento, concluído ou arquivado.

**Ator:** Back-Office Analyst  
**UC:** UC06  
**Prioridade:** Should Have  
**Status:** Adiado

</details>

### RF07

<details>
<summary><strong>Ver descrição do RF07</strong></summary>

**Requisito:** O sistema deve permitir que o Back-Office Analyst registre despesas relacionadas aos casos.

**Ator:** Back-Office Analyst  
**UC:** UC07  
**Prioridade:** Must Have  
**Status:** Incluído no MVP

</details>

### RF08

<details>
<summary><strong>Ver descrição do RF08</strong></summary>

**Requisito:** O sistema deve permitir que o Investigador analise metadados de arquivos (imagens, documentos, vídeos), permitindo a extração de informações como localização, data, dispositivo e autoria.

**Ator:** Investigator  
**UC:** UC08  
**Prioridade:** Should Have  
**Status:** Adiado

</details>

### RF09

<details>
<summary><strong>Ver descrição do RF09</strong></summary>

**Requisito:** O sistema deve permitir que os Clientes enviem uma solicitação de Investigação fornecendo informações iniciais do caso.

**Ator:** Client  
**UC:** UC09  
**Prioridade:** Must Have  
**Status:** Incluído no MVP

</details>

### RF10

<details>
<summary><strong>Ver descrição do RF10</strong></summary>

**Requisito:** O sistema deve permitir que os Investigadores registrem atividades de campo, registrando notas factuais e o tempo gasto em uma tarefa atribuída.

**Ator:** Investigator  
**UC:** UC10  
**Prioridade:** Must Have  
**Status:** Incluído no MVP

</details>

### RF11

<details>
<summary><strong>Ver descrição do RF11</strong></summary>

**Requisito:** O sistema deve permitir que os Investigadores consultem vínculos entre uma entidade investigada e casos anteriores armazenados no sistema.

**Ator:** Investigator  
**UC:** UC11  
**Prioridade:** Could Have  
**Status:** Adiado

</details>

### RF12

<details>
<summary><strong>Ver descrição do RF12</strong></summary>

**Requisito:** O sistema deve permitir que investigadores e peritos forenses visualizem evidências digitais armazenadas no cofre digital, gerando um registro de auditoria para cada acesso.

**Atores:** Investigator, Forensic Expert  
**UC:** UC12  
**Prioridade:** Must Have  
**Status:** Incluído no MVP

</details>

### RF13

<details>
<summary><strong>Ver descrição do RF13</strong></summary>

**Requisito:** O sistema deve permitir que o perito forense realize a extração forense de dispositivos apreendidos, recuperando arquivos excluídos e gerando um relatório automático.

**Ator:** Forensic Expert  
**UC:** UC13  
**Prioridade:** Must Have  
**Status:** Incluído no MVP

</details>

### RF14

<details>
<summary><strong>Ver descrição do RF14</strong></summary>

**Requisito:** O sistema deve permitir que os Clientes visualizem as faturas referentes aos serviços prestados.

**Ator:** Client  
**UC:** UC14  
**Prioridade:** Should Have  
**Status:** Incluído no MVP

</details>

### RF15

<details>
<summary><strong>Ver descrição do RF15</strong></summary>

**Requisito:** O sistema deve permitir que o Investigador visualize a lista de tarefas atribuídas a ele.

**Ator:** Investigator  
**UC:** UC15  
**Prioridade:** Must Have  
**Status:** Incluído no MVP

</details>

### RF16

<details>
<summary><strong>Ver descrição do RF16</strong></summary>

**Requisito:** O sistema deve permitir que o Investigador acione um alerta SOS durante operações de campo.

**Ator:** Investigator  
**UC:** UC16  
**Prioridade:** Should Have  
**Status:** Adiado

</details>

### RF17

<details>
<summary><strong>Ver descrição do RF17</strong></summary>

**Requisito:** O sistema deve permitir que o Investigador visualize a análise de geolocalização relacionada a uma entidade ou caso investigado.

**Ator:** Investigator  
**UC:** UC17  
**Prioridade:** Could Have  
**Status:** Adiado

</details>

### RF18

<details>
<summary><strong>Ver descrição do RF18</strong></summary>

**Requisito:** O sistema deve permitir que o Perito Forense envie evidências coletadas para um caso.

**Ator:** Forensic Expert  
**UC:** UC18  
**Prioridade:** Must Have  
**Status:** Incluído no MVP

</details>

### RF19

<details>
<summary><strong>Ver descrição do RF19</strong></summary>

**Requisito:** O sistema deve permitir que o Perito Forense solicite uma análise de vídeo para uma evidência.

**Ator:** Forensic Expert  
**UC:** UC19  
**Prioridade:** Could Have  
**Status:** Adiado

</details>

### RF20

<details>
<summary><strong>Ver descrição do RF20</strong></summary>

**Requisito:** O sistema deve permitir que o Perito Forense visualize os resultados de uma análise de vídeo solicitada.

**Ator:** Forensic Expert  
**UC:** UC20  
**Prioridade:** Could Have  
**Status:** Adiado

</details>

### RF21

<details>
<summary><strong>Ver descrição do RF21</strong></summary>

**Requisito:** O sistema deve permitir que o Back-Office Analyst edite um relatório antes ou depois do envio.

**Ator:** Back-Office Analyst  
**UC:** UC21  
**Prioridade:** Should Have  
**Status:** Adiado

</details>

### RF22

<details>
<summary><strong>Ver descrição do RF22</strong></summary>

**Requisito:** O sistema deve permitir que o Back-Office Analyst gerencie (crie, edite) entidades investigadas.

**Ator:** Back-Office Analyst  
**UC:** UC22  
**Prioridade:** Must Have  
**Status:** Incluído no MVP

</details>

### RF23

<details>
<summary><strong>Ver descrição do RF23</strong></summary>

**Requisito:** O sistema deve permitir que o Head of Investigation monitore a localização da equipe via GPS.

**Ator:** Head of Investigation  
**UC:** UC23  
**Prioridade:** Could Have  
**Status:** Adiado

</details>

## 3. Casos de Uso Incluídos no MVP

Os seguintes casos de uso serão incluídos na primeira versão:

| UC | Funcionalidade | RF | Prioridade |
| :--- | :--- | :--- | :--- |
| UC01 | Atribuição de tarefa | RF01 | Must Have |
| UC03 | Criação do dossiê de investigação | RF03 | Must Have |
| UC04 | Geração de fatura | RF04 | Must Have |
| UC07 | Registro de despesas | RF07 | Must Have |
| UC09 | Solicitação de investigação pelo cliente | RF09 | Must Have |
| UC10 | Registro de atividades de campo | RF10 | Must Have |
| UC12 | Consulta de evidências digitais | RF12 | Must Have |
| UC13 | Extração forense de dispositivos | RF13 | Must Have |
| UC14 | Consulta de faturas pelo cliente | RF14 | Should Have |
| UC15 | Visualização das tarefas atribuídas | RF15 | Must Have |
| UC18 | Submissão de evidências coletadas | RF18 | Must Have |
| UC22 | Gerenciamento de entidades investigadas | RF22 | Must Have |

A seleção considera os requisitos classificados como Must Have na priorização. O RF14 também foi incluído por completar o fluxo básico de faturamento para o cliente.

## 4. RNFs Mínimos do MVP

Para que o MVP possa operar de forma segura, íntegra e coerente com a arquitetura proposta, foram considerados obrigatórios somente os requisitos não funcionais classificados como Must Have na priorização.

| RNF | Prioridade | Motivo da Inclusão |
| :--- | :--- | :--- |
| RNF-SEG-02 | Must Have | Garante o controle de acesso aos dados e às operações permitidas para cada usuário. |
| RNF-SEG-03 | Must Have | Protege dados pessoais, financeiros e evidências contra acesso não autorizado. |
| RNF-SEG-12 | Must Have | Permite identificar vulnerabilidades por meio de testes de segurança automatizados. |
| RNF-SEG-14 | Must Have | Reduz riscos durante o desenvolvimento e a implantação por meio de controles de segurança no CI/CD. |
| RNF-PER-02 | Must Have | Garante que a extração forense apresente progresso e não bloqueie a operação do sistema. |
| RNF-CON-01 | Must Have | Mantém as operações sobre os arquivos originais em modo somente leitura. |
| RNF-CON-02 | Must Have | Evita inconsistências em operações que precisam ser concluídas de forma atômica. |
| RNF-CON-03 | Must Have | Impede a dupla apropriação de horas registradas. |
| RNF-MAN-01 | Must Have | Mantém a separação entre domínio e infraestrutura e contribui para uma arquitetura modular. |
| RNF-USU-03 | Must Have | Garante feedback imediato e indicação de progresso em operações longas. |
| RNF-LEG-01 | Must Have | Estabelece o tratamento dos dados pessoais de acordo com a LGPD. |
| RNF-LEG-04 | Must Have | Considera minimização de dados e Privacy by Design desde a concepção do sistema. |
| RNF-LEG-07 | Must Have | Preserva a integridade e a rastreabilidade das evidências digitais e da cadeia de custódia. |
| RNF-LEG-09 | Must Have | Permite o registro temporal das ações relevantes realizadas no sistema. |

<details>
<summary>Ver descrição do RNF-SEG-02</summary>

**Requisito:** Controle de Acesso RBAC e ABAC

O sistema deve combinar controle de acesso baseado em papéis (RBAC) e atributos (ABAC), incluindo verificações contextuais de IP, dispositivo e horário.

**Prioridade:** Must Have

</details>

<details>
<summary>Ver descrição do RNF-SEG-03</summary>

**Requisito:** Criptografia de Dados em Repouso e Trânsito

Todos os dados sensíveis (financeiros e pessoais) devem ser criptografados com AES-256 em repouso e TLS/mTLS em trânsito. Senhas devem usar Argon2.

**Prioridade:** Must Have

</details>

<details>
<summary>Ver descrição do RNF-SEG-12</summary>

**Requisito:** Testes de Segurança Automatizados

Submissão do sistema a testes dinâmicos (DAST), estáticos (SAST) e interativos (IAST) de segurança.

**Prioridade:** Must Have

</details>

<details>
<summary>Ver descrição do RNF-SEG-14</summary>

**Requisito:** DevSecOps e Segurança em CI/CD

Pipeline de desenvolvimento com verificação de segredos, scanning de infraestrutura como código e assinatura de artefatos.

**Prioridade:** Must Have

</details>

<details>
<summary>Ver descrição do RNF-PER-02</summary>

**Requisito:** Processamento de Extração Forense

A extração forense de dispositivos (bit-a-bit) deve ser otimizada para não impactar o desempenho geral do sistema, com exibição de progresso ao Perito.

**Prioridade:** Must Have

</details>

<details>
<summary>Ver descrição do RNF-CON-01</summary>

**Requisito:** Preservação da Integridade de Arquivos

Análise de metadados e consulta a evidências não devem modificar o arquivo original (operações *read-only*).

**Prioridade:** Must Have

</details>

<details>
<summary>Ver descrição do RNF-CON-02</summary>

**Requisito:** Consistência de Dados (Atomicidade)

Transações (ex: registro de atividades, criação de dossiê, geração de fatura) devem ser atômicas. Em caso de falha, o sistema deve reverter a operação.

**Prioridade:** Must Have

</details>

<details>
<summary>Ver descrição do RNF-CON-03</summary>

**Requisito:** Prevenção de Conflitos Temporais

O sistema deve impedir a apropriação de horas em dois casos simultâneos para o mesmo investigador.

**Prioridade:** Must Have

</details>

<details>
<summary>Ver descrição do RNF-MAN-01</summary>

**Requisito:** Modularidade e Arquitetura Hexagonal

O sistema deve ser implementado de forma modular, com arquitetura hexagonal / ports and adapters, garantindo inversão de dependência (Domínio não depende da Infraestrutura).

**Prioridade:** Must Have

</details>

<details>
<summary>Ver descrição do RNF-USU-03</summary>

**Requisito:** Feedback Imediato ao Usuário

O sistema deve fornecer feedback imediato para cada ação (mensagem de sucesso, notificação de erro, alerta de sobrecarga). Operações longas devem exibir indicadores de progresso.

**Prioridade:** Must Have

</details>

<details>
<summary>Ver descrição do RNF-LEG-01</summary>

**Requisito:** Conformidade com a LGPD (Lei Geral de Proteção de Dados)

Todo tratamento de dados pessoais (CPFs, e-mails, imagens, geolocalização) deve estar em conformidade com a LGPD, incluindo consentimento, finalidade clara e direito ao esquecimento.

**Prioridade:** Must Have

</details>

<details>
<summary>Ver descrição do RNF-LEG-04</summary>

**Requisito:** Minimização de Dados e Privacidade por Design

O sistema deve coletar apenas dados estritamente necessários e adotar privacidade desde a concepção (`privacy by design`).

**Prioridade:** Must Have

</details>

<details>
<summary>Ver descrição do RNF-LEG-07</summary>

**Requisito:** Preservação de Provas Digitais (Cadeia de Custódia)

Evidências digitais e logs de auditoria devem ser armazenados de forma a manter sua integridade jurídica e admissibilidade em processos judiciais.

**Prioridade:** Must Have

</details>

<details>
<summary>Ver descrição do RNF-LEG-09</summary>

**Requisito:** Registro de Data e Hora

Todas as ações importantes (solicitações, submissões, aprovações) devem ser registradas com data e hora precisas e imutáveis, para fins de prestação de contas e análise temporal.

**Prioridade:** Must Have

</details>

Esses 14 requisitos foram classificados como Must Have na priorização dos requisitos não funcionais e serão considerados no desenvolvimento do MVP.

Os demais RNFs classificados como Should Have, Could Have ou Won't Have poderão ser evoluídos em versões posteriores, conforme o prazo e o retorno do professor.

## 5. Outras Funcionalidades Adiadas

As funcionalidades abaixo não fazem parte do fluxo mínimo da primeira versão:

- RF02: Revisão e aprovação de relatórios.
- RF05: Consulta automática de dados públicos.
- RF06: Gerenciamento do status do caso.
- RF08: Análise de metadados.
- RF11: Consulta de vínculos entre entidades e casos anteriores.
- RF16: Acionamento de alerta SOS.
- RF17: Análise de geolocalização.
- RF19: Solicitação de análise de vídeo.
- RF20: Consulta dos resultados da análise de vídeo.
- RF21: Edição de relatórios pelo Back-Office Analyst.
- RF23: Monitoramento da localização da equipe via GPS.

Essas funcionalidades agregam valor ao sistema, mas não são indispensáveis para que o fluxo básico de solicitação, atribuição, coleta, registro, faturamento e consulta seja executado.

## 6. RNFs que Ficam para Versões Futuras

Os requisitos não funcionais também foram priorizados para evitar que todos sejam tratados como obrigatórios na primeira versão.

Entre os requisitos que poderão ser evoluídos posteriormente estão:

- RNF-SEG-01: Autenticação Multifator.
- RNF-SEG-04: Isolamento de dados e microssegmentação.
- RNF-SEG-05: WAF, Anti-Bot e Rate Limiting.
- RNF-SEG-06: DLP e marca d'água.
- RNF-SEG-07: Gerenciamento de acesso privilegiado.
- RNF-SEG-08: Ofuscação e classificação de dados.
- RNF-SEG-09: Playbooks automatizados de resposta a incidentes.
- RNF-SEG-10: Inteligência de ameaças.
- RNF-SEG-11: Segurança em contêineres e Runtime Policy.
- RNF-SEG-13: SBOM e varredura de vulnerabilidades.
- RNF-SEG-15: Verificação de integridade e proveniência SLSA.
- RNF-PER-01: Meta de desempenho das operações.
- RNF-SCA-01: Suporte a grandes volumes de evidências.
- RNF-SCA-02: Escalabilidade horizontal do cluster de inteligência.
- RNF-DISP-01: Cluster, balanceamento de carga e mecanismos de resiliência.
- RNF-DISP-02: Failover automático em múltiplas regiões.
- RNF-DISP-03: Plano de continuidade de negócios.
- RNF-DISP-04: Engenharia do Caos.
- RNF-DISP-05: Backups criptografados e armazenamento offsite.
- RNF-DISP-06: Meta de disponibilidade.
- RNF-CON-04: Trilha de auditoria com mecanismos avançados de integridade.
- RNF-CON-05: Retomada de extrações interrompidas.
- RNF-MAN-02: Compatibilidade com Write-Blockers e gaiolas de Faraday.
- RNF-MAN-03: Suporte ampliado a formatos de arquivos.
- RNF-MAN-04: Observabilidade, métricas e tracing.
- RNF-POR-01: Portabilidade entre ambientes de infraestrutura.
- RNF-POR-02: Integração com sistemas legados.
- RNF-COM-01: Compatibilidade ampliada com navegadores e dispositivos.
- RNF-COM-02: Fallback para APIs externas.
- RNF-USU-01: Evolução da organização da interface.
- RNF-USU-02: Visualização em grafo interativo.
- RNF-USU-04: Acessibilidade conforme WCAG.
- RNF-LEG-02: RIPD e apoio à análise de risco.
- RNF-LEG-03: Rastreabilidade para processos de notificação.
- RNF-LEG-05: Pseudonimização em ambientes de não produção.
- RNF-LEG-06: Portabilidade dos dados.
- RNF-LEG-08: Cobertura de OWASP Top 10 e MITRE ATT&CK.
- RNF-LEG-10: Retenção controlada de dados.

Esses requisitos foram classificados como Should Have, Could Have ou Won't Have, permitindo que sejam desenvolvidos em versões posteriores sem comprometer o funcionamento inicial do sistema.

## 7. Proposta Final de MVP

A primeira versão do InvestiCore terá como objetivo principal permitir a execução do fluxo básico de uma investigação, desde a solicitação inicial feita pelo cliente até a consulta das evidências armazenadas e a representação do fluxo financeiro básico.

O MVP será composto pelas seguintes etapas:

1. Cliente solicita uma investigação.
2. Back-Office Analyst cria o dossiê.
3. Back-Office Analyst gerencia as entidades investigadas.
4. Head of Investigation atribui a tarefa.
5. Investigador visualiza suas tarefas.
6. Forensic Expert realiza a extração forense.
7. Forensic Expert submete as evidências.
8. Investigador registra as atividades realizadas.
9. Back-Office Analyst registra as despesas.
10. Back-Office Analyst gera a fatura.
11. Investigadores e peritos consultam as evidências.
12. Cliente consulta a fatura.

Esse conjunto representa o menor fluxo capaz de demonstrar o propósito central do InvestiCore: organizar uma investigação, direcionar o trabalho aos responsáveis, registrar as atividades realizadas, armazenar evidências, representar o fluxo financeiro básico e permitir a consulta dessas informações de forma segura e rastreável.

As análises avançadas, o monitoramento operacional e os mecanismos de segurança que não são essenciais para a primeira entrega serão desenvolvidos em versões posteriores, mantendo o escopo da primeira entrega concentrado nas funcionalidades essenciais.
