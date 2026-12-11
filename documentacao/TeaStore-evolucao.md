# TeaStore — Métricas de evolução e histórico Git

## Objetivo

Analisar a evolução do sistema TeaStore por meio das alterações registradas no histórico Git e da comparação entre diferentes versões dos microsserviços.

## Projeto analisado

- Repositório: https://github.com/DescartesResearch/TeaStore
- Primeira versão: v1.0.0
- Último commit: `34b37f7e7be433ce72d5f9455e66922a13116749`
- Quantidade de versões: 20
- Quantidade de intervalos: 19
- Quantidade de microsserviços: 6

Os hashes das versões foram recuperados dos metadados da análise de centralidade, garantindo consistência entre as etapas da pesquisa.

## Ferramentas utilizadas

- Python 3.10.11
- PyDriller 2.12
- Git
- Git Blame
- CLOC 2.12 (resultados da análise de granularidade)

As dependências do ambiente estão registradas em `ambientes/requirements-evolucao.txt`.

## Escopo

A análise considera os arquivos Java de produção presentes em `src/main/java` dos serviços Auth, Image, Persistence, Recommender, Registry e WebUI.

Arquivos de testes, documentação, configurações e módulos compartilhados não fazem parte do escopo principal.

As métricas baseadas em alterações Git consideram commits sem merge entre versões consecutivas, a partir da v1.0.0. O histórico anterior à primeira versão é considerado pelo Git Blame para o cálculo de Code Age.

## Métricas extraídas

| Métrica | Procedimento |
|---|---|
| Code Churn | Soma das linhas adicionadas e removidas. |
| Change Frequency | Quantidade de commits por serviço dividida pela duração do intervalo em dias. |
| Change Coupling | Quantidade de commits que alteram dois serviços conjuntamente. Também foi calculado o índice de Jaccard. |
| Number of Commits | Quantidade de hashes distintos associados a cada serviço. |
| Number of Contributors | Quantidade de identidades distintas de autores por serviço. |
| Code Age | Idade média das linhas físicas dos arquivos Java em relação à data do commit da versão. |
| Change Set Size | Quantidade de arquivos Java de produção afetados por commit. |
| Cross-Service Changes | Proporção de commits no escopo que modificam dois ou mais serviços. |
| Service Growth Rate | Variação percentual da LOC entre versões consecutivas e crescimento acumulado. |

## Scripts

- `extrair_historico_teastore.py`: extrai sete métricas a partir do histórico Git utilizando PyDriller.
- `extrair_code_age_teastore.py`: calcula a idade das linhas utilizando Git Blame.
- `calcular_crescimento_teastore.py`: calcula o crescimento dos serviços utilizando os resultados de LOC.

Os scripts estão armazenados em `ferramentas/TeaStore/evolucao/`.

## Resultados

- 686 commits sem merge processados entre a v1.0.0 e o HEAD.
- 71 commits com alterações no escopo analisado.
- 287 registros de alterações de arquivos.
- 114 registros de histórico por serviço.
- 285 registros de Change Coupling.
- 120 registros de Code Age por serviço.
- 2.299 registros de Code Age por arquivo e versão.
- 114 registros de Service Growth Rate.
- Nenhuma idade negativa identificada.
- Nenhuma movimentação entre escopos sinalizada para revisão.
- Crescimento de 6.487 para 6.807 linhas de código, equivalente a aproximadamente 4,93%.

Os resultados estão armazenados em `resultados/TeaStore/evolucao/`.

## Validação

A ancestralidade dos commits foi confirmada nos 19 intervalos.

O extrator de histórico foi inicialmente testado no intervalo entre a v1.2.1 e a v1.3.0. Foram processados nove commits, dos quais cinco modificaram arquivos dentro do escopo.

O extrator de Code Age foi inicialmente testado no HEAD. Os resultados de contagem de arquivos e linhas físicas corresponderam aos resultados do CLOC, totalizando 115 arquivos e 13.156 linhas físicas.

Os resultados de Service Growth Rate corresponderam às contagens de LOC obtidas anteriormente.

## Limitações

- Code Churn considera linhas físicas, incluindo comentários, linhas vazias e mudanças de formatação.
- A exclusão de merges pode deixar de contabilizar alterações realizadas exclusivamente durante a resolução de conflitos.
- A contagem de contribuidores utiliza identidades Git. Uma pessoa com diferentes endereços de e-mail pode ser contabilizada mais de uma vez.
- A identificação de bots utiliza uma heurística.
- Os identificadores de autores são registrados utilizando SHA-256, o que não constitui anonimização completa.
- Change Coupling representa alterações conjuntas no histórico, não necessariamente dependências arquiteturais.
- Renomeações sem alterações de conteúdo são contabilizadas como alterações estruturais.
- Code Age utiliza a última alteração atribuída pelo Git Blame, podendo ser afetado por mudanças de formatação.
- Service Growth Rate utiliza somente LOC Java de produção.
- Valores com denominador zero são considerados indefinidos.

## Observações

O commit `6ecfd88ecd86f4634bc95541a9fa5e5cdaf742a4`, relacionado à adequação do serviço Image ao Checkstyle, apresentou Code Churn de 5.186 linhas no escopo analisado.

Esse resultado foi mantido, pois representa uma alteração real no histórico, mas deve ser interpretado considerando que mudanças de padronização podem gerar elevados valores de Churn sem mudanças funcionais proporcionais.