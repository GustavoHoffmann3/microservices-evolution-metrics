\# TeaStore — God Service e Nano Service



\## Objetivo



Identificar possíveis problemas de granularidade na arquitetura do TeaStore, relacionados à concentração excessiva de responsabilidades e à decomposição excessiva dos microsserviços.



\## Ferramentas utilizadas



\- Python 3.10.11.

\- Biblioteca nativa statistics.

\- Resultados das métricas de granularidade.

\- Resultados das métricas CK.

\- Resultados das métricas arquiteturais baseadas em grafos.

\- Git para análise histórica e revisão do código-fonte.



Não foram necessárias novas bibliotecas externas.



\## Escopo



Foram analisadas 20 versões do TeaStore, desde a v1.0.0 até o commit 34b37f7e7be433ce72d5f9455e66922a13116749.



Foram considerados os serviços Auth, Image, Persistence, Recommender, Registry e WebUI.



\## Indicadores utilizados



\- Lines of Code (LOC).

\- Number of Classes.

\- WSIC REST.

\- WMC total.

\- WMC médio.

\- LCOM médio.

\- Grau total do grafo arquitetural.



Os dados foram recuperados dos arquivos CSV produzidos nas extrações anteriores.



\## Metodologia



Foi utilizada uma heurística experimental baseada nos quartis das métricas dos serviços de cada versão.



Os quartis foram calculados utilizando o método inclusive da função statistics.quantiles.



Também foram calculados os limites inferiores e superiores de Tukey, utilizando 1,5 vezes o intervalo interquartil.



Esses limites são utilizados como evidências complementares e não como condições obrigatórias de classificação.



\### God Service



Um serviço é classificado como candidato quando:



\- LOC é superior ao terceiro quartil.

\- Number of Classes é superior ao terceiro quartil.

\- Pelo menos dois dos seguintes indicadores são superiores aos respectivos terceiros quartis: WMC médio, LCOM médio, WSIC REST e grau total.



\### Nano Service



Um serviço é classificado como candidato quando:



\- LOC é inferior ao primeiro quartil.

\- Number of Classes é inferior ao primeiro quartil.

\- Pelo menos um dos indicadores WMC total e WSIC REST é inferior ao respectivo primeiro quartil.



As comparações são estritas. Valores iguais aos quartis não atendem aos critérios.



Os critérios são uma proposta experimental da pesquisa, não uma definição universal desses problemas arquiteturais.



\## Modelos de análise



Foram utilizados dois modelos:



\- todos\_servicos: considera os seis serviços do TeaStore.

\- sem\_registry: exclui o Registry para avaliar a sensibilidade dos critérios à composição da amostra.



O primeiro modelo foi adotado como referência principal.



\## Validação



Foram realizadas verificações de consistência entre as fontes de dados, incluindo:



\- Cobertura das versões e dos serviços.

\- Correspondência dos commits.

\- Quantidade de classes.

\- Consistência entre WMC total e WMC médio.

\- Soma das operações REST declaradas e herdadas.

\- Consistência dos graus de entrada, saída e total.



Também foram executados testes controlados para verificar os quartis, as condições de classificação e os valores exatamente iguais aos limites.



O piloto automatizado no HEAD reproduziu os resultados do piloto manual.



Todas as 20 versões passaram pelas verificações de consistência, sem divergências.



\## Resultados



Foram gerados:



\- 220 registros individuais de serviços e modelos.

\- 280 registros de limites estatísticos.

\- 40 registros consolidados por versão e modelo.

\- 38 registros de candidatos a God Service.

\- 60 registros de candidatos a Nano Service.

\- 20 registros de validação.



\### God Service



No modelo principal, o Persistence foi classificado como candidato nas 20 versões.



O Image foi classificado como candidato em 18 versões, desde a v1.0.0 até a v1.4.1.



Nenhum serviço foi classificado como candidato a God Service no modelo sem Registry.



\### Nano Service



O Auth e o Registry foram classificados como candidatos nas 20 versões do modelo principal.



O Auth também foi classificado nas 20 versões do modelo sem Registry.



Os registros representam classificações por serviço, versão e modelo, e não problemas arquiteturais distintos.



\## Revisão qualitativa



\### Persistence



Apresenta concentração de entidades, repositórios e operações REST de diferentes áreas do sistema.



Possui 38 operações REST, sendo 13 declaradas e 25 herdadas.



Apesar dos indicadores elevados, a concentração pode estar relacionada à responsabilidade de persistência de dados.



Classificação qualitativa: inconclusiva.



\### Image



Apresenta tamanho relativamente elevado e diversas classes relacionadas ao processamento de imagens, cache e armazenamento.



Na v1.4.2, deixou de ser classificado como candidato a God Service devido ao aumento do terceiro quartil de WMC médio.



O WMC médio individual permaneceu em 10,0741, enquanto o terceiro quartil passou de 9,9931 para 10,3935.



Não foram identificadas alterações no código Java de produção do Image entre a v1.4.1 e a v1.4.2.



A mudança de classificação foi consequência dos limites estatísticos relativos, e não de uma alteração direta no código de produção do serviço.



Classificação qualitativa: inconclusiva.



\### Auth



Apresenta tamanho reduzido, porém possui funcionalidades relacionadas à segurança, sessões, carrinho de compras e realização de pedidos.



Essas responsabilidades constituem evidências contrárias à hipótese de decomposição excessiva.



Classificação qualitativa: inconclusiva.



\### Registry



Possui poucas classes e operações REST, mas desempenha uma responsabilidade específica de infraestrutura relacionada ao registro e à descoberta dos serviços.



Seu tamanho reduzido não caracteriza necessariamente um problema arquitetural.



Classificação qualitativa: inconclusiva.



\## Arquivos gerados



Os resultados estão armazenados em resultados/TeaStore/arquitetura/.



\- candidatos\_granularidade.csv

\- god\_service.csv

\- nano\_service.csv

\- limiares\_granularidade.csv

\- resumo\_granularidade\_smells.csv

\- validacao\_granularidade\_smells.csv

\- metadados\_granularidade\_smells.json

\- evidencias\_granularidade\_smells.csv



O arquivo de evidências qualitativas foi elaborado separadamente da extração automatizada.



\## Reprodução



Executar os testes:



`python ferramentas/TeaStore/arquitetura/extrair\_granularidade\_smells\_teastore.py --testes`



Executar a extração completa:



`python ferramentas/TeaStore/arquitetura/extrair\_granularidade\_smells\_teastore.py --saida resultados/TeaStore/arquitetura`



Os resultados das extrações anteriores de granularidade, CK e arquitetura devem estar disponíveis.



\## Limitações



\- A quantidade reduzida de serviços influencia os quartis.

\- Os resultados são sensíveis à inclusão ou exclusão de serviços de infraestrutura.

\- A classificação de um serviço pode mudar mesmo sem alterações em seu código-fonte.

\- WSIC considera somente as operações REST extraídas.

\- LCOM médio representa a coesão no nível de classes, não diretamente a coesão funcional do microsserviço.

\- A revisão qualitativa foi realizada em versões específicas e não foi extrapolada automaticamente para todo o histórico.

\- A metodologia identifica candidatos e não confirma automaticamente a existência de God Service ou Nano Service.

