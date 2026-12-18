# TrainTicket · extração de dez versões e nove intervalos

Fonte exclusiva [FudanSELab/train-ticket](https://github.com/FudanSELab/train-ticket). Parecer revisto na [auditoria final](auditoria_final.md). Aguardando aprovação para publicação. A conclusão operacional não substitui validação científica. Os dados sem valor estão vazios nos CSVs e aparecem como traço nas tabelas abaixo.

## Estados e rastreabilidade

| Versão | SHA | Commit | Publicação UTC |
|---|---|---|---|
| 0.0.1 | a0209eff2070d8fed15bca3ec66fa24214f6f376 | 2019-05-20T14:41:48+08:00 | 2019-05-20T06:51:37Z |
| 0.0.2 | 228066f538152702f91afba99c5d14850d6faf17 | 2019-05-31T11:03:40+08:00 | 2019-05-31T03:04:03Z |
| 0.0.3 | 773747739a381c0718dbef44d83d6683ab1870fa | 2019-12-13T18:30:58+08:00 | 2019-12-13T11:25:07Z |
| 0.0.4 | 97fe13cc7423654a60250b200c8cea4296c4e073 | 2020-05-19T11:56:12+08:00 | 2020-05-19T04:07:28Z |
| 0.1.0 | d7e18261b023002ffbdcaa011ebae6ddadef72c6 | 2021-04-20T21:23:06+08:00 | — |
| v0.1.0 | 56b95d722806f608a212ab5dfc5005f2130d814d | 2021-05-05T23:48:04+08:00 | 2021-04-20T13:25:37Z |
| v0.2.0 | e5ae0c3a4fa951980f9fe5640d6e077ab1852af9 | 2021-08-05T19:45:22+08:00 | 2021-08-05T11:48:46Z |
| v0.2.1 | 350f62000e6658e0e543730580c599d8558253e7 | 2021-09-02T17:59:09+08:00 | — |
| v1.0.0 | fa8d9efb35b2ed5ec1d18f60510167767c8fb2bf | 2022-08-09T16:20:49+08:00 | 2022-08-09T09:11:41Z |
| HEAD | 313886e99befb94be6cd45f085c98e0019f59829 | 2022-11-01T16:21:39+08:00 | — |

A ancestralidade segue a ordem de configuração. A publicação de v0.1.0 antecede o commit ao qual a tag aponta. As durações usam o instante do commit. Não há deduplicação de estados por semelhança de conteúdo.

## Tamanho e granularidade

| Versão | Serviços | Java | LOC Java | LOC multi | JavaParser | CK | WSIC Java | JPA | Mongo | NED |
|---|---|---|---|---|---|---|---|---|---|---|
| 0.0.1 | 41 | 38 | 32432 | 32864 | 670 | 670 | 248 | 0 | 29 | 0.44029850746268656 |
| 0.0.2 | 40 | 37 | 25115 | 25545 | 387 | 387 | 241 | 0 | 26 | 0.8682170542635659 |
| 0.0.3 | 40 | 37 | 25283 | 25713 | 388 | 388 | 241 | 0 | 25 | 0.8788659793814433 |
| 0.0.4 | 40 | 37 | 20183 | 20613 | 388 | 388 | 241 | 0 | 25 | 0.8788659793814433 |
| 0.1.0 | 41 | 37 | 19787 | 20288 | 388 | 388 | 241 | 0 | 25 | 0.8788659793814433 |
| v0.1.0 | 41 | 37 | 19787 | 20288 | 388 | 388 | 241 | 0 | 25 | 0.8788659793814433 |
| v0.2.0 | 42 | 38 | 20630 | 21131 | 402 | 402 | 244 | 0 | 27 | 0.8631840796019901 |
| v0.2.1 | 42 | 38 | 20766 | 21267 | 403 | 402 | 246 | 0 | 27 | 0.8635235732009926 |
| v1.0.0 | 45 | 41 | 18203 | 18668 | 277 | 276 | 262 | 27 | 0 | 0.8772563176895307 |
| HEAD | 45 | 41 | 18203 | 18668 | 277 | 276 | 262 | 27 | 0 | 0.8772563176895307 |

As classes CK agregadas são do tipo class. Classes internas nomeadas participam da contagem de JavaParser. Os registros CK individuais retêm os demais tipos para auditoria. NED usa a fração de classes em serviços com 5 a 20 classes. WSIC usa mapeamentos REST e OPN é provisório. Conferir a soma e média de cada medida CK diretamente nas classes elegíveis, sem média das médias.

### Contexto de ts-common

| Versão | Arquivos Java | LOC | Classes |
|---|---|---|---|
| 0.0.1 | 0 | — | — |
| 0.0.2 | 8 | 224 | 8 |
| 0.0.3 | 7 | 230 | 7 |
| 0.0.4 | 7 | 232 | 7 |
| 0.1.0 | 7 | 233 | 7 |
| v0.1.0 | 7 | 233 | 7 |
| v0.2.0 | 7 | 233 | 7 |
| v0.2.1 | 7 | 233 | 7 |
| v1.0.0 | 52 | 1343 | 46 |
| HEAD | 52 | 1343 | 46 |

A biblioteca é contexto de análise e permanece fora das métricas dos serviços. A queda inicial de classes é distribuída também em serviços persistentes, com order e order-other passando de 39 para 13 classes cada. A movimentação de 34 arquivos para ts-common na reconstrução foi discutida no [estudo de reconstrução](relatorio_validacao.md#pilotos-e-decisões). Não se atribui a variação inteira a transferências.

## Modelo arquitetural e sensibilidade

| Versão | Arestas | Isolados | Ciclos | Maior SCC | PC % | Hub | Instáveis | God | God CK | Nano | Nano CK |
|---|---|---|---|---|---|---|---|---|---|---|---|
| 0.0.1 | 102 | 2 | 2 | 3 | 14.812611540749554 | 5 | 1 | 9 | 9 | 8 | 8 |
| 0.0.2 | 94 | 2 | 2 | 3 | 14.499999999999998 | 6 | 2 | 6 | 6 | 5 | 5 |
| 0.0.3 | 94 | 2 | 2 | 3 | 14.499999999999998 | 6 | 2 | 5 | 5 | 4 | 4 |
| 0.0.4 | 94 | 2 | 2 | 3 | 14.499999999999998 | 6 | 2 | 3 | 3 | 4 | 4 |
| 0.1.0 | 94 | 3 | 2 | 3 | 13.86079714455681 | 6 | 2 | 3 | 3 | 4 | 4 |
| v0.1.0 | 94 | 3 | 2 | 3 | 13.86079714455681 | 6 | 2 | 3 | 3 | 4 | 4 |
| v0.2.0 | 92 | 4 | 2 | 3 | 13.151927437641723 | 6 | 2 | 4 | 4 | 5 | 5 |
| v0.2.1 | 92 | 4 | 2 | 3 | 13.151927437641723 | 6 | 2 | 3 | 3 | 5 | 5 |
| v1.0.0 | 92 | 5 | 0 | 1 | 11.703703703703704 | 6 | 1 | 2 | 2 | 5 | 5 |
| HEAD | 92 | 5 | 0 | 1 | 11.703703703703704 | 6 | 1 | 2 | 2 | 5 | 5 |

Os modelos funcional, funcional normalizado, arquitetural e completo permanecem separados. As direções são cliente → fornecedor e, na mensageria, consumidor → produtor. O modelo assíncrono exige fila, produtor, invocação e listener. O combinado inclui chamadas e relações de eventos. O dashboard acrescenta apenas proxies explícitos ao grafo arquitetural. Roteamento está em roteamento.csv por versão e não cria arestas de negócio. Os cortes de quartis, entradas e classificações de God e Nano são experimentais. A variante harmonizada substitui somente a quantidade de classes pela população CK.

## Intervalos consecutivos

| De | Até | Recorte | Dias | Sem merge | Elegíveis | Autores | Churn | Arquivos/commit | Fração cruzada | Persistentes | Pares | Jaccard vazio |
|---|---|---|---|---|---|---|---|---|---|---|---|---|
| 0.0.1 | 0.0.2 | java | 10.84851851851852 | 34 | 28 | 2 | 37923 | 62.357142857142854 | 0.8214285714285714 | 35 | 595 | 0 |
| 0.0.1 | 0.0.2 | multilingue | 10.84851851851852 | 34 | 28 | 2 | 37933 | 62.392857142857146 | 0.8214285714285714 | 38 | 703 | 1 |
| 0.0.2 | 0.0.3 | java | 196.310625 | 84 | 33 | 3 | 8550 | 22.78787878787879 | 0.6363636363636364 | 37 | 666 | 0 |
| 0.0.2 | 0.0.3 | multilingue | 196.310625 | 84 | 33 | 3 | 8582 | 22.818181818181817 | 0.6363636363636364 | 40 | 780 | 1 |
| 0.0.3 | 0.0.4 | java | 157.7258564814815 | 33 | 13 | 1 | 8983 | 22.153846153846153 | 0.6923076923076923 | 37 | 666 | 0 |
| 0.0.3 | 0.0.4 | multilingue | 157.7258564814815 | 33 | 13 | 1 | 8983 | 22.153846153846153 | 0.6923076923076923 | 40 | 780 | 3 |
| 0.0.4 | 0.1.0 | java | 336.39368055555553 | 17 | 5 | 2 | 597 | 20.0 | 0.8 | 37 | 666 | 36 |
| 0.0.4 | 0.1.0 | multilingue | 336.39368055555553 | 17 | 6 | 2 | 716 | 17.166666666666668 | 0.6666666666666666 | 40 | 780 | 66 |
| 0.1.0 | v0.1.0 | java | 15.100671296296296 | 3 | 0 | 0 | 0 | — | — | 37 | 666 | 666 |
| 0.1.0 | v0.1.0 | multilingue | 15.100671296296296 | 3 | 0 | 0 | 0 | — | — | 41 | 820 | 820 |
| v0.1.0 | v0.2.0 | java | 91.83145833333333 | 2 | 1 | 1 | 1923 | 94.0 | 1.0 | 37 | 666 | 0 |
| v0.1.0 | v0.2.0 | multilingue | 91.83145833333333 | 2 | 1 | 1 | 1923 | 94.0 | 1.0 | 41 | 820 | 10 |
| v0.2.0 | v0.2.1 | java | 27.926238425925927 | 6 | 2 | 2 | 236 | 3.0 | 0.0 | 38 | 703 | 630 |
| v0.2.0 | v0.2.1 | multilingue | 27.926238425925927 | 6 | 2 | 2 | 236 | 3.0 | 0.0 | 42 | 861 | 780 |
| v0.2.1 | v1.0.0 | java | 340.931712962963 | 1 | 1 | 1 | 16343 | 416.0 | 1.0 | 36 | 630 | 0 |
| v0.2.1 | v1.0.0 | multilingue | 340.931712962963 | 1 | 1 | 1 | 16615 | 420.0 | 1.0 | 40 | 780 | 1 |
| v1.0.0 | HEAD | java | 84.00057870370371 | 3 | 1 | 1 | 28 | 9.0 | 1.0 | 41 | 820 | 496 |
| v1.0.0 | HEAD | multilingue | 84.00057870370371 | 3 | 1 | 1 | 28 | 9.0 | 1.0 | 45 | 990 | 630 |

| Até | Adicionados | Removidos |
|---|---|---|
| 0.0.2 | ts-auth-service, ts-user-service | ts-login-service, ts-register-service, ts-sso-service |
| 0.1.0 | ts-avatar-service | — |
| v0.2.0 | ts-delivery-service | — |
| v1.0.0 | ts-food-delivery-service, ts-gateway-service, ts-station-food-service, ts-train-food-service, ts-wait-order-service | ts-food-map-service, ts-ticketinfo-service |

Commits de produção são definidos por arquivos elegíveis, sem merges. Para serviços persistentes, frequência é a contagem dividida pelos dias e crescimento é a variação percentual relativa ao LOC inicial positivo. A população de pares é a combinação de dois serviços persistentes sem ordem. A união vazia impede dividir a interseção para Jaccard. No intervalo das duas tags 0.1.0 a idade avança apesar da ausência de mudanças elegíveis. Não se substituem ausências de serviço ou denominadores vazios por zeros.

## Situação das métricas

27 validadas, 6 aguardando validação, 5 parciais, 3 inconclusivas e 1 não aplicável. Cada métrica conta uma vez. A classificação é a comum aos recortes ou parcial se houver situações diferentes, com precedência de falhas. A situação validada refere-se às definições operacionais conferidas. Ver [status detalhado](../../resultados/TrainTicket/consolidado/status_detalhado.csv) para tentativas, impacto e alternativas.

| ID | Métrica | Síntese | Avaliações |
|---|---|---|---|
| 1 | WMC (Weighted Methods per Class) | Extraída, aguardando validação | 10 |
| 2 | DIT (Depth of Inheritance Tree) | Extraída, aguardando validação | 10 |
| 3 | NOC (Number of Children) | Extraída, aguardando validação | 10 |
| 4 | CBO (Coupling Between Objects) | Extraída, aguardando validação | 10 |
| 5 | RFC (Response for a Class) | Extraída, aguardando validação | 10 |
| 6 | LCOM (Lack of Cohesion in Methods) | Extraída, aguardando validação | 10 |
| 7 | Degree Centrality | Extraída e validada | 70 |
| 8 | In-Degree Centrality | Extraída e validada | 70 |
| 9 | Out-Degree Centrality | Extraída e validada | 70 |
| 10 | Betweenness Centrality | Extraída e validada | 70 |
| 11 | Closeness Centrality | Extraída e validada | 70 |
| 12 | Eigenvector Centrality | Não aplicável | 70 |
| 13 | Centrality Change Proneness (CCP) | Inconclusiva | 10 |
| 14 | LOC (Lines of Code) | Extraída e validada | 20 |
| 15 | NMS (Number of Microservices) | Extraída e validada | 10 |
| 16 | WSIC (Weighted Service Interface Count) | Extraída parcialmente | 20 |
| 17 | OPN (Operation Number) | Extraída parcialmente | 20 |
| 18 | NED (Non-Extreme Distribution) | Extraída e validada | 10 |
| 19 | Number of Classes | Extraída e validada | 10 |
| 20 | Number of Entities | Extraída e validada | 10 |
| 21 | Code Churn | Extraída e validada | 18 |
| 22 | Change Frequency | Extraída e validada | 18 |
| 23 | Change Coupling | Extraída e validada | 18 |
| 24 | Number of Commits | Extraída e validada | 18 |
| 25 | Number of Contributors | Extraída e validada | 18 |
| 26 | Code Age | Extraída e validada | 20 |
| 27 | Change Set Size | Extraída e validada | 18 |
| 28 | Cross-Service Changes | Extraída e validada | 18 |
| 29 | Service Growth Rate | Extraída e validada | 18 |
| 30 | Cyclic Dependency (contagem de ciclos) | Extraída e validada | 70 |
| 31 | Services in Cycles | Extraída e validada | 70 |
| 32 | Percentage of Services in Cycles | Extraída e validada | 70 |
| 33 | Non-trivial Strongly Connected Components | Extraída e validada | 70 |
| 34 | Largest Strongly Connected Component | Extraída e validada | 70 |
| 35 | God Service | Extraída parcialmente | 10 |
| 36 | Nano Service | Extraída parcialmente | 10 |
| 37 | Hub-Like Dependency | Extraída e validada | 70 |
| 38 | Shared Database | Inconclusiva | 10 |
| 39 | Unstable Dependency | Extraída e validada | 70 |
| 40 | Shared Persistence | Extraída parcialmente | 10 |
| 41 | Cross-Service Data Access | Inconclusiva | 10 |
| 42 | Propagation Cost | Extraída e validada | 70 |

## Arquivos consolidados

| CSV | Registros |
|---|---|
| amostras_chamadas.csv | 394 |
| amostras_conferidas.csv | 48 |
| amostras_idades.csv | 30 |
| arquitetura_modelos_por_servico.csv | 2929 |
| arquitetura_modelos_por_versao.csv | 70 |
| auditoria_git.csv | 18 |
| biblioteca.csv | 10 |
| centrality.csv | 2929 |
| cobertura.csv | 1364 |
| dicionario_colunas.csv | 585 |
| dicionario_metricas.csv | 42 |
| evidencias_qualitativas_smells.csv | 595 |
| granularidade_smells_modelos.csv | 762 |
| janelas_ccp.csv | 315 |
| metricas_por_classe.csv | 6072 |
| metricas_por_commit.csv | 169 |
| metricas_por_intervalo.csv | 18 |
| metricas_por_par_servicos.csv | 13392 |
| metricas_por_servico.csv | 1215 |
| metricas_por_versao.csv | 30 |
| metricas_servico_por_intervalo.csv | 729 |
| reconciliacao_pilotos.csv | 33 |
| status_detalhado.csv | 1364 |
| status_metricas.csv | 42 |
| tempos.csv | 168 |
| validacao_consolidacao.csv | 27 |
| versoes.csv | 10 |

O [manifesto SHA-256](../../resultados/TrainTicket/consolidado/sha256.json) cobre todos os arquivos da entrega, exceto o manifesto. [Metadados](../../resultados/TrainTicket/consolidado/metadados_consolidacao.json), [comandos](comandos.md), [validação](relatorio_validacao.md) e [limitações](limitacoes.md).

## Síntese para revisão final

A coleta integral e a publicação local terminaram em 18/12/2026. Os 27 CSVs consolidados contêm 33.360 linhas de dados, contando recortes, modelos e tabelas de auditoria. Não são observações independentes. Há 417 combinações de versão e serviço e 381 de versão e serviço Java. As 1.364 avaliações em status_detalhado.csv especificam o alcance dos 42 pareceres. [Resultados completos](../../resultados/TrainTicket/consolidado/).

### Mudanças que afetam a interpretação

- Na primeira transição, login, register e sso saem enquanto auth e user entram. Os nomes e movimentos observados não bastam para declarar equivalência de responsabilidades.
- Em 0.1.0 aparece avatar. Na transição seguinte ele passa a constar do Compose sem mudança de código elegível. Frequência e crescimento são zero com denominadores positivos. A média de arquivos por commit e a fração de mudanças entre serviços ficam vazias. As 666 uniões Java e 820 multilíngues estão vazias.
- Em v0.2.0 aparece delivery. A partir desse estado foram verificadas três dependências de mensageria por fotografia, de delivery para food e de notification para preserve e preserve-other. As filas food_delivery e email foram conferidas no código de cada commit.
- A reconstrução v0.2.1 → v1.0.0 está concentrada em um único commit sem merge. São 420 mudanças de arquivo elegíveis no recorte multilíngue e 416 em Java. O churn é 16.615 e 16.343 linhas, respectivamente. Os 780 pares multilíngues e 630 Java descrevem 40 e 36 serviços persistentes. Cinco serviços entram e dois saem. A atividade concentrada limita inferências de frequência, recorrência de coalterações e autoria. Não se excluiu esse commit.
- As 92 arestas arquiteturais antes e depois da reconstrução não representam a mesma topologia. Os dois ciclos desaparecem, a maior componente fortemente conexa passa de três nós a um e o custo de propagação cai de 13,1519% para 11,7037%. O número de documentos Mongo identificados passa de 27 para zero e o de entidades JPA de zero para 27. O modelo de dashboard passa a depender de um proxy de gateway.
- No último intervalo, um dos três commits sem merge altera nove arquivos elegíveis e gera churn de 28 linhas. LOC total permanece igual. A idade ponderada não precisa aumentar exatamente pela duração porque houve edições.

### Validação e limites científicos

O grafo de cada modelo e versão foi reavaliado. Nenhum dos 70 grafos tem conexão forte global, portanto Eigenvector permanece sem valor. Em CCP, a população varia em todos os modelos na série integral. Das 315 combinações de modelo e janela contígua com pelo menos dois estados, 311 foram barradas pela população ou por isolados. As quatro restantes são do modelo com dashboard, em 0.0.2 → 0.0.3, 0.0.3 → 0.0.4, 0.0.2 → 0.0.4 e 0.1.0 → v0.1.0. Duas execuções produziram diferença máxima zero na medida normalizada nessas janelas. A repetibilidade local não permite validar CCP na série. Nenhum índice foi consolidado como medida oficial.

Os perfis padrão sugerem destino comum de food e delivery em v0.2.0 e v0.2.1. Nas duas últimas fotografias há coincidência entre order, price, route, station-food e wait-order. Sem verificação de propriedade, perfil ativo e consultas em execução, Shared Database e Cross-Service Data Access permanecem inconclusivas. O resultado de Shared Persistence está limitado a padrões de ts-common. A biblioteca não tinha fontes elegíveis na primeira fotografia.

A análise Java considera o tipo class do CK e a contagem de classes nomeadas do JavaParser em populações próprias. Há uma classe interna em travel nas três últimas versões. Os números de candidatos God e Nano não mudam com a harmonização. As listas e indicadores estão em granularidade_smells_modelos.csv. Candidatos com grande coordenação de viagens ou com responsabilidades especializadas ainda exigem revisão humana. OPN não distingue de forma conclusiva consumo interno de consumo externo.

### Execução, adaptação e controles

Python 3.15.2, PyDriller 2.12, NetworkX 3.7, Git 2.54.0.windows.1, cloc 2.12, JDK 21.0.9, CK 0.7.0 e JavaParser 3.26.3. O ambiente de grafos usou Python 3.10.11, NetworkX 3.4.2, NumPy 2.1.3 e Tenetan 0.3.0. Os tempos de fotografia variaram de 343 a 550 segundos por processo, com execução concorrente. Ver tempos.csv para os registros por procedimento.

Em relação ao TeaStore, a série usa inventário por commit, populações variáveis, duas seleções de linguagem, perfis Mongo e JDBC, rotas Spring e triagem de outros frameworks, contexto ts-common e grafos complementares. Preservaram-se a agregação CK, os algoritmos de arquitetura e as classificações por quartis. Os aliases de data e commit das tabelas históricas respeitam o significado do TeaStore. Em metricas_por_commit, commit identifica o evento e commit_release identifica o estado final. O catálogo é uma cópia de referência e suas situações históricas não são pareceres do TrainTicket.

Todos os 54 testes distintos passaram, incluindo 46 controles e oito testes da entrega. A comparação com os três pilotos confirmou as dez tabelas de medidas por chaves naturais. Apenas a cobertura mudou. A primeira consulta de isolados procurou uma coluna disponível somente no resumo por modelo. A integração posterior conferiu os campos comuns e acrescentou isolados e situação de Eigenvector à tabela consolidada. Não restaram falhas técnicas de extração. O [relatório de validação](relatorio_validacao.md) descreve as contraprovas e a [lista de limitações](limitacoes.md) orienta a auditoria pendente.
