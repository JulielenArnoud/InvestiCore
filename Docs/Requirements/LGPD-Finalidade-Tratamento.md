# Finalidade do tratamento de dados pessoais (LGPD)

Referências: RNF-LEG-01 (conformidade com a LGPD) e RNF-LEG-04 (minimização de dados e privacidade por design).

## Solicitante (cliente)

| Item | Descrição |
|---|---|
| Dados tratados | Descrição do caso, nome (opcional), consentimento (`consent_given`) e data/hora do consentimento (`consent_at`) |
| Finalidade | Receber e analisar a solicitação de investigação e dar andamento ao caso |
| Base legal (LGPD, art. 7º) | Consentimento explícito, registrado no envio da solicitação |
| Minimização | O nome é opcional: o cliente pode enviar a solicitação sem se identificar. Não são coletados telefone nem endereço |
| Acesso | Back-Office Analyst e Head of Investigation |
| Regra do sistema | Sem consentimento registrado, a solicitação não é criada e nenhum dossiê pode ser aberto a partir dela |

## Entidade investigada

| Item | Descrição |
|---|---|
| Dados tratados | Nome, tipo, documento (opcional) e endereço (opcional) |
| Finalidade | Identificar a entidade no dossiê e evitar cadastro duplicado da mesma entidade |
| Base legal (LGPD, art. 7º) | A definir pelo grupo (por exemplo, legítimo interesse ou exercício regular de direitos) |
| Minimização | Documento e endereço só são informados quando necessários ao caso |
| Acesso | Equipe vinculada ao dossiê |

## Usuário do sistema (equipe)

| Item | Descrição |
|---|---|
| Dados tratados | Nome, e-mail e senha |
| Finalidade | Autenticar a pessoa usuária e aplicar o controle de acesso por perfil |
| Proteção | Nome gravado criptografado; senha armazenada com hash Argon2 (RNF-SEG-03) |
| Minimização | O telefone não é coletado |

## Retenção

Os dados são mantidos conforme a política de retenção definida em RNF-LEG-10.
