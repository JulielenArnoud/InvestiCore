## UC12 – Consultar Evidências

| Campo | Valor |
|---|---|
| **Nome do Caso de Uso** | UC12 - Consultar Evidências |
| **Atores Principais** | Perito e Investigador |
| **Atores Secundários** | N/A |
| **Resumo** | Permite consultar, de forma controlada e auditada, os artefatos digitais, vídeos ou imagens forenses preservados no caso. |
| **Pré-condições** | Os dados originais apreendidos devem ter sido previamente ingeridos no sistema.<br>As permissões de acesso (RBAC) do caso não devem bloquear o ator requisitante. |
| **Pós-condições** | O acesso é registrado na trilha de auditoria (data/hora, usuário, IP).<br>O material é disponibilizado sem alteração do arquivo original. |

### Cenário Principal

| Ações do Ator | Ações do Sistema |
|---|---|
| 1. Seleciona a aba "Evidências" de um caso. | |
| | 2. Sistema verifica as permissões (RBAC) e exibe o catálogo de evidências vinculadas ao caso. |
| 3. Seleciona a evidência desejada no catálogo apresentado. | |
| 4. Comanda a visualização ou o download da evidência selecionada. | |
| | 5. Sistema registra o evento de acesso na trilha de auditoria (data/hora, usuário, IP). |
| | 6. Sistema exibe o preview ou disponibiliza o arquivo para download, sem alterar o material original. |

### Cenário de Erro - Bloqueio de Sigilo

| Ações do Ator | Ações do Sistema |
|---|---|
| 1. Um ator sem permissão tenta acessar uma evidência restrita à conta da chefia ou do perito responsável. | 2. Sistema bloqueia a requisição, exibe mensagem de acesso negado e registra a tentativa na trilha de auditoria. |

---