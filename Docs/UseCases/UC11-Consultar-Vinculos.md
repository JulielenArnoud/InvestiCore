## UC11 – Consultar vínculos

|  |  |
|---|---|
| **Nome do Caso de Uso** | UC11 - Consultar vínculos |
| **Ator Principal** | Investigador |
| **Atores Secundários** | N/A |
| **Resumo** | Permite pesquisar, na base de dados da plataforma, ligações entre os investigados de um dossiê e outros processos já registrados. |
| **Pré-condições** | A entidade pesquisada deve estar previamente cadastrada no sistema. |
| **Pós-condições** | Um diagrama com os vínculos encontrados é exibido ao investigador.<br>A consulta realizada é registrada em log. |

### Cenário Principal

| Ações do Ator | Ações do Sistema |
|---|---|
| 1. Posicionado no cadastro da entidade, aciona a opção "Consultar Vínculos". | |
| | 2. O sistema utiliza os dados de identificação já cadastrados da entidade selecionada para pesquisar coincidências em todos os dossiês e processos registrados. |
| | 3. Sistema identifica coincidências com dossiês antigos. |
| | 4. Sistema constrói e exibe, em formato gráfico, um diagrama relacionando a entidade às demais investigações. |

### Cenário Alternativo - Incidência em Informação de Alto Sigilo

| Ações do Ator | Ações do Sistema |
|---|---|
| 1. Investigador consulta os vínculos de uma entidade que possui registros associados a um processo de alto sigilo. | 2. Sistema exibe a conexão no diagrama, porém oculta os dados e o nome do caso, exigindo liberação da chefia para leitura. |

---