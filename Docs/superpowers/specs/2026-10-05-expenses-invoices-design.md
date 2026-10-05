# Despesas e faturamento — desenho

## Objetivo e escopo

Entregar um fluxo real e persistido para o Back-office registrar despesas de
casos, gerar faturas a partir das despesas ainda não faturadas e permitir que
o cliente autenticado consulte somente as faturas dos próprios casos. Este
recorte cobre UC07, UC04 e UC14, previstos no MVP. Não inclui as telas
adiadas de gerenciamento de casos, edição de relatórios, SOS, GPS ou análise
de vídeo.

As horas registradas no caso poderão ser exibidas como informação, mas não
serão incluídas no valor cobrado. O total da fatura será a soma das despesas
elegíveis no momento de sua emissão. O sistema não usará dados de demonstração
ou valores simulados.

## Arquitetura

O backend seguirá a arquitetura em camadas descrita em
`src/backend/README.md`:

- `domain`: regras de despesas e emissão de faturas.
- `application/ports`: contrato do repositório de faturamento e contrato de
  armazenamento de comprovantes.
- `application/use_cases`: registrar/listar despesas, preparar resumo de
  faturamento, emitir fatura e consultar faturas do cliente.
- `infrastructure/database`: modelos SQLAlchemy, migração e repositório
  transacional.
- `infrastructure/storage`: adaptador local seguro para comprovantes.
- `presentation/api/v1`: rotas e schemas HTTP; autenticação e autorização por
  perfil no servidor.
- `frontend/src/services`: chamadas autenticadas à API; páginas React para
  registro, emissão e consulta.

O domínio e os casos de uso não dependerão de FastAPI nem de SQLAlchemy. A
emissão será atômica: se a fatura ou a associação das despesas falhar, nenhuma
alteração parcial será mantida.

## Modelo e integridade

Uma despesa pertence diretamente a um caso. O vínculo com uma fatura é
opcional antes da emissão e passa a apontar para a fatura após a consolidação.
Cada despesa pode ser faturada uma única vez. Despesa e fatura usam `Decimal`
com precisão de centavos (`Numeric(12,2)`, não `float`); descrição, valor
positivo, data, tipo e caso são persistidos. Comprovante é opcional, com
metadados e checksum, e seu conteúdo é cifrado em repouso com AES-256-GCM
usando a chave de campo configurada.

Uma migração deve preservar dados existentes: preencher o caso das despesas
já associadas a faturas usando o caso da respectiva fatura e manter a
associação existente. A migração também permitirá despesas não faturadas,
adicionará metadados de comprovante, atualizará os tipos monetários sem perder
centavos e guardará a quantidade informativa de horas capturada na emissão. O
repositório de relatórios de diligência
deve obter o caso diretamente da despesa, em vez de exigir uma fatura; assim,
relatórios existentes continuam consultando suas despesas.

Ao emitir, o sistema seleciona as despesas ainda não faturadas do caso,
valida que haja ao menos uma e, dentro de uma única transação, cria a fatura,
calcula o total em centavos e associa os lançamentos. O preview mostra as
despesas e as horas do caso em campos separados. A quantidade de horas é
capturada na emissão e não altera o total.

## API e autorização

Todas as rotas ficam sob `/api/v1` e exigem JWT:

- `GET /cases`: casos selecionáveis para o Back-office.
- `GET /expenses?case_id=...`: despesas de um caso, indicando se estão
  faturadas.
- `POST /expenses`: registra uma despesa, com comprovante opcional.
- `GET /billing/cases/{case_id}/preview`: despesas não faturadas, total
  calculado e horas informativas.
- `POST /invoices`: emite uma fatura para o caso e associa as despesas
  elegíveis.
- `GET /invoices` e `GET /invoices/{invoice_id}`: lista e detalhe para o
  cliente autenticado, com status e despesas.
- `GET /expenses/{expense_id}/receipt`: obtém o comprovante após validar o
  perfil Back-office e o caso associado.

Somente `BACKOFFICE_ANALYST` pode listar casos para faturamento, registrar
despesas, ver seus lançamentos e emitir faturas. Somente `CLIENT` pode
consultar faturas. O cliente é identificado pelo JWT; a API não aceitará um
`client_id` fornecido pela interface. Toda consulta de fatura será filtrada
por `CaseModel.client_id == current_user.id`; IDs de fatura de outro cliente
retornam não encontrado, sem revelar sua existência.

Erros esperados incluem 401 sem sessão válida, 403 para perfil incorreto, 404
para caso/fatura/comprovante inexistente ou fora do escopo, 409 para conflito
de emissão concorrente e 422/400 para campos inválidos ou caso sem despesas
pendentes. Comprovantes aceitam PDF, JPEG e PNG até 25 MB; nome é sanitizado e
download é autorizado pelo mesmo escopo do caso.

## Telas e fluxo de usuário

1. **Registrar Despesas** (`/registrar-despesas`): selecionar caso, visualizar
   seus lançamentos, preencher descrição, valor, data e tipo, anexar
   opcionalmente um comprovante e salvar. Após sucesso, atualizar a lista sem
   reload manual.
2. **Gerar Faturas** (`/gerar-faturas`): selecionar caso, revisar despesas
   pendentes, total e horas informativas, confirmar emissão e receber feedback
   imediato. Atualizar o estado para que essas despesas não apareçam mais como
   pendentes.
3. **Consultar Faturas** (`/consultar-faturas`): exibir lista e detalhe das
   faturas do cliente autenticado, incluindo data, status, total e itens.
   Estados de carregamento, vazio e erro serão explícitos.

As telas reutilizarão `authFetch` e o padrão de sessão existente. Não haverá
fixtures de produção, fallback com dados falsos nem identificação de cliente
controlada pelo browser.

## Testes e critérios de aceite

Backend:

- casos de uso validam valor, caso e soma do total;
- migração preserva faturas/despesas existentes e deixa cadastrar despesas
  sem fatura;
- emissão associa cada despesa elegível uma única vez e faz rollback em falha;
- relatório de diligência continua recuperando despesas vinculadas;
- RBAC bloqueia perfis indevidos e clientes não acessam faturas alheias;
- upload/download de comprovante valida conteúdo e autorização.

Frontend:

- testes de serviços e telas cobrem sucesso, validação, vazio e erro da API;
- emissão e registro atualizam a tela sem recarga;
- consulta do cliente renderiza apenas os dados retornados pela API autenticada.

Aceite integrado: uma despesa registrada persiste no banco, entra no preview,
é incluída exatamente uma vez na fatura emitida, e essa fatura aparece para o
cliente dono do caso — nunca para outro cliente. O total exclui horas.

## Fora de escopo

- definir ou cobrar preço por hora;
- pagamento online, baixa de fatura ou alteração manual de valores;
- gerenciamento geral do ciclo de vida dos casos;
- outras rotas marcadas como adiadas no MVP;
- alteração do fluxo forense ou criação de dados fictícios.
