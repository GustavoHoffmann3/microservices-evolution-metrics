# TeaStore — Métricas de granularidade

## Objetivo

Verificar a viabilidade da extração automatizada de métricas de granularidade e tamanho em diferentes versões do projeto TeaStore.

## Escopo

- 19 releases e o commit HEAD, totalizando 20 versões.
- Commit HEAD: `34b37f7e7be433ce72d5f9455e66922a13116749`.
- Seis microsserviços, incluindo o Registry.
- Código Java de produção.
- Análise estática, sem necessidade de executar ou compilar o TeaStore.

## Ferramentas utilizadas

- Git
- Python
- CLOC 2.12
- JavaParser 3.26.3
- Java 21

## Resultados no HEAD

| Serviço | LOC | Classes | Entidades JPA | WSIC REST |
|---|---:|---:|---:|---:|
| Auth | 332 | 8 | 0 | 8 |
| Image | 2249 | 27 | 0 | 6 |
| Persistence | 2075 | 26 | 6 | 38 |
| Recommender | 875 | 16 | 0 | 5 |
| Registry | 211 | 5 | 0 | 3 |
| WebUI | 1065 | 18 | 0 | 1 |
| Total | 6807 | 100 | 6 | 61 |

## Resultados adicionais

- NMS: 6.
- NMS sem Registry: 5.
- NED com Registry: 0,47.
- NED sem Registry: 0,442105.
- OPN REST provisória: 10,166667.
- OPN REST provisória sem Registry: 11,6.

## Metodologia e limitações

A LOC considera somente as linhas de código Java de produção, excluindo comentários, linhas vazias, testes e módulos compartilhados.

A WSIC considera operações REST declaradas e herdadas, com peso unitário. Foram identificadas 25 operações herdadas no serviço Persistence. Os servlets não foram incluídos nessa contagem.

A contagem de classes considera classes Java nomeadas, excluindo interfaces, enums e classes anônimas.

A contagem de entidades considera classes anotadas com @Entity, não abrangendo necessariamente todas as entidades de negócio.

A NED foi calculada utilizando a proporção de classes pertencentes aos serviços com tamanho entre 5 e 20 classes, inclusive. Esse intervalo não representa uma regra universal de tamanho ideal.

A OPN foi parcialmente extraída. A média de operações REST foi calculada, porém não foi validado se todas as operações consideradas são destinadas à comunicação entre microsserviços.

## Conclusão

Das sete métricas de granularidade investigadas, seis foram extraídas no escopo adotado e uma foi parcialmente extraída.

## Referências

- https://pmc.ncbi.nlm.nih.gov/articles/PMC8444086/
- https://doi.org/10.1609/aaai.v35i1.16079
- https://github.com/AlDanial/cloc
- https://github.com/javaparser/javaparser
- https://github.com/DescartesResearch/TeaStore