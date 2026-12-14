# TeaStore — Métricas de Arquitetura Baseadas em Grafos

## Objetivo

Analisar a evolução das dependências arquiteturais entre os microsserviços do TeaStore, identificando dependências circulares, componentes fortemente conectados, possíveis problemas de arquitetura e o potencial estrutural de propagação de mudanças.

## Ferramentas utilizadas

- Python 3.10.11.
- NetworkX 3.4.2.
- Grafos e dependências extraídos anteriormente na análise de centralidade.

As dependências do ambiente estão registradas em `ambientes/requirements-arquitetura.txt`.

## Escopo

Foram analisadas 20 versões do TeaStore, desde a v1.0.0 até o commit `34b37f7e7be433ce72d5f9455e66922a13116749`.

Os microsserviços considerados são Auth, Image, Persistence, Recommender, Registry e WebUI.

As dependências são representadas por grafos direcionados, em que uma aresta A → B indica que A depende de B.

## Modelos de grafos

| Modelo | Serviços | Dependências |
|---|---:|---|
| Funcional | 5 | Funcionais, excluindo Registry. |
| Funcional normalizado | 6 | Funcionais, mantendo Registry isolado. |
| Arquitetural | 6 | Funcionais e de inicialização. |
| Completo | 6 | Funcionais, de inicialização e infraestrutura. |

O modelo arquitetural foi adotado como referência principal. Os demais modelos permitem avaliar a influência da infraestrutura, da inicialização e da quantidade de nós.

## Métricas extraídas

### Cyclic Dependency

Quantidade de ciclos simples direcionados identificados por meio da função `networkx.simple_cycles`.

### Services in Cycles

Quantidade de microsserviços distintos envolvidos em pelo menos um ciclo.

### Percentage of Services in Cycles

Quantidade de serviços envolvidos em ciclos dividida pela quantidade de nós do grafo, multiplicada por 100.

### Non-trivial Strongly Connected Components

Quantidade de componentes fortemente conectados com dois ou mais serviços.

### Largest Strongly Connected Component

Quantidade de serviços presentes no maior componente fortemente conectado. Também é preservado o tamanho do maior componente não trivial.

### Hub-Like Dependency

Identificação de serviços candidatos ao problema arquitetural por meio de três condições simultâneas:

- Grau de entrada superior à mediana dos graus de entrada.
- Grau de saída superior à mediana dos graus de saída.
- Diferença absoluta entre os graus inferior a 25% da soma dos dois graus.

O critério é uma heurística adaptada ao nível de microsserviços.

### Unstable Dependency

A instabilidade estrutural é calculada dividindo o grau de saída pela soma dos graus de entrada e saída.

Uma dependência A → B é considerada uma violação quando a instabilidade de A é inferior à instabilidade de B.

Também são identificados serviços candidatos ao problema arquitetural quando mais de 30% das suas dependências de saída apresentam violações.

A instabilidade de serviços isolados é registrada como indefinida.

### Propagation Cost

Percentual de pares alcançáveis no fechamento transitivo do grafo, incluindo a diagonal principal.

O cálculo considera dependências diretas e indiretas e divide a quantidade de pares alcançáveis pela quantidade total de pares possíveis.

## Procedimento de extração

O script `ferramentas/TeaStore/arquitetura/extrair_arquitetura_grafos_teastore.py` recupera os arquivos de dependências e metadados das análises anteriores de centralidade.

Para cada versão, são construídos os quatro modelos de grafos e calculadas as métricas.

Os resultados são armazenados em arquivos CSV e os parâmetros metodológicos são registrados em JSON.

## Compatibilidade com as métricas de centralidade

O grafo funcional utilizado anteriormente na análise de centralidade inclui dependências funcionais e de inicialização, excluindo as dependências de infraestrutura e o Registry.

O modelo funcional da análise de arquitetura considera exclusivamente dependências funcionais.

Essa diferença foi identificada durante a validação das seis primeiras versões, nas quais existia uma dependência de inicialização entre Auth e Recommender.

