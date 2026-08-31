# Non-Functional Requirements

#### 1. Segurança e Conformidade (RNF-SEG)

*   **RNF-SEG-01 - Autenticação Obrigatória:** O sistema deve exigir autenticação para todos os atores (Cliente, Investigador, Perito, Chefe e Analista) antes de permitir qualquer acesso às funcionalidades, com exceção de canais de solicitação pública (quando aplicável).
*   **RNF-SEG-02 - Controle de Acesso Baseado em Perfil (RBAC):** O sistema deve restringir o acesso a funcionalidades e dados com base no perfil do usuário (ex: um Cliente não pode acessar funcionalidades de um Investigador). Acesso a evidências e dados de alto sigilo deve seguir regras rígidas de permissão.
*   **RNF-SEG-03 - Proteção de Dados Financeiros:** Todas as informações financeiras (valores de faturas, despesas) devem ser protegidas em trânsito e em repouso, utilizando criptografia forte (ex: AES-256).
*   **RNF-SEG-04 - Isolamento de Dados por Cliente:** O sistema deve garantir que um cliente visualize, consulte e acesse apenas seus próprios casos, faturas e dados, impedindo vazamento de informações entre entidades.
*   **RNF-SEG-05 - Trilha de Auditoria (Logs):** O sistema deve registrar em logs imutáveis todas as ações críticas, incluindo: visualização de evidências (timestamp, ID do usuário, IP), extração forense, aprovação de relatórios, alteração de status de caso e consultas a dados de alto sigilo. Os logs devem ser invioláveis e armazenados por um período legalmente exigido.
*   **RNF-SEG-06 - Ofuscação de Alto Sigilo:** O sistema deve ofuscar automaticamente informações e nomes de casos classificados como "Alto Sigilo", exigindo uma autorização especial (ex: da chefia) para visualização completa.

---

#### 2. Desempenho e Escalabilidade (RNF-DES)

*   **RNF-DES-01 - Tempo de Resposta de Consultas:** O sistema deve exibir resultados de consultas (como OSINT, Vínculos, Faturas e Metadados) em no máximo **3 segundos** para a grande maioria das operações.
*   **RNF-DES-02 - Processamento de Extração Forense:** A extração forense de dispositivos (bit-a-bit) deve ser otimizada para não impactar o desempenho geral do sistema, e o progresso deve ser exibido ao Perito.
*   **RNF-DES-03 - Disponibilidade do Cluster de Inteligência:** O banco de dados orientado a grafos e os serviços de busca (Motor de Vínculos) devem estar disponíveis com alta disponibilidade (ex: 99.9% de uptime) para não interromper as investigações.
*   **RNF-DES-04 - Escalabilidade de Armazenamento:** O sistema deve ser capaz de armazenar e gerenciar grandes volumes de arquivos (evidências, imagens, vídeos, relatórios) com capacidade de expansão de armazenamento sem interrupção do serviço.

---

#### 3. Confiabilidade e Integridade (RNF-CON)

*   **RNF-CON-01 - Preservação da Integridade de Arquivos:** A análise de metadados (UC08) e a consulta a evidências não devem modificar, sob nenhuma circunstância, o arquivo original. As operações devem ser realizadas em cópias ou utilizando métodos *read-only*.
*   **RNF-CON-02 - Consistência de Dados:** As transações (ex: registro de atividades de campo, criação de dossiê, geração de fatura) devem ser atômicas. Em caso de falha, o sistema deve reverter a operação e garantir que o banco de dados permaneça em estado consistente.
*   **RNF-CON-03 - Prevenção de Conflitos Temporais (Overbooking):** O sistema deve garantir a acurácia do registro de horas (UC10), impedindo a apropriação de horas em dois casos simultâneos para o mesmo investigador, conforme especificado, mantendo a integridade da bilhetagem.
*   **RNF-CON-04 - Resiliência a Interrupções:** Em caso de queda de rede ou falha no hardware durante uma extração forense, o sistema deve ser capaz de retomar ou notificar o estado da operação para evitar perda de dados.

