# Non-Functional Requirements

## Requisitos de Produto

### 1. Segurança (Security)
Requisitos relacionados à proteção de dados, autenticação, autorização, criptografia e defesa contra ameaças.

| ID | Requisito | Descrição Detalhada |
| :--- | :--- | :--- |
| **RNF-SEG-01** | Autenticação Multifator (MFA) | O sistema deve exigir autenticação com suporte a TOTP, SMS ou Biometria. Sessões devem ter tempo mínimo de vida e tokens de renovação. |
| **RNF-SEG-02** | Controle de Acesso RBAC e ABAC | O sistema deve combinar controle de acesso baseado em papéis (RBAC) e atributos (ABAC), incluindo verificações contextuais de IP, dispositivo e horário. |
| **RNF-SEG-03** | Criptografia de Dados em Repouso e Trânsito | Todos os dados sensíveis (financeiros e pessoais) devem ser criptografados com AES-256 em repouso e TLS/mTLS em trânsito. Senhas devem usar Argon2. |
| **RNF-SEG-04** | Isolamento de Dados e Microssegmentação | O sistema deve garantir isolamento total de dados por cliente e aplicar microssegmentação de rede (Zero Trust) para impedir movimentação lateral. |
| **RNF-SEG-05** | Proteção contra Ameaças (WAF, Anti-Bot, Rate Limiting) | Implementação de Web Application Firewall (WAF), filtro Anti-Bot (CAPTCHA), limitação de taxa (Rate Limiting) e bloqueio geográfico (GeoIP). |
| **RNF-SEG-06** | Prevenção contra Perda de Dados (DLP) | Aplicação de políticas de prevenção contra perda de dados, com rotulagem e marca d'água em documentos sensíveis. |
| **RNF-SEG-07** | Gerenciamento de Acesso Privilegiado (PAM) | Adesão ao princípio do menor privilégio, com gerenciamento de acesso privilegiado para funções críticas. |
| **RNF-SEG-08** | Ofuscação e Classificação de Dados | Classificação de dados em níveis (Público, Restrito, Sigiloso) e ofuscação automática de dados de "Alto Sigilo". |
| **RNF-SEG-09** | Resposta Automática a Incidentes | Execução de playbooks automatizados para isolamento de ativos, bloqueio de IP e notificação ao CERT em caso de incidente. |
| **RNF-SEG-10** | Inteligência de Ameaças (Threat Intelligence) | Consumo de feeds CTI externos, mapeamento de ataques ao MITRE ATT&CK e monitoramento da dark web. |
| **RNF-SEG-11** | Segurança em Contêineres e Runtime Policy | Políticas de segurança em tempo de execução para contêineres (OPA, Admission Controller). |
| **RNF-SEG-12** | Testes de Segurança Automatizados | Submissão do sistema a testes dinâmicos (DAST), estáticos (SAST) e interativos (IAST) de segurança. |
| **RNF-SEG-13** | SBOM e Varredura de Vulnerabilidades (CVE) | Manutenção de um Catálogo de Dependências (SBOM) e varredura contínua por vulnerabilidades CVE. |
| **RNF-SEG-14** | DevSecOps e Segurança em CI/CD | Pipeline de desenvolvimento com verificação de segredos, scanning de infraestrutura como código e assinatura de artefatos. |
| **RNF-SEG-15** | Verificação de Integridade e Proveniência (SLSA) | Assinatura de todos os artefatos e verificação da cadeia de proveniência (SLSA framework). |

---

### 2. Desempenho (Performance)
Requisitos relacionados à velocidade de resposta, capacidade de processamento e eficiência do sistema.

| ID | Requisito | Descrição Detalhada |
| :--- | :--- | :--- |
| **RNF-PER-01** | Tempo de Resposta de Consultas | O sistema deve exibir resultados de consultas (OSINT, Vínculos, Faturas, Metadados) em no máximo **3 segundos** para a maioria das operações. |
| **RNF-PER-02** | Processamento de Extração Forense | A extração forense de dispositivos (bit-a-bit) deve ser otimizada para não impactar o desempenho geral do sistema, com exibição de progresso ao Perito. |

---

### 3. Escalabilidade (Scalability)
Requisitos relacionados à capacidade do sistema de crescer e lidar com aumento de carga e dados.

| ID | Requisito | Descrição Detalhada |
| :--- | :--- | :--- |
| **RNF-SCA-01** | Escalabilidade de Armazenamento | O sistema deve ser capaz de armazenar e gerenciar grandes volumes de arquivos (evidências, imagens, vídeos, relatórios) com capacidade de expansão sem interrupção do serviço. |
| **RNF-SCA-02** | Escalabilidade do Cluster de Inteligência | O banco de dados orientado a grafos e os serviços de busca (Motor de Vínculos) devem ser escaláveis horizontalmente. |

