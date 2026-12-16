\# TeaStore — Consolidação das métricas



\## Objetivo



Organizar os resultados das extrações de métricas do TeaStore em tabelas consolidadas, facilitando análises estatísticas, visualização da evolução do sistema e futuras comparações com outros projetos de microsserviços.



A consolidação preserva os arquivos originais e não realiza uma nova extração das métricas.



\## Escopo



Foram consideradas 20 versões do TeaStore, desde a v1.0.0 até o commit 34b37f7e7be433ce72d5f9455e66922a13116749.



Os seis microsserviços analisados foram Auth, Image, Persistence, Recommender, Registry e WebUI.



O catálogo contém 42 métricas, distribuídas entre cinco categorias:



\- CK: 6 métricas.

\- Centralidade: 7 métricas.

\- Granularidade e tamanho: 7 métricas.

\- Evolução e histórico Git: 9 métricas.

\- Arquitetura e independência de dados: 13 métricas.



\## Ferramentas utilizadas



\- Python 3.10.11.

\- Bibliotecas nativas do Python.

\- Arquivos CSV e JSON produzidos nas extrações anteriores.



Não foram necessárias novas dependências externas.



\## Metodologia



O script consolidar\_metricas\_teastore.py recupera os resultados das extrações anteriores e realiza a integração dos dados utilizando chaves compatíveis com cada nível de análise.



São utilizadas informações de projeto, versão, commit, microsserviço, intervalo, classe e modelo arquitetural.



A consolidação preserva a ordem cronológica das versões e verifica a correspondência entre os commits registrados nas fontes.



As métricas calculadas em diferentes níveis de análise são armazenadas em tabelas separadas, evitando duplicações indevidas.



As métricas CK agregadas são recuperadas dos resultados originais. A idade média do código no nível do sistema é calculada considerando a quantidade de linhas físicas analisadas em cada serviço.



\## Modelos arquiteturais



Os resultados de centralidade dos modelos completo e funcional são mantidos em colunas distintas.



Nas tabelas principais, as métricas arquiteturais utilizam o modelo arquitetural, enquanto a classificação dos candidatos a God Service e Nano Service utiliza o modelo todos\_servicos.



Os modelos alternativos são preservados em arquivos complementares.



\## Arquivos consolidados



| Arquivo | Registros | Finalidade |

|---|---:|---|

| metricas\_por\_versao.csv | 20 | Métricas no nível do sistema. |

| metricas\_por\_servico.csv | 120 | Métricas de cada serviço por versão. |

| metricas\_por\_intervalo.csv | 19 | Evolução do sistema entre versões consecutivas. |

| metricas\_servico\_por\_intervalo.csv | 114 | Evolução individual dos serviços. |

| metricas\_por\_par\_servicos.csv | 285 | Change Coupling entre pares de serviços. |

| metricas\_por\_commit.csv | 71 | Alterações registradas nos commits analisados. |

| metricas\_por\_classe.csv | 2431 | Métricas CK individuais dos tipos Java extraídos. |

| arquitetura\_modelos\_por\_versao.csv | 80 | Resultados dos quatro modelos arquiteturais. |

| arquitetura\_modelos\_por\_servico.csv | 460 | Indicadores individuais dos modelos arquiteturais. |

| granularidade\_smells\_modelos.csv | 220 | Candidatos a problemas de granularidade. |

| evidencias\_qualitativas\_smells.csv | 4 | Evidências da revisão qualitativa. |

| dicionario\_metricas.csv | 42 | Definições, unidades, fontes e situação das métricas. |

| dicionario\_colunas.csv | 360 | Rastreabilidade das colunas consolidadas. |

| validacao\_consolidacao.csv | 90 | Verificações de consistência. |



Também é gerado o arquivo metadados\_consolidacao.json, contendo os commits analisados, hashes SHA-256 das fontes, parâmetros, limitações e quantidades de registros.



\## Validação



Foi realizado um piloto utilizando os dados reais das 20 versões do TeaStore.



As 90 verificações de consistência foram aprovadas, incluindo verificações de cobertura, correspondência dos commits, unicidade das chaves e consistência entre indicadores extraídos de diferentes fontes.



A execução definitiva apresentou as mesmas quantidades de registros do piloto.



Essas verificações demonstram a consistência interna da consolidação, mas não constituem uma validação externa das definições das métricas ou dos métodos de extração.



\## Resultados gerais



Entre a primeira e a última versão analisadas:



\- LOC passou de 6487 para 6807, representando crescimento de aproximadamente 4,93%.

\- O número de microsserviços permaneceu igual a seis.

\- A quantidade de classes passou de 99 para 100.

\- O total de operações REST passou de 59 para 61.

\- O WMC médio passou de aproximadamente 9,7677 para 9,84.

\- O Propagation Cost do modelo arquitetural passou de 38,89% para 36,11%.



\## Tratamento das limitações



Das 42 métricas catalogadas, 39 possuem extração testada no escopo definido, incluindo duas métricas de detecção de candidatos.



OPN permanece como indicador provisório.



CCP permanece catalogada, mas não possui valores consolidados devido às limitações de validação.



Eigenvector Centrality permanece sem valor nas condições dos grafos analisados.



God Service e Nano Service representam candidatos quantitativos, não problemas arquiteturais definitivamente confirmados.



Shared Database, Shared Persistence e Cross-Service Data Access foram classificadas como não identificadas dentro do escopo da análise estática.



Valores ausentes ou indefinidos são preservados e não são automaticamente substituídos por zero.



\## Reprodução



O script está disponível em:



`ferramentas/TeaStore/consolidacao/consolidar\_metricas\_teastore.py`



Para executar:



`python ferramentas/TeaStore/consolidacao/consolidar\_metricas\_teastore.py`



Os arquivos originais das extrações e o dicionário de métricas devem estar disponíveis na estrutura definida pelo repositório.



Os resultados são armazenados em:



`resultados/TeaStore/consolidado/`



Para gerar os resultados em outra pasta, utilizar o parâmetro --saida.



\## Conclusão



A consolidação organiza as métricas do TeaStore em diferentes níveis de análise, mantendo a rastreabilidade das fontes e as particularidades metodológicas das extrações.



Os arquivos resultantes poderão ser utilizados em análises exploratórias, estudos de evolução, investigações de correlação entre métricas e comparações com outros sistemas de microsserviços.

