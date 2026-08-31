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

## Requisitos Priorizados