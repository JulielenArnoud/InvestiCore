# UC02: Aprovação e revisão de relatórios de diligência

## Contexto e prioridade

Esta entrega combina as issues de backend e frontend de RF02/UC02. RF02 está classificado como **Should Have — Adiado** em `Docs/Requirements/MVP.md`; portanto, esta implementação é trabalho extra e não deve ser apresentada como requisito obrigatório do MVP. A issue e a descrição do PR devem registrar explicitamente essa condição.

O sistema já possui `Task` e `FieldActivity`, mas nenhuma entidade de relatório. `FieldActivity` representa uma ocorrência com descrição, período e horas, e não comporta o documento submetido para avaliação. As evidências atuais são mantidas por um repositório em memória que aceita imagens, vídeos e documentos, mas não áudio. Despesas são persistidas e ligadas a faturas/casos, não a tarefas.

## Decisão de modelagem

Criar `DiligenceReport` como entidade própria ligada a uma única tarefa. Cada tarefa poderá ter um relatório atual, editável enquanto estiver em revisão e submetido novamente pelo investigador. O relatório terá texto, estado, datas de submissão e revisão, comentário atual e relações explícitas com anexos e despesas selecionadas para aquela diligência.

Os estados do relatório serão `awaiting_approval`, `needs_revision` e `approved`. A tarefa refletirá o fluxo: ao submeter, passa para `awaiting_approval`; ao devolver, volta para `in_progress`; ao aprovar, passa para `completed`. Atualizações do relatório e da tarefa serão feitas na mesma transação.

Cada decisão de revisão será preservada como evento com responsável e data/hora, sem substituir os comentários anteriores. Downloads de anexos também geram eventos auditáveis com usuário e data/hora. A ação sobre um relatório que já não exista responderá `404`; uma ação concorrente ou estado que já mudou responderá `409`.

## Anexos e despesas

O relatório aceita anexos reais `image/jpeg`, `image/png`, `audio/mpeg`, `audio/wav`, `audio/ogg`, `application/pdf` e `application/vnd.openxmlformats-officedocument.wordprocessingml.document`, limitados a 25 MB por arquivo. Metadados e checksum ficam persistidos com o relatório; o conteúdo binário é tratado por uma porta de armazenamento e um adaptador local, sem colocar conteúdo de arquivo diretamente na camada de domínio. Os anexos serão imutáveis após o envio. Downloads passam por autorização e geram acesso auditável.

No envio, o investigador poderá vincular despesas existentes ao relatório. O backend valida que cada despesa pertence ao mesmo caso da tarefa. O detalhe do relatório apresenta somente as despesas vinculadas, evitando inferir que todas as despesas de uma fatura são daquela diligência.

## API e autorização

Adicionar rotas sob `/api/v1`:

- `POST /tasks/{task_id}/reports`: investigador responsável submete o relatório e seus anexos/despesas; tarefa deve estar em andamento ou em revisão.
- `GET /reports/{report_id}`: Head of Investigation consulta os detalhes; o investigador responsável consulta somente quando o relatório está em revisão.
- `PUT /reports/{report_id}`: investigador responsável atualiza relatório devolvido e o reenvia para aprovação.
- `GET /reports/pending`: lista pendências; somente Head of Investigation.
- `POST /reports/{report_id}/approve`: aprova, registra evento e conclui a tarefa; somente Head of Investigation.
- `POST /reports/{report_id}/request-revision`: exige comentário não vazio, registra evento e devolve a tarefa para andamento; somente Head of Investigation.
- `GET /reports/{report_id}/attachments/{attachment_id}`: baixa um anexo com autorização do Head of Investigation ou do investigador responsável durante a revisão.

Identidade e papel vêm da sessão autenticada. Nenhuma rota de relatório aceitará `investigator_id` ou papel do usuário fornecido pelo cliente como fonte de autorização. O comentário de revisão deve conter pelo menos um caractere não branco.

## Interface

Substituir o placeholder de `/aprovar-relatorios` por uma tela protegida para Head of Investigation. A tela lista relatórios aguardando aprovação, abre detalhe com texto, anexos e despesas e oferece aprovar ou solicitar revisão. A revisão exige comentário antes da confirmação.

Após aprovação ou devolução, a interface mostra feedback e remove o relatório da lista sem recarregar a página. Se o backend responder `404` porque o relatório deixou de existir, a tela informa isso e retorna à lista; `409` informa que o estado mudou e atualiza a listagem. Estados de carregamento, erro e lista vazia serão explícitos.

Não haverá dados de relatório simulados para preencher a tela. O endpoint de submissão permite que o fluxo seja exercitado com dados reais.

## Arquitetura e persistência

Manter a Arquitetura em Camadas existente:

- domínio: entidade, estados e regras de transição;
- aplicação: casos de uso para submeter, editar/re-enviar, listar, consultar, aprovar e devolver;
- portas: repositório de relatórios e armazenamento de anexos;
- infraestrutura: modelos/repositórios SQLAlchemy e adaptador local de arquivos;
- apresentação: schemas, dependências de autenticação/autorização e rotas FastAPI;
- frontend: cliente HTTP autenticado, rota protegida, tela de pendências e painel de detalhe.

Os novos modelos precisam ser importados antes da criação das tabelas, conforme o padrão atual do projeto. Não será incluída migração de banco enquanto o repositório não tiver um fluxo de migrações estabelecido; a compatibilidade do banco local existente será verificada durante a implementação.

## Verificação

Testes de aplicação/domínio devem cobrir submissão, autorização do investigador responsável, listagem apenas pendente, aprovação e conclusão da tarefa, devolução com comentário obrigatório e reabertura da tarefa, reenvio após revisão, transação/estado concorrente e relatório removido (`404`). Testes da API devem validar RBAC, contratos e downloads autorizados. O frontend deve ser validado com build e testes dos fluxos de revisão, atualização da lista e exceção `404`, sem fixtures de produção ou mocks apresentados como dados reais.

## Fora de escopo

- Tornar RF02 parte do MVP ou alterar sua prioridade no documento de requisitos.
- Implementar o fluxo de edição do Backoffice Analyst descrito em UC21.
- Aprovação automática, notificações externas e assinatura digital.
- Alterar ou sobrescrever arquivos originais depois de submetidos.
