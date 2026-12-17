# Microservices Evolution Metrics

Repositório de pesquisa para testar a viabilidade da extração de métricas de evolução de sistemas de microsserviços.

## Organização

- `ferramentas/TeaStore/centrality/`: scripts Python utilizados no estudo piloto.
- `resultados/TeaStore/centrality/`: resultados consolidados e grafos/evidências por versão (20 versões).
- `resultados/TeaStore/piloto/`: resultados preliminares, arquitetura de referência e logs.
- `resultados/TeaStore/experimental/`: testes complementares de Eigenvector não direcionada e CCP; **não utilizar como dados validados**.
- `ambientes/`: versões das bibliotecas registradas com pip freeze.
- `documentacao/`: metodologia, resultados, referências e informações de terceiros.
- `execucoes/`: saída local de novos testes (ignorada pelo Git).
- `projetos/`: opcional para clones locais de projetos (ignorada pelo Git).
- `ferramentas/TeaStore/granularidade/`: scripts de extração das métricas de granularidade e tamanho.
- `resultados/TeaStore/granularidade/`: resultados consolidados da análise de granularidade das 20 versões.
- `ferramentas/TeaStore/evolucao/`: scripts de extração das métricas de evolução e histórico Git.
- `resultados/TeaStore/evolucao/`: resultados consolidados das 20 versões e 19 intervalos.
- `ambientes/requirements-evolucao.txt`: dependências utilizadas na análise de evolução.
- `documentacao/TeaStore-evolucao.md`: metodologia, validação e limitações das métricas de evolução.
- `ferramentas/TeaStore/ck/`: script de extração
  automatizada das métricas CK.
- `resultados/TeaStore/ck/`: métricas CK individuais
  e agregadas das 20 versões do TeaStore.
- `ambientes/ck/`: configurações, dependências e
  patch de compatibilidade da ferramenta CK.
- `documentacao/TeaStore-ck.md`: metodologia,
  validação e limitações das métricas CK.
  - `documentacao/TeaStore-granularidade-smells.md`:
  metodologia, validacao e resultados da deteccao
  de candidatos a God Service e Nano Service.
  - `documentacao/TeaStore-independencia-dados.md`:
  metodologia, evidencias, validacao e resultados
  das metricas Shared Database, Shared Persistence
  e Cross-Service Data Access.

## Projeto estudado: TeaStore

Origem: https://github.com/DescartesResearch/TeaStore

Commit HEAD analisado: `34b37f7e7be433ce72d5f9455e66922a13116749`.
19 tags de release e um commit HEAD. Consulte os metadados de cada versão para os hashes exatos.

| Métrica | Estado do teste |
|---|---|
| Degree, In-Degree, Out-Degree, Betweenness, Closeness | Extraídas |
| Eigenvector direcionada | Desconsiderada pela metodologia |
| CCP | Executada; resultados não validados |

Veja [metodologia e limitações](documentacao/TeaStore-centrality.md).

## Reproduzir no Windows PowerShell

Execute os comandos a partir da raiz deste repositório. Mantenha o clone do TeaStore ao lado do repositório de pesquisa. Se não tiver o clone, use `git clone https://github.com/DescartesResearch/TeaStore.git ../TeaStore` (não execute se a pasta já existir).

Os arquivos `ambientes/requirements-*.txt` são os snapshots originais dos ambientes usados; a resolução de dependências pode depender da versão do Python e do sistema operacional.

```powershell
py -3.15 -m venv .venv-centrality
.\.venv-centrality\Scripts\python.exe -m pip install -r .\ambientes\requirements-centrality.txt
```

Para extrair novamente as dependências e métricas do commit fixado (não sobrescreve o conjunto de resultados original):

```powershell
$python = ".\.venv-centrality\Scripts\python.exe"
$commit = "34b37f7e7be433ce72d5f9455e66922a13116749"
$out = ".\execucoes\TeaStore\$commit"

& $python .\ferramentas\TeaStore\centrality\extrair_dependencias_teastore.py `
    --repo ..\TeaStore --versao $commit --saida "$out\arquitetura"

