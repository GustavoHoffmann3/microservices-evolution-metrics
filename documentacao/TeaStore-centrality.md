# Estudo piloto — TeaStore

## Procedimento

A análise estática identifica dependências por padrões específicos do TeaStore, com evidências e ocorrências para revisão manual. Cada serviço lógico é um nó e cada dependência direcionada é uma aresta. Chamadas repetidas entre dois serviços são consolidadas, e autoarestas são excluídas. O extrator não é uma análise semântica completa nem uma ferramenta genérica.

Os grafos `funcional` incluem dependências funcionais e de inicialização, excluindo Registry e infraestrutura; `completo` inclui ambos e a infraestrutura. Os nomes originais dos arquivos foram preservados para rastreabilidade.

## Dados e limitações

- 20 versões (19 releases + HEAD).
- 6 serviços no modelo completo; 5 no modelo sem Registry.
- 13 arestas no modelo completo até v1.2.1; 12 a partir de v1.3.0. A diferença detectada é uma referência de pré-inicialização Auth → Recommender.
- O estudo não comprova alteração no fluxo funcional de execução; as dependências classificadas como funcionais mantêm contagem de 7.
- A extração depende da cobertura das regras e ainda tem ocorrências de comunicação entre réplicas sinalizadas para revisão.
- Degree, In-Degree, Out-Degree, Betweenness e Closeness foram extraídas com NetworkX; Closeness nas duas direções.
- Eigenvector direcionada foi omitida pela regra conservadora do script, pois os grafos não são fortemente conexos. A variante não direcionada foi testada, mas excluída dos dados aceitos.
- CCP: 220 registros de FOM gerados pelo Tenetan 0.3.0; resultados experimentais, sem classificação em quartis e sem validação matemática. Os grafos verificados são DAGs com raio espectral zero; FOM muito elevado e oscilações motivaram a exclusão cautelosa. Não é prova de impossibilidade geral do método temporal.

## Evidências

- `resultados/TeaStore/centrality/evolucao_teastore/<versão>/arquitetura/`: serviços, dependências, evidências, revisão e metadados.
- `resultados/TeaStore/centrality/evolucao_teastore/<versão>/centrality/`: CSVs, GraphML, PNGs e metadados.
- `resultados/TeaStore/centrality/`: CSVs consolidados originais.
- `resultados/TeaStore/piloto/`: execuções preliminares preservadas.
- `resultados/TeaStore/experimental/centrality_complementar/`: arquivos experimentais, incluindo a repetição da CCP.

Os resultados de origem foram copiados sem alteração. Nesta reorganização apenas os caminhos dos scripts `centrality_complementar.py` e `validar_ccp.py` foram adaptados para a nova estrutura. Os ambientes foram preservados como listas de dependências, não como diretórios virtuais.