Para preservar a consistência das análises anteriores, foi utilizada uma representação funcional legada exclusivamente para comparação com os arquivos GraphML históricos.

Os dados e resultados anteriores de centralidade não foram alterados.

## Validação

Foram executados seis testes controlados:

1. Grafo acíclico.
2. Grafo cíclico.
3. Ciclo com dependência externa.
4. Serviços isolados.
5. Grafo contendo Hub-Like Dependency.
6. Grafo contendo Unstable Dependency.

Todos os testes foram aprovados.

Também foram realizadas 40 comparações com os grafos GraphML históricos, utilizando a representação funcional legada e o modelo completo.

As verificações internas comparam os serviços em ciclos com os componentes fortemente conectados não triviais, além de verificar a alcançabilidade pelo fechamento transitivo.

Os pilotos realizados na v1.0.0 e no HEAD foram concluídos com sucesso.

Na extração completa, os 80 registros de validação foram aprovados.

## Resultados

- 20 versões analisadas.
- 80 grafos processados.
- 460 registros por serviço e modelo.
- 460 componentes fortemente conectados unitários.
- Nenhum ciclo identificado.
- Nenhum candidato a Hub-Like Dependency identificado.
- Nenhuma dependência instável identificada.
- 40 comparações com grafos históricos aprovadas.
- Nenhuma divergência de validação.

### Evolução do Propagation Cost

| Modelo | v1.0.0 até v1.2.1 | v1.3.0 até HEAD |
|---|---:|---:|
| Funcional | 48,00% | 48,00% |
| Funcional normalizado | 36,11% | 36,11% |
| Arquitetural | 38,89% | 36,11% |
| Completo | 52,78% | 50,00% |

A redução observada nos modelos arquitetural e completo está relacionada à remoção da dependência de inicialização Auth → Recommender.

## Arquivos gerados

Os resultados estão armazenados em `resultados/TeaStore/arquitetura/`.

- `arquitetura_por_versao.csv`: métricas agregadas por versão e modelo.
- `arquitetura_por_servico.csv`: indicadores individuais dos serviços.
- `ciclos_teastore.csv`: evidências de dependências circulares.
- `componentes_scc.csv`: componentes fortemente conectados.
- `hub_like_dependency.csv`: candidatos ao problema arquitetural.
- `unstable_dependency.csv`: dependências que violam o princípio de dependências estáveis.
- `propagation_cost.csv`: dados de alcançabilidade e custo de propagação.
- `validacao_arquitetura.csv`: verificações de consistência.
- `metadados_arquitetura.json`: parâmetros e informações metodológicas.

## Reprodução

Instalar as dependências registradas em `ambientes/requirements-arquitetura.txt`.

Executar os testes:

`python ferramentas/TeaStore/arquitetura/extrair_arquitetura_grafos_teastore.py --testes`

Executar a extração completa:

`python ferramentas/TeaStore/arquitetura/extrair_arquitetura_grafos_teastore.py --saida resultados/TeaStore/arquitetura`

Os arquivos de dependências e os grafos produzidos na análise de centralidade devem estar disponíveis.

## Limitações

- Os resultados dependem da cobertura e precisão das dependências extraídas estaticamente.
- A equivalência dos grafos históricos verifica a consistência entre as representações, não a completude das dependências reais.
- Os critérios de Hub-Like Dependency e Unstable Dependency são heurísticas adaptadas ao nível de microsserviços.
- A quantidade reduzida de serviços pode influenciar a classificação baseada nas medianas.
- Propagation Cost representa o potencial estrutural de propagação, não a ocorrência real de propagação de mudanças.
- Os valores de Propagation Cost de grafos com diferentes quantidades de nós não são diretamente comparáveis sem considerar o denominador.
- A ausência de ocorrências não comprova a ausência de todos os problemas arquiteturais do sistema.

## Referências

- NetworkX. https://networkx.org/documentation/stable/
- Arcan. https://docs.arcan.tech/
- MacCormack, Rusnak e Baldwin (2006). Exploring the Structure of Complex Software Designs: An Empirical Study of Open Source and Proprietary Code. https://doi.org/10.1287/mnsc.1060.0552