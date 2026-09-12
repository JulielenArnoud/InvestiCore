# Proposta de MVP - InvestiCore

MVP (Minimum Viable Product, ou Produto Mínimo Viável) é a primeira versão de um sistema que contém apenas as funcionalidades essenciais para que ele consiga cumprir seu objetivo principal e entregar valor ao usuário.

No caso do InvestiCore, o MVP deve permitir que uma investigação seja iniciada, organizada, atribuída a um investigador, tenha evidências coletadas e registradas, e que essas informações possam ser posteriormente consultadas.

A definição do MVP foi baseada na priorização dos requisitos utilizando o modelo MoSCoW, considerando principalmente os requisitos classificados como Must Have, que são essenciais para o funcionamento do sistema.

## 1. Fluxo Central do MVP

O fluxo mínimo viável do InvestiCore será:

Solicitação → Criação do dossiê → Atribuição → Visualização da tarefa → Coleta de evidência → Registro da atividade → Consulta das evidências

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

O investigador poderá visualizar as tarefas que foram atribuídas a ele.

Essa funcionalidade corresponde ao RF15, classificado como Must Have, pois permite que o investigador saiba quais atividades deve executar.

### 1.5 Coleta de Evidências

A coleta de evidências é uma das principais etapas do MVP. O Forensic Expert poderá submeter as evidências coletadas ao caso.

Essa funcionalidade corresponde ao RF18, classificado como Must Have, pois é por meio dela que as evidências entram no sistema.

Também será considerado o RF13, referente à extração forense de dispositivos, classificado como Must Have na priorização.

### 1.6 Registro das Atividades

Durante a investigação, o Investigador poderá registrar as atividades realizadas, incluindo notas factuais e o tempo gasto na execução da tarefa.

Essa etapa corresponde ao RF10, classificado como Must Have, por representar o registro central do trabalho realizado pelo investigador.

### 1.7 Consulta das Evidências

Investigadores e peritos poderão consultar as evidências armazenadas no sistema.

Essa funcionalidade corresponde ao RF12, classificado como Must Have, pois a consulta das evidências digitais é uma função central do sistema. O acesso às evidências também deve gerar um registro de auditoria.

## 2. UCs Incluídos no MVP

Os seguintes casos de uso serão incluídos na primeira versão:

| UC | Funcionalidade | RF | Prioridade |
| :--- | :--- | :--- | :--- |
| UC01 | Atribuição de tarefa | RF01 | Must Have |
| UC03 | Criação do dossiê de investigação | RF03 | Must Have |
| UC09 | Solicitação de investigação pelo cliente | RF09 | Must Have |
| UC10 | Registro de atividades de campo | RF10 | Must Have |
| UC12 | Consulta de evidências digitais | RF12 | Must Have |
| UC13 | Extração forense de dispositivos | RF13 | Must Have |
| UC15 | Visualização das tarefas atribuídas | RF15 | Must Have |
| UC18 | Submissão de evidências coletadas | RF18 | Must Have |
| UC22 | Gerenciamento de entidades investigadas | RF22 | Must Have |

A seleção considera os requisitos classificados como Must Have na priorização. Esses requisitos formam o fluxo necessário para que uma investigação possa ser iniciada, organizada, executada e consultada.

## 3. RNFs de Segurança Mínimos Obrigatórios

Para que o MVP possa operar de forma segura, os seguintes requisitos não funcionais foram considerados obrigatórios:

| RNF | Requisito | Motivo da Inclusão |
| :--- | :--- | :--- |
| RNF SEG 02 | Controle de acesso RBAC e ABAC | Garante que cada usuário tenha acesso somente às informações e operações permitidas. |
| RNF SEG 03 | Criptografia de dados em repouso e em trânsito | Protege dados pessoais, financeiros e evidências contra acesso não autorizado. |
| RNF SEG 04 | Isolamento de dados e microssegmentação | Garante o isolamento das informações entre diferentes clientes e investigações. |
| RNF SEG 07 | Gerenciamento de acesso privilegiado | Aplica o princípio do menor privilégio para funções críticas. |
| RNF SEG 12 | Testes de segurança automatizados | Permite identificar vulnerabilidades antes que o sistema seja disponibilizado. |
| RNF SEG 14 | DevSecOps e segurança em CI/CD | Evita o vazamento de segredos e problemas de segurança durante o desenvolvimento e implantação. |

Esses requisitos foram classificados como Must Have na priorização dos requisitos não funcionais.

Além dos requisitos de segurança, os requisitos relacionados à conformidade legal e à integridade das evidências também são obrigatórios, principalmente:

