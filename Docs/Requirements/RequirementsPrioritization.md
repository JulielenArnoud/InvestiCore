# Requirements Prioritization (MoSCoW)

## MoSCoW Model:
- ***Must have*** (Deve ter):
    - Requisitos **obrigatórios e vitais** para o projeto. Se apenas um deles não for entregue, o projeto é considerado um fracasso ou não pode ser lançado
- ***Should have*** (Deveria ter):
    - Requisitos **importantes, mas não vitais**. São funcionalidades de alto valor, mas o projeto ainda funciona sem elas no curto prazo (há alternativas temporárias).
- ***Could have*** (Poderia ter):
    - Requisitos **desejáveis, mas não essenciais**. São melhorias ou mimos (nice-to-have) que só serão feitos se houver tempo e orçamento sobrando.
- ***Won't have*** (Não terá por enquanto):
    -  Requisitos que foram **descartados para a versão atual**. Eles ficam registrados para o futuro, ajudando a gerenciar o escopo e evitar distrações.

## MoSCoW Model for Non-Functional Requirements:
> Algumas adaptações foram nescessarias.

> **OBS**: Não é preciso colocar todos os RNFs de performance e segurança como "Must". Se tudo é Must, o MoSCoW perde o sentido. <br/> *Pergunta*: "Se entregarmos esse sistema com esse número X (em vez do Y sonhado), ele ainda resolve o problema do cliente?" Se a resposta for sim, é Should ou Could.

- ***Must Have*** (Obrigatório):
    - O sistema não funciona ou viola a lei/contrato se esse nível não for atingido.

Exemplo: "O tempo de resposta para transações financeiras deve ser inferior a 2 segundos" (limite legal ou contratual). "O sistema deve suportar 50 usuários simultâneos" (mínimo para a operação básica não colapsar). "Todos os dados do usuário devem ser criptografados em repouso" (exigência da LGPD/GDPR).

- ***Should Have*** (Importante, mas com ressalvas):
    - O ideal é atingir a meta, mas se houver um gargalo técnico no prazo, podemos entregar com um nível um pouco inferior e ajustar no próximo ciclo.

Exemplo: "A interface deve carregar em menos de 1 segundo" (se entregar em 1.5s, o usuário reclama, mas o negócio não para). "O sistema deve ter 99,9% de disponibilidade" (se cair para 99% por um mês, ainda é tolerável).

- ***Could Have*** (Desejável):
    - Impacta na experiência ou na eficiência, mas sua ausência na primeira entrega é quase imperceptível.

Exemplo: "Backup automático a cada 5 minutos" (versão inicial pode ter backup manual diário ou a cada 1 hora). "Relatórios devem ser gerados em tempo real" (pode ser gerado sob demanda com fila de processamento em lote).

- ***Won't Have*** (Agora não):
    - Explicitamente descartado para esta versão, mas documentado para o futuro.

Exemplo: "Suporte a 10.000 acessos simultâneos" (se a previsão de usuários para o lançamento é de 200). "Disponibilidade 99,999% (5 níveis)" (exige arquitetura multi-região que fica para a versão 2.0).

## Requisitos Não Funcionais Priorizados