---

### 4. Disponibilidade (Availability)
Requisitos relacionados ao tempo de atividade, recuperação de falhas e continuidade do serviço.

| ID | Requisito | Descrição Detalhada |
| :--- | :--- | :--- |
| **RNF-DISP-01** | Alta Disponibilidade com Clustering | O sistema deve ser clusterizado com balanceamento de carga e circuit breaker para evitar falhas em cascata. |
| **RNF-DISP-02** | Plano de Recuperação de Desastres (DRP) | O sistema deve ter failover automático para múltiplas regiões ou sites, com RTO/RPO definidos. |
| **RNF-DISP-03** | Plano de Continuidade de Negócios (BCP) | O sistema deve ter um plano de continuidade de negócios com testes anuais e RTO/RPO acordados. |
| **RNF-DISP-04** | Engenharia do Caos (Chaos Engineering) | Realização de testes de injeção de falhas (simulação de incêndio, falha de rede) para validar a resiliência. |
| **RNF-DISP-05** | Backup Seguro e Offsite | Backups criptografados, armazenados offsite (airgap) e testados regularmente. |
| **RNF-DISP-06** | Disponibilidade do Cluster de Inteligência | O banco de dados orientado a grafos deve estar disponível com alta disponibilidade (ex: 99.9% de uptime). |

---

### 5. Confiabilidade (Reliability)
Requisitos relacionados à consistência, integridade e precisão dos dados e operações.

| ID | Requisito | Descrição Detalhada |
| :--- | :--- | :--- |
| **RNF-CON-01** | Preservação da Integridade de Arquivos | Análise de metadados e consulta a evidências não devem modificar o arquivo original (operações *read-only*). |
| **RNF-CON-02** | Consistência de Dados (Atomicidade) | Transações (ex: registro de atividades, criação de dossiê, geração de fatura) devem ser atômicas. Em caso de falha, o sistema deve reverter a operação. |
| **RNF-CON-03** | Prevenção de Conflitos Temporais | O sistema deve impedir a apropriação de horas em dois casos simultâneos para o mesmo investigador. |
| **RNF-CON-04** | Trilha de Auditoria Imutável | Logs de todas as ações críticas devem ser registrados com assinatura hash (blockchain) para garantir integridade e não-repúdio. |
| **RNF-CON-05** | Resiliência a Interrupções | Em caso de queda de rede ou falha de hardware durante extração forense, o sistema deve ser capaz de retomar ou notificar o estado da operação. |

---

### 6. Manutenibilidade (Maintainability)
Requisitos relacionados à facilidade de manutenção, evolução e correção do sistema.

| ID | Requisito | Descrição Detalhada |
| :--- | :--- | :--- |
| **RNF-MAN-01** | Modularidade e Arquitetura Hexagonal | O sistema deve ser implementado de forma modular, com arquitetura hexagonal / ports and adapters, garantindo inversão de dependência (Domínio não depende da Infraestrutura). |
| **RNF-MAN-02** | Integração com Dispositivos Forenses | Compatibilidade com interfaces padrão da indústria (Write-Blockers, gaiolas de Faraday) para extração forense, permitindo evolução do hardware. |
| **RNF-MAN-03** | Suporte a Múltiplos Formatos de Arquivo | Capacidade de processar e extrair metadados de uma gama variada de formatos (imagens, vídeos, documentos, áudios). |
| **RNF-MAN-04** | Observabilidade e Rastreamento Distribuído | Implementação de rastreamento distribuído, health checks, agregação de logs e métricas (APM) para facilitar diagnóstico e manutenção. |

---

### 7. Portabilidade (Portability)
Requisitos relacionados à capacidade do sistema de ser executado em diferentes ambientes e plataformas.

| ID | Requisito | Descrição Detalhada |
| :--- | :--- | :--- |
| **RNF-POR-01** | Independência de Plataforma | O sistema deve ser executável em diferentes ambientes (on-premise, nuvem pública, híbrido) sem alterações significativas, utilizando contêineres e orquestração. |
| **RNF-POR-02** | Interoperabilidade com Sistemas Legados | O sistema deve ser capaz de se integrar com bancos de dados relacionais e grafos legados, bem como APIs externas (OSINT, Geolocalização). |

---

### 8. Compatibilidade (Compatibility)
Requisitos relacionados à capacidade do sistema de interagir com outros sistemas, dispositivos e versões.

