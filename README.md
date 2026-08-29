# Sistema de Controle de Investigação (Agência de Detetives)

## Ajustes no Diagrama de Casos de Uso (Issue #9)

### UC03 — Criar Dossiê (cenário alternativo reescrito)
- **Cenário alternativo: Dados obrigatórios ausentes**
  1. O sistema valida os campos obrigatórios do dossiê.
  2. O sistema identifica ausência ou inconsistência de dados mínimos.
  3. O sistema informa os campos pendentes e mantém os dados já preenchidos.
  4. O investigador corrige as informações e reenvia o cadastro.
  5. O fluxo principal é retomado a partir da validação.

### UC04 — Gerar Faturas (origem dos dados coletados)
- Antes da geração, o sistema coleta dados de:
  1. **Despesas registradas no caso** (UC07).
  2. **Horas/atividades lançadas no caso** (UC10).
  3. **Dados cadastrais do cliente e do caso** (UC de gestão/cadastro de casos).
- O sistema consolida essas fontes e então gera a fatura.

### UC05 — Consultar Dados OSINT (necessidade/posição)
- O UC05 é mantido como caso de uso específico, mas reposicionado como **suporte à análise investigativa**, sendo acionado durante a criação/atualização de dossiê, em vez de fluxo isolado sem contexto.

### UC06 — Alterar Status do Caso (incorporação)
- O UC06 passa a ser tratado como funcionalidade interna de um UC maior: **Gerenciar Casos**.
- No diagrama, a ação “Alterar Status do Caso” deve aparecer como parte desse UC agregador (ex.: <<include>>).

### UC07 — Registrar Despesas (passo de exibição de formulário)
- Inserir passo explícito no fluxo principal:
  1. Investigador seleciona “Registrar Despesa”.
  2. **Sistema exibe formulário de registro de despesa.**
  3. Investigador preenche dados da despesa.
  4. Sistema valida e registra.

### UC08 — Consultar Metadados (listar arquivos antes da seleção)
- Inserir passo explícito no fluxo principal:
  1. Investigador solicita consulta de metadados do caso.
  2. **Sistema lista os arquivos/evidências disponíveis.**
  3. Investigador seleciona o arquivo desejado.
  4. Sistema exibe os metadados correspondentes.

### UC10 — Registrar Atividades de Campo (divisão do passo 5)
- O antigo passo 5 é desdobrado em:
  5. Investigador informa local e horário da atividade.
  6. Investigador descreve ações executadas e resultados preliminares.
  7. Investigador anexa evidências/notas de campo e confirma o registro.

### UC11 — Consultar Vínculos (nível de negócio)
- Fluxo reescrito em nível de negócio, sem ação implícita:
  1. Investigador define os critérios de vínculo (pessoas, empresas, eventos, locais).
  2. Sistema processa as relações com base nos dados do caso.
  3. Sistema apresenta a rede de vínculos identificada.
  4. Investigador analisa os vínculos para apoiar decisões investigativas.

### UC12 — Consultar Evidências (detalhamento)
- Fluxo principal detalhado:
  1. Investigador acessa o caso desejado.
  2. Investigador solicita a consulta de evidências.
  3. Sistema apresenta filtros (tipo, período, origem, responsável).
  4. Investigador define filtros e confirma.
  5. Sistema lista evidências encontradas com resumo.
  6. Investigador seleciona uma evidência.
  7. Sistema exibe detalhes completos e histórico de custódia.