---

#### 4. Usabilidade e Experiência do Usuário (RNF-USU)

*   **RNF-USU-01 - Interface Intuitiva:** As telas e formulários (ex: atribuir tarefa, registrar despesas, solicitar investigação) devem ser organizados e claros, com campos obrigatórios claramente sinalizados e mensagens de validação amigáveis.
*   **RNF-USU-02 - Visualização Gráfica de Dados:** Os resultados de consultas complexas (como vínculos entre entidades) devem ser apresentados visualmente em um grafo interativo para facilitar a análise cognitiva.
*   **RNF-USU-03 - Feedback ao Usuário:** O sistema deve fornecer feedback imediato para cada ação do usuário (ex: mensagem de sucesso, notificação de erro, alerta de sobrecarga). Operações longas (ex: extração forense) devem exibir indicadores de progresso.
*   **RNF-USU-04 - Acessibilidade:** As interfaces devem ser acessíveis, seguindo padrões como WCAG, para atender usuários com deficiência (ex: contraste adequado, navegação por teclado).

---

#### 5. Disponibilidade e Tolerância a Falhas (RNF-DISP)

*   **RNF-DISP-01 - Alta Disponibilidade:** O sistema deve ser projetado para evitar pontos únicos de falha. Os serviços críticos (busca, armazenamento de evidências) devem ter redundância para minimizar o tempo de inatividade.
*   **RNF-DISP-02 - Manutenção Programada:** Atualizações e manutenções do sistema devem ser realizadas em janelas de baixo impacto (ex: horários de menor movimento), com aviso prévio aos usuários.

---

#### 6. Conformidade Legal e Regulatória (RNF-LEG)

*   **RNF-LEG-01 - Conformidade com a LGPD:** Todo o tratamento de dados pessoais (CPFs, e-mails, imagens, dados de geolocalização) deve estar em conformidade com a Lei Geral de Proteção de Dados (LGPD), incluindo consentimento e finalidade clara.
*   **RNF-LEG-02 - Preservação de Provas Digitais:** O sistema deve garantir que as evidências digitais e os logs de auditoria sejam armazenados de forma a manter sua integridade jurídica e admissibilidade em processos judiciais (cadeia de custódia digital).
*   **RNF-LEG-03 - Registro de Data e Hora:** Todas as ações importantes (solicitações, submissões, aprovações) devem ser registradas com data e hora precisas e imutáveis, para fins de prestação de contas e análise temporal.

---

#### 7. Manutenibilidade e Portabilidade (RNF-MAN)

*   **RNF-MAN-01 - Integração com Dispositivos Forenses:** O sistema deve ser compatível com interfaces padrão da indústria (ex: Write-Blockers, gaiolas de Faraday) para a extração forense, permitindo a evolução do hardware sem reescrita completa do software.
*   **RNF-MAN-02 - Modularidade:** As funcionalidades (módulo forense, módulo administrativo, módulo de inteligência) devem ser implementadas de forma modular, facilitando a atualização independente de cada componente.
*   **RNF-MAN-03 - Suporte a Múltiplos Formatos:** O sistema deve ser capaz de processar e extrair metadados de uma gama variada de formatos de arquivo (imagens, vídeos, documentos, áudios). Em caso de formato não suportado, deve informar o usuário de forma clara.

---

#### 8. Capacidade de Armazenamento e Logs (RNF-CAP)

*   **RNF-CAP-01 - Retenção de Dados:** O sistema deve manter logs de auditoria e dados de casos arquivados por um período mínimo definido pela política da corporação (ex: 5 anos) para consultas futuras e cumprimento legal.
*   **RNF-CAP-02 - Gerenciamento de Evidências:** O sistema deve permitir a limpeza segura e o descarte de evidências após o término do processo legal, mantendo um registro indelével da destruição.