| ID | Prioridade (MoSCoW) | Justificativa |
| :--- | :--- | :--- |
| **RNF-SEG-01** | S (Should) | MFA é altamente recomendado para segurança, mas na versão inicial, uma política de senha forte + RBAC + bloqueio por IP já permitem operação sem violar a lei imediatamente. |
| **RNF-SEG-02** | M (Must) | Sem RBAC/ABAC, usuários podem acessar dados de outros clientes, violando a LGPD e o isolamento obrigatório. O sistema **para de ser confiável** sem isso. |
| **RNF-SEG-03** | M (Must) | Exigência legal (LGPD) e contratual. Dados sensíveis não criptografados em trânsito/repouso violam a lei e quebram a cadeia de custódia. |
| **RNF-SEG-04** | M (Must) | O isolamento total por cliente (Zero Trust) é essencial para a LGPD e para impedir vazamento de evidências entre investigações. |
| **RNF-SEG-05** | S (Should) | WAF e Anti-Bot são defesas importantes, mas o sistema pode funcionar inicialmente em uma rede interna protegida sem eles, com ajustes no próximo ciclo. |
| **RNF-SEG-06** | C (Could) | Marca d'água e DLP automatizado melhoram a segurança, mas sua ausência na primeira entrega é imperceptível para a operação básica. |
| **RNF-SEG-07** | M (Must) | O princípio do menor privilégio (PAM) é obrigatório para evitar que usuários comuns executem ações críticas, violando a segurança do sistema. |
| **RNF-SEG-08** | S (Should) | A classificação e ofuscação de dados são importantes, mas a versão inicial pode restringir visibilidade via RBAC e evoluir essa camada depois. |
| **RNF-SEG-09** | C (Could) | Playbooks automatizados de resposta a incidentes são um "plus"; a equipe de segurança pode isolar ativos e bloquear IPs manualmente em V1. |
| **RNF-SEG-10** | W (Won't) | Consumo de Threat Intelligence e monitoramento da dark web são amadurecimentos de segurança avançados, totalmente dispensáveis para o lançamento. |
| **RNF-SEG-11** | S (Should) | Políticas de segurança em runtime (OPA) são ideais, mas o sistema pode ser lançado com hardening de imagem e rede básico, evoluindo depois. |
| **RNF-SEG-12** | M (Must) | SAST/DAST/IAST no pipeline são obrigatórios para garantir que vulnerabilidades críticas não cheguem à produção (DevSecOps mínimo). |
| **RNF-SEG-13** | S (Should) | Manter SBOM e varrer CVEs é muito importante, mas pode ser feito de forma periódica e manual/semi-automatizada na primeira versão. |
| **RNF-SEG-14** | M (Must) | Varredura de segredos e scanning de IaC no CI/CD são obrigatórios para evitar vazamento acidental de credenciais e exposição de infraestrutura. |
| **RNF-SEG-15** | W (Won't) | Framework SLSA e proveniência completa de artefatos são avançados; a assinatura básica de artefatos já é suficiente para V1, o resto fica para V2. |
| **RNF-PER-01** | S (Should) | 3 segundos é a meta ideal. Se entregarmos em 5s, o usuário reclama da experiência, mas a investigação e as funções críticas não param. |
| **RNF-PER-02** | M (Must) | O sistema **deve** exibir progresso e não travar durante extração forense. Sem isso, o perito perde o trabalho e a operação fica inviável. |
| **RNF-SCA-01** | M (Must) | Sem capacidade de armazenar grandes volumes de evidências, o sistema é inútil. Deve suportar a carga inicial prevista sem interrupções. |
| **RNF-SCA-02** | S (Should) | A escalabilidade horizontal do grafo é desejável para o futuro, mas a versão inicial pode rodar em um nó único com boa performance para o volume esperado. |
| **RNF-DISP-01** | M (Must) | Cluster e balanceamento são obrigatórios para evitar Ponto Único de Falha (SPOF). A queda de um nó não pode derrubar toda a investigação. |
| **RNF-DISP-02** | W (Won't) | Failover automático multi-região é caro e complexo. Para V1, um plano de restore manual com backups offsite já atende à continuidade. |
| **RNF-DISP-03** | S (Should) | O BCP com testes anuais é um processo organizacional. O plano deve ser documentado, mas os testes formais podem ser realizados no próximo ciclo. |
| **RNF-DISP-04** | W (Won't) | Engenharia do Caos é uma prática de resiliência extremamente avançada, totalmente desnecessária para a estabilidade da versão inicial. |
| **RNF-DISP-05** | M (Must) | Backups criptografados e armazenados offsite (airgap) são **obrigatórios** para recuperar evidências em caso de desastre físico ou cibernético. |
| **RNF-DISP-06** | S (Should) | 99,9% de uptime é a meta. Se cair para 99% por um mês, os peritos ainda conseguem trabalhar (com instabilidade), sendo tolerável. |
| **RNF-CON-01** | M (Must) | Operações *read-only* sobre arquivos originais são a base da cadeia de custódia. Modificá-los viola o processo legal e judicial. |
| **RNF-CON-02** | M (Must) | Transações atômicas são obrigatórias para evitar inconsistência em faturas, dossiês e registros de atividades (corrupção de dados). |
| **RNF-CON-03** | M (Must) | Impedir a dupla apropriação de horas é obrigatório para evitar fraudes financeiras e overcharging de clientes. |
| **RNF-CON-04** | M (Must) | Logs com assinatura hash (blockchain) são exigência judicial para garantir não-repúdio e integridade das ações do perito. |
| **RNF-CON-05** | S (Should) | Retomar extração interrompida é excelente, mas em V1 o sistema pode apenas notificar o erro e exigir reinício manual (não quebra a operação). |
| **RNF-MAN-01** | S (Should) | Arquitetura Hexagonal facilita a evolução, mas um design bem modularizado em camadas também funciona em V1, com refatoração planejada para depois. |
| **RNF-MAN-02** | M (Must) | Sem compatibilidade com Write-Blockers e gaiolas de Faraday, o sistema não consegue extrair provas de forma legalmente válida. É essencial. |
| **RNF-MAN-03** | S (Should) | Suporte total a *todos* os formatos é inviável. V1 deve focar nos mais comuns (JPEG, PDF, DOCX, MP4) e expandir o suporte nos próximos sprints. |
| **RNF-MAN-04** | M (Must) | Observabilidade (logs, métricas, tracing) é obrigatória em produção. Sem ela, a equipe de suporte fica "cega" para diagnosticar falhas. |
| **RNF-POR-01** | S (Should) | Contêineres garantem boa portabilidade, mas adaptadores específicos para cada nuvem podem ser abstraídos em V2 sem prejudicar o lançamento. |
| **RNF-POR-02** | S (Should) | Integração com legados é importante, mas pode ser feita via APIs simples em V1, com evolução para conectores mais robustos posteriormente. |
| **RNF-COM-01** | M (Must) | Se o sistema não funcionar nos navegadores e dispositivos principais (Chrome, Firefox, iOS, Android), os usuários não acessam. É o mínimo. |
| **RNF-COM-02** | S (Should) | Ter fallback para APIs externas é ideal, mas em V1 podemos tratar o erro como "serviço indisponível" e permitir entrada manual dos dados. |
| **RNF-USU-01** | S (Should) | Interface organizada é importante, mas pequenas imperfeições de UX na V1 são toleráveis e não impedem a execução das tarefas. |
| **RNF-USU-02** | M (Must) | A visualização em grafo interativo é o **coração** do Motor de Vínculos. Sem ela, a análise de inteligência fica inviável na prática. |
| **RNF-USU-03** | M (Must) | Feedback imediato e barras de progresso em operações longas são obrigatórios para evitar que o usuário pense que o sistema travou. |
| **RNF-USU-04** | S (Should) | WCAG é um diferencial de inclusão, mas para uma ferramenta forense interna (B2B), a ausência não quebra contrato nem lei (a menos que seja órgão público). |
| **RNF-LEG-01** | M (Must) | Violar a LGPD gera multas pesadas (até 2% do faturamento) e sanções. É absolutamente obrigatório estar em conformidade. |
| **RNF-LEG-02** | S (Should) | O RIPD é uma exigência documental; o sistema pode auxiliar na geração, mas a análise de risco pode ser feita fora do sistema em V1. |
| **RNF-LEG-03** | M (Should) | O sistema deve ter rastreabilidade para permitir a notificação em até 72h em caso de violação. É um prazo legal imperativo. |
| **RNF-LEG-04** | M (Must) | *Privacy by Design* é um princípio legal da LGPD; deve ser aplicado desde a concepção do sistema, não podendo ser postergado. |
| **RNF-LEG-05** | C (Could) | Pseudonimização em ambientes de não-produção é uma boa prática de segurança, mas sua ausência não impacta a operação do sistema em V1. |
| **RNF-LEG-06** | S (Should) | A portabilidade é um direito do titular, mas em V1 pode ser atendida via exportação manual de relatórios em CSV/PDF (não quebra a lei imediatamente). |
| **RNF-LEG-07** | M (Must) | A cadeia de custódia imutável é obrigatória para a admissibilidade das provas em juízo. Sem isso, o sistema perde seu propósito jurídico. |
| **RNF-LEG-08** | M (Must) | Cobrir OWASP Top 10 e MITRE ATT&CK é um requisito mínimo de segurança para evitar vulnerabilidades exploráveis que gerariam vazamentos. |
| **RNF-LEG-09** | M (Must) | Registro de data/hora imutável é obrigatório para auditoria, prestação de contas e comprovação temporal em processos judiciais. |
| **RNF-LEG-10** | M (Must) | A retenção controlada (ex: 5 anos) é obrigatória para cumprir políticas legais, contratuais e para futuras reaberturas de casos. |