- RNF LEG 01: Conformidade com a LGPD.
- RNF LEG 04: Minimização de dados e Privacy by Design.
- RNF LEG 07: Preservação de provas digitais e cadeia de custódia.
- RNF LEG 09: Registro de data e hora.
- RNF LEG 10: Retenção controlada de dados.

Esses requisitos foram classificados como Must Have na priorização.

## 4. O que Fica Fora da Primeira Versão

Algumas funcionalidades serão deixadas para versões futuras por não serem essenciais para o fluxo principal da investigação.

**RF04 e RF14: Faturamento**

O RF04, responsável pela geração de faturas, e o RF14, responsável pela visualização das faturas pelo cliente, ficarão fora do MVP. Essas funcionalidades não são necessárias para que o fluxo principal da investigação aconteça. Além disso, o RF14 depende do processo de faturamento definido no RF04.

**RF07: Registro de Despesas**

O RF07 ficará fora da primeira versão por estar relacionado ao processo financeiro e não ser necessário para iniciar, executar ou consultar uma investigação.

**RF16: SOS**

O RF16, responsável pelo acionamento de um alerta SOS durante operações de campo, ficará para uma versão futura. Apesar de ser uma funcionalidade importante, não impede a execução do fluxo principal da investigação.

**RF23: Monitoramento de Localização**

O RF23, responsável pelo monitoramento da localização da equipe via GPS, ficará fora da primeira versão por ser uma funcionalidade complementar de acompanhamento operacional.

## 5. Outras Funcionalidades Adiadas

Além dos requisitos classificados como Won't Have, algumas funcionalidades classificadas como Should Have ou Could Have também serão deixadas para versões posteriores por não serem necessárias para o fluxo mínimo.

Entre elas estão:

- RF02: Revisão e aprovação de relatórios.
- RF05: Consulta automática de dados públicos.
- RF06: Gerenciamento do status do caso.
- RF08: Análise de metadados.
- RF11: Consulta de vínculos entre entidades e casos anteriores.
- RF17: Análise de geolocalização.
- RF19: Solicitação de análise de vídeo.
- RF20: Consulta dos resultados da análise de vídeo.
- RF21: Edição de relatórios pelo Back-Office Analyst.

Essas funcionalidades agregam valor ao sistema, mas não são indispensáveis para que o fluxo básico de solicitação, atribuição, coleta, registro e consulta seja executado.

## 6. RNFs que Ficam para Versões Futuras

Os requisitos não funcionais também foram priorizados para evitar que todos sejam tratados como obrigatórios na primeira versão.

Entre os requisitos que podem ser evoluídos posteriormente estão:

- RNF SEG 01: Autenticação Multifator.
- RNF SEG 05: WAF, Anti-Bot e Rate Limiting.
- RNF SEG 06: DLP e marca d'água.
- RNF SEG 08: Ofuscação e classificação de dados.
- RNF SEG 10: Inteligência de ameaças.
- RNF SEG 11: Segurança em contêineres e Runtime Policy.
- RNF SEG 13: SBOM e varredura de vulnerabilidades.
- RNF SEG 15: Verificação de integridade e proveniência SLSA.
- RNF DISP 02: Failover automático em múltiplas regiões.
- RNF DISP 04: Engenharia do Caos.
- RNF SCA 02: Escalabilidade horizontal do cluster de inteligência.

Esses requisitos foram classificados como Should Have, Could Have ou Won't Have, permitindo que sejam desenvolvidos em versões posteriores sem comprometer o funcionamento inicial do sistema.

## 7. Proposta Final de MVP

A primeira versão do InvestiCore terá como objetivo principal permitir a execução do fluxo básico de uma investigação, desde a solicitação inicial feita pelo cliente até a consulta das evidências armazenadas.

O MVP será composto pelas seguintes etapas:

1. Cliente solicita uma investigação
2. Back-Office Analyst cria o dossiê
3. Head of Investigation atribui a tarefa
4. Investigador visualiza suas tarefas
5. Forensic Expert realiza a coleta
6. Forensic Expert submete as evidências
7. Investigador registra as atividades
8. Investigadores e peritos consultam as evidências

Esse conjunto representa o menor fluxo capaz de demonstrar o propósito central do InvestiCore: organizar uma investigação, direcionar o trabalho aos responsáveis, armazenar evidências e permitir sua consulta de forma segura e rastreável.

As funcionalidades financeiras, análises avançadas, monitoramento operacional e mecanismos de segurança mais avançados serão desenvolvidos em versões posteriores, mantendo o escopo da primeira entrega concentrado nas funcionalidades essenciais.