if ($LASTEXITCODE -ne 0) { throw "Falha na extracao" }

& $python .\ferramentas\TeaStore\centrality\centrality_teastore.py `
    --dependencias "$out\arquitetura\dependencias.csv" `
    --servicos "$out\arquitetura\servicos.txt" `
    --versao $commit --saida "$out\centrality"
```

As ferramentas trabalham com arquivos e histórico Git; não exigem compilação ou execução do TeaStore.

## Testes experimentais de CCP

O ambiente usado foi Python 3.10.11, Tenetan 0.3.0 e NumPy 2.1.3.

```powershell
py -3.10 -m venv .venv-ccp
.\.venv-ccp\Scripts\python.exe -m pip install -r .\ambientes\requirements-ccp.txt
.\.venv-ccp\Scripts\python.exe -m pip check
.\.venv-ccp\Scripts\python.exe .\ferramentas\TeaStore\centrality\validar_ccp.py
.\.venv-ccp\Scripts\python.exe .\ferramentas\TeaStore\centrality\centrality_complementar.py --metrica ccp
```

Os scripts complementares leem por padrão os grafos preservados e a nova execução experimental escreve em `execucoes/TeaStore/centrality_complementar/`. Aceitam `--base` e, no script complementar, `--saida` para caminhos alternativos. O algoritmo não foi alterado nesta reorganização.

## Escopo da pesquisa

A pesquisa tem como objetivo investigar a evolução de sistemas de microsserviços por meio da extração automatizada de métricas em diferentes versões dos projetos.

As métricas estão organizadas nas seguintes categorias:

- CK — código orientado a objetos.
- Centralidade.
- Granularidade e tamanho.
- Evolução e histórico Git.
- Arquitetura e independência de dados.

## Resultados consolidados — TeaStore

As métricas extraídas das 20 versões do TeaStore estão organizadas em `resultados/TeaStore/consolidado/`.

Os principais arquivos para análise são:

- `metricas_por_versao.csv`: evolução geral do sistema.
- `metricas_por_servico.csv`: métricas individuais dos microsserviços.
- `metricas_por_intervalo.csv`: alterações entre versões consecutivas.
- `metricas_servico_por_intervalo.csv`: evolução individual dos serviços.
- `metricas_por_par_servicos.csv`: Change Coupling.
- `metricas_por_commit.csv`: alterações por commit.
- `metricas_por_classe.csv`: métricas CK individuais.

O diretório também contém os resultados dos modelos arquiteturais alternativos, evidências qualitativas, dicionários e arquivos de validação.

A metodologia de consolidação está descrita em `documentacao/TeaStore-consolidacao.md`.

O script responsável pela consolidação está disponível em `ferramentas/TeaStore/consolidacao/`.

## Extração de métricas em novos projetos

O TeaStore é utilizado como projeto piloto e
referência metodológica para a análise de
outros sistemas baseados em microsserviços.

A documentação para novas extrações está
disponível nos seguintes arquivos:

- [Instruções para agentes](AGENTS.md)
- [Metodologia geral](documentacao/metodologia-geral.md)
- [Protocolo de extração](documentacao/protocolo-extracao.md)
- [Catálogo de métricas](catalogo/dicionario_metricas.csv)
- [Modelo de configuração](configuracoes/modelo_projeto.json)

Toda nova extração deve preservar os critérios
metodológicos estabelecidos no projeto piloto,
registrando eventuais adaptações e limitações.

Os resultados são organizados por projeto,
versão, microsserviço e categoria de métricas,
conforme o nível de análise aplicável.

## Referências

- TeaStore: https://github.com/DescartesResearch/TeaStore
- NetworkX: https://networkx.org/documentation/stable/
- CCP: https://link.springer.com/chapter/10.1007/978-3-032-02138-0_16
- Replicação CCP: https://github.com/M3SOulu/ECSA2025_CentralityChangeProneness
- Licença do TeaStore: [documentacao/terceiros](documentacao/terceiros/TeaStore.md).