| ID | Requisito | Descrição Detalhada |
| :--- | :--- | :--- |
| **RNF-COM-01** | Compatibilidade com Navegadores e Dispositivos | O sistema (Painel Web, Portal Cliente, App Mobile) deve ser compatível com as principais versões de navegadores e sistemas operacionais móveis (Android, iOS). |
| **RNF-COM-02** | Compatibilidade com APIs Externas | Integração com APIs externas (OSINT, Geolocalização) com tratamento de versionamento e fallback em caso de indisponibilidade. |

---

### 9. Usabilidade (Usability)
Requisitos relacionados à facilidade de uso, experiência do usuário e acessibilidade.

| ID | Requisito | Descrição Detalhada |
| :--- | :--- | :--- |
| **RNF-USU-01** | Interface Intuitiva e Organizada | Telas e formulários devem ser organizados, com campos obrigatórios claramente sinalizados e mensagens de validação amigáveis. |
| **RNF-USU-02** | Visualização Gráfica de Dados | Resultados de consultas complexas (vínculos entre entidades) devem ser apresentados visualmente em um grafo interativo. |
| **RNF-USU-03** | Feedback Imediato ao Usuário | O sistema deve fornecer feedback imediato para cada ação (mensagem de sucesso, notificação de erro, alerta de sobrecarga). Operações longas devem exibir indicadores de progresso. |
| **RNF-USU-04** | Acessibilidade (WCAG) | As interfaces devem seguir padrões de acessibilidade (WCAG), incluindo contraste adequado, navegação por teclado e suporte a leitores de tela. |

---

## Requisitos Externos

### 10. Conformidade Legal (Legal Compliance)
Requisitos relacionados à conformidade com leis, regulamentações e normas aplicáveis.

| ID | Requisito | Descrição Detalhada |
| :--- | :--- | :--- |
| **RNF-LEG-01** | Conformidade com a LGPD (Lei Geral de Proteção de Dados) | Todo tratamento de dados pessoais (CPFs, e-mails, imagens, geolocalização) deve estar em conformidade com a LGPD, incluindo consentimento, finalidade clara e direito ao esquecimento. |
| **RNF-LEG-02** | Relatório de Impacto (RIPD) | O sistema deve gerar Relatório de Impacto à Proteção de Dados e realizar análise de risco conforme exigido pela LGPD. |
| **RNF-LEG-03** | Notificação de Violação em 72h | O sistema deve notificar a ANPD e os titulares em até 72 horas em caso de violação de dados. |
| **RNF-LEG-04** | Minimização de Dados e Privacidade por Design | O sistema deve coletar apenas dados estritamente necessários e adotar privacidade desde a concepção (`privacy by design`). |
| **RNF-LEG-05** | Pseudonimização e Tokenização | Dados pessoais devem ser pseudonimizados ou tokenizados para reduzir riscos, especialmente em ambientes de não-produção. |
| **RNF-LEG-06** | Portabilidade de Dados | O sistema deve permitir a portabilidade dos dados do titular para outra organização, mediante solicitação. |
| **RNF-LEG-07** | Preservação de Provas Digitais (Cadeia de Custódia) | Evidências digitais e logs de auditoria devem ser armazenados de forma a manter sua integridade jurídica e admissibilidade em processos judiciais. |
| **RNF-LEG-08** | Conformidade com Normas de Segurança (OWASP Top 10, MITRE ATT&CK) | O sistema deve cobrir as principais ameaças mapeadas pelo OWASP Top 10 e pelo MITRE ATT&CK, conforme detalhado nos diagramas de arquitetura. |
| **RNF-LEG-09** | Registro de Data e Hora | Todas as ações importantes (solicitações, submissões, aprovações) devem ser registradas com data e hora precisas e imutáveis, para fins de prestação de contas e análise temporal. |
| **RNF-LEG-10** | Retenção Controlada de Dados | O sistema deve manter logs de auditoria e dados de casos arquivados por um período mínimo definido pela política da corporação (ex: 5 anos) para consultas futuras e cumprimento legal. |

---

## Resumo:
| Categoria | Total de Requisitos |
| :--- | :--- |
| **Segurança** | 15 |
| **Desempenho** | 2 |
| **Escalabilidade** | 2 |
| **Disponibilidade** | 6 |
| **Confiabilidade** | 5 |
| **Manutenibilidade** | 4 |
| **Portabilidade** | 2 |
| **Compatibilidade** | 2 |
| **Usabilidade** | 4 |
| **Conformidade Legal** | 10 |
| ***Total***| 52 |