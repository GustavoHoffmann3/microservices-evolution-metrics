# Auditoria de encerramento do TrainTicket

## Parecer

A extração pode ser encerrada no escopo operacional aprovado, com ressalvas para publicação. Das 25 métricas que aguardavam validação, 19 passaram na verificação dirigida e seis permanecem nessa situação. Outras três passaram de parciais a validadas ao separar o procedimento do denominador. Nenhuma medida foi recalculada para substituir a série oficial.

| ID | Métrica | Antes | Depois | Recortes |
|---|---|---|---|---|
| 1 | WMC (Weighted Methods per Class) | Extraída, aguardando validação | Extraída, aguardando validação | 10 |
| 2 | DIT (Depth of Inheritance Tree) | Extraída, aguardando validação | Extraída, aguardando validação | 10 |
| 3 | NOC (Number of Children) | Extraída, aguardando validação | Extraída, aguardando validação | 10 |
| 4 | CBO (Coupling Between Objects) | Extraída, aguardando validação | Extraída, aguardando validação | 10 |
| 5 | RFC (Response for a Class) | Extraída, aguardando validação | Extraída, aguardando validação | 10 |
| 6 | LCOM (Lack of Cohesion in Methods) | Extraída, aguardando validação | Extraída, aguardando validação | 10 |
| 7 | Degree Centrality | Extraída, aguardando validação | Extraída e validada | 70 |
| 8 | In-Degree Centrality | Extraída, aguardando validação | Extraída e validada | 70 |
| 9 | Out-Degree Centrality | Extraída, aguardando validação | Extraída e validada | 70 |
| 10 | Betweenness Centrality | Extraída, aguardando validação | Extraída e validada | 70 |
| 11 | Closeness Centrality | Extraída, aguardando validação | Extraída e validada | 70 |
| 12 | Eigenvector Centrality | Não aplicável | Não aplicável | 70 |
| 13 | Centrality Change Proneness (CCP) | Inconclusiva | Inconclusiva | 10 |
| 14 | LOC (Lines of Code) | Extraída, aguardando validação | Extraída e validada | 20 |
| 15 | NMS (Number of Microservices) | Extraída, aguardando validação | Extraída e validada | 10 |
| 16 | WSIC (Weighted Service Interface Count) | Extraída parcialmente | Extraída parcialmente | 20 |
| 17 | OPN (Operation Number) | Extraída parcialmente | Extraída parcialmente | 20 |
| 18 | NED (Non-Extreme Distribution) | Extraída, aguardando validação | Extraída e validada | 10 |
| 19 | Number of Classes | Extraída, aguardando validação | Extraída e validada | 10 |
| 20 | Number of Entities | Extraída, aguardando validação | Extraída e validada | 10 |
| 21 | Code Churn | Extraída e validada | Extraída e validada | 18 |
| 22 | Change Frequency | Extraída e validada | Extraída e validada | 18 |
| 23 | Change Coupling | Extraída parcialmente | Extraída e validada | 18 |
| 24 | Number of Commits | Extraída e validada | Extraída e validada | 18 |
| 25 | Number of Contributors | Extraída e validada | Extraída e validada | 18 |
| 26 | Code Age | Extraída, aguardando validação | Extraída e validada | 20 |
| 27 | Change Set Size | Extraída parcialmente | Extraída e validada | 18 |
| 28 | Cross-Service Changes | Extraída parcialmente | Extraída e validada | 18 |
| 29 | Service Growth Rate | Extraída e validada | Extraída e validada | 18 |
| 30 | Cyclic Dependency (contagem de ciclos) | Extraída, aguardando validação | Extraída e validada | 70 |
| 31 | Services in Cycles | Extraída, aguardando validação | Extraída e validada | 70 |
| 32 | Percentage of Services in Cycles | Extraída, aguardando validação | Extraída e validada | 70 |
| 33 | Non-trivial Strongly Connected Components | Extraída, aguardando validação | Extraída e validada | 70 |
| 34 | Largest Strongly Connected Component | Extraída, aguardando validação | Extraída e validada | 70 |
| 35 | God Service | Extraída parcialmente | Extraída parcialmente | 10 |
| 36 | Nano Service | Extraída parcialmente | Extraída parcialmente | 10 |
| 37 | Hub-Like Dependency | Extraída, aguardando validação | Extraída e validada | 70 |
| 38 | Shared Database | Inconclusiva | Inconclusiva | 10 |
| 39 | Unstable Dependency | Extraída, aguardando validação | Extraída e validada | 70 |
| 40 | Shared Persistence | Extraída parcialmente | Extraída parcialmente | 10 |
| 41 | Cross-Service Data Access | Inconclusiva | Inconclusiva | 10 |
| 42 | Propagation Cost | Extraída, aguardando validação | Extraída e validada | 70 |

## Como ler a classificação

A unidade do parecer detalhado é métrica, versão final e escopo, com início e fim nas métricas de intervalo e modelo explícito nos grafos. A cobertura identifica elegíveis, analisados e ausentes. A disponibilidade descreve o valor. Uma única situação comum prevalece na síntese. Combinações heterogêneas são parciais e falha técnica teria prioridade. Não se somam as populações Java e multilíngue. Os controles se aplicam aos dados destes dez commits.

- **Validada** significa que o procedimento foi verificado no recorte indicado. Em grafos essa conclusão é condicional ao conjunto de arestas documentado.
- **Aguardando validação** significa que há valores, mas a conferência independente de sua interpretação ainda é insuficiente.
- **Parcial** delimita subpopulações, aproximações ou evidências incompletas. **Inconclusiva** indica que a hipótese não pôde ser decidida. **Não aplicável** indica que falta um requisito do método.
- **Indefinido** é um caso matemático registrado em disponibilidade. **Dado indisponível** significa que faltam elementos para uma medida confiável. **Falha de extração** exige erro técnico. Nenhum desses estados foi transformado em zero.

Consultar [antes](auditoria/anterior/status_metricas.csv), [depois](../../resultados/TrainTicket/consolidado/status_metricas.csv) e [1.364 pareceres](../../resultados/TrainTicket/consolidado/status_detalhado.csv). O [catálogo](../../catalogo/dicionario_metricas.csv) permanece a referência de definições e unidades. As colunas históricas desse catálogo descrevem a pesquisa anterior.

## Evidência por métrica

### CK, IDs 1 a 6

Nos [dez estados](auditoria/java.csv), as 5.017 ocorrências de arquivo Java elegível tiveram representação em CK. Há 3.965 classes ordinárias, 1.052 anônimas, 627 interfaces, 425 enums e três classes internas. Para cada medida foram conferidas soma, média, mediana, mínimo, máximo e desvio populacional em 381 serviços-versão Java e dez totais, 14.076 verificações. Cada classe recebe peso igual no total. A [reamostragem](auditoria/reamostragem.csv) reproduziu 229 registros individuais de order e travel em cinco estados pelo caminho, classe e tipo.

1. WMC usa a complexidade acumulada pelo visitante WMC. A verificação não reconstruiu o peso de cada método.
2. DIT depende da cadeia de ancestrais reconhecida pelo JDT. A resolução de classes externas não foi validada por compilação.
3. NOC depende dos filhos reconhecidos no contexto de análise. A soma foi zero em cada estado. A busca dirigida de declarações simples com pai de mesmo nome de arquivo no mesmo serviço em 0.0.1, 0.0.2, v0.2.1, v1.0.0 e HEAD não encontrou contradição. Não resolve hierarquias completas.
4. CBO conta tipos distintos no conjunto de acoplamento do CK. Não houve resolução independente de todas as ligações.
5. RFC usa invocações distintas segundo o identificador do CK. Não se presumiu equivalência com contagem de operações públicas.
6. LCOM usa a diferença truncada em zero entre pares de métodos sem e com campos em comum. LCOM* permanece separado. Não houve recálculo dos pares por AST independente.

Os testes controlados de agregação e tipos, os três pilotos e a repetição dirigida sustentam a reprodução instrumental. Não atestam sozinhos a interpretação interna das seis métricas. As classes internas de travel em v0.2.1, v1.0.0 e HEAD participam da população nomeada do JavaParser.

### Centralidades e arquitetura, IDs 7 a 13, 30 a 42

[Contraprova dos 70 grafos](auditoria/grafos.csv). A partir dos nós e arestas, sem usar os algoritmos de centralidade do extrator, foram refeitos os cálculos em 2.929 nós-modelo-versão. A tolerância absoluta de 1e-8 acompanha o arredondamento. Os testes de grafos controlados incluem isolados e direção. Os pilotos cobrem roteamento, mensageria e revisão das chamadas indiretas. As 394 referências amostradas complementam a revisão sem garantir detecção de todas as chamadas.

- 7, 8 e 9 usam, respectivamente, soma dos graus, entradas e saídas divididas por n−1. Em grafo dirigido o grau total normalizado pode ultrapassar um.
- 10 usa a fração dos caminhos mínimos dirigidos que atravessam o nó, dividida por (n−1)(n−2). Foram contados caminhos de igual distância por busca em largura.
- 11 usa k² dividido por (n−1) vezes a soma de distâncias, com k outros nós alcançáveis. Conferidas entrada e saída separadamente, preservando zero para nós sem alcance.
- 12 não atende ao requisito de conexão forte em nenhum grafo. Não houve falha de convergência. 13 permanece inconclusiva nos dez estados. Das 315 janelas-modelo, 311 não passam pela população ou isolados. Nas quatro restantes a diferença máxima entre duas execuções foi zero. [Diagnóstico de CCP](../../resultados/TrainTicket/consolidado/janelas_ccp.csv) registra a elegibilidade e estabilidade, sem incorporar índices à série oficial.
- 30 conta ciclos simples dirigidos, eliminando rotações pelo menor nó. 31 conta a união dos nós cíclicos e 32 divide por n e multiplica por 100. 33 conta conjuntos de alcance mútuo com mais de um nó. 34 usa o maior tamanho inclusive em grafos sem ciclos.
- 35 e 36 conservam as funções de quartis e classificação do TeaStore, os indicadores altos e baixos e a variante de sensibilidade CK. Os 762 registros das duas populações documentam triagem experimental. Os candidatos exigem revisão de responsabilidade e autonomia.
- 37 exige graus de entrada e saída acima das medianas e quatro vezes a diferença absoluta menor que a soma. 39 verifica saída dividida pelo grau total e arestas para destino mais instável. O limite é estritamente superior a 30% das saídas. Conferência por produtos cruzados. Instabilidade sem grau e percentual sem saídas permanecem vazios.
- 38, 40 e 41 distinguem coincidência de destino, persistência comum e acesso cruzado. Em quatro estados o campo dados_shared_database_estado registra identificado para um grupo de configurações coincidentes. A ocorrência em execução é inconclusiva. Em 0.0.1 não há fonte elegível de ts-common. Nas demais fotografias nenhum padrão comum de persistência foi identificado na biblioteca. Não foi demonstrada a propriedade e utilização cruzada dos dados. Os três exames se encerram com ressalvas.
- 42 usa 100 vezes o número de pares alcançáveis incluindo a diagonal, dividido por n². O resultado por busca em largura coincide com o fecho dos pilotos.

### Granularidade, IDs 14 a 20

14 foi conferida por cloc por arquivo em 29 serviços-versão de quatro linguagens e cinco estados. 15 foi confrontada com árvore Git, entradas executáveis, Maven e indícios de implantação, em 417 serviços-versão. 16 mantém os mapeamentos REST Java conferidos em OrderController e nas amostras repetidas. Rotas de outros frameworks continuam sem equivalência completa. 17 divide o total de operações REST pelo número de serviços Java, sem prova de uso exclusivo interserviços. 18 usa a soma de classes nos serviços de 5 a 20 classes dividida pelo total. 19 foi confrontada com declarações nomeadas após retirada de comentários e literais. 20 foi conferida por anotações e importações JPA. Documentos Mongo continuam separados. A conferência textual não é proposta como substituta do JavaParser em outros projetos.

### Evolução, IDs 21 a 29

Reutilizada a [auditoria Git](../../resultados/TrainTicket/consolidado/auditoria_git.csv) dos 18 recortes com zero divergências por commit, caminho, adições e remoções. A contagem inclui alterações elegíveis dos serviços presentes em pelo menos uma ponta, sem merges. Comparações por serviço e pares usam a interseção. Movimentos entre fronteiras permanecem para revisão. A reconstrução de v1.0.0 foi preservada.

21 soma linhas adicionadas e removidas. 22 divide commits por dias entre commits das pontas. 23 registra interseção e Jaccard dos conjuntos de commits. Em 4.140 dos 13.392 pares, união vazia implica índice indefinido. 24 conta commits elegíveis distintos e 25 identidades normalizadas por e-mail ou nome de contingência, sem unificar aliases pessoais. 26 pondera as idades das linhas por contagem, usando instante do committer e 86.400 segundos por dia. Foram verificadas 30 médias com blame agrupado e o incremento nos dois estados de produção idêntica. 27 divide alterações de arquivos por commits e 28 divide commits que afetam mais de um serviço pelos elegíveis. Em 0.1.0 → v0.1.0 há zero eventos e nenhum denominador para essas duas razões nos dois escopos. 29 usa 100 vezes a variação de LOC sobre LOC anterior positivo. Entradas e saídas de serviço não recebem continuidade numérica.

## Decisão e próximos projetos

Os três pilotos são referências de reprodução, sem transferência automática de classificação. A comparação cobre 30 tabelas de medidas coincidentes e três tabelas com diferenças de cobertura explicadas. Os casos especiais permanecem delimitados. Para novos projetos, fixar hashes antes da coleta, definir inventário por estado, identificar a unidade de cada denominador, separar julgamento manual de descoberta, testar transições sem eventos e aplicar contraprovas independentes antes de classificar o procedimento.

A aprovação de publicação continua pendente. Ver [compatibilidade](compatibilidade_teastore.md), [comandos](comandos.md), [relatório final](relatorio_final.md) e [manifesto](../../resultados/TrainTicket/consolidado/sha256.json).


## Extratores e publicação

- lote.py e par.py executam as versões do JSON, com conferência de origem e ancestralidade. A série usa o SHA aprovado para HEAD. Os parâmetros TT_REPO, TT_CK, TT_JAVAPARSER, TT_JAVA_BIN e TT_GRAPH_PYTHON permitem deslocar os componentes sem mudança global. O padrão continua compatível com a estação Windows dos pilotos.
- serie_git.py, auditar_git.py e validar_serie.py separam observações, contraprova e cálculo de crescimento. As contagens esperadas são controles, não entradas dos cálculos. O novo controle de 27 tabelas é próprio desta entrega.
- triagem.py e revisar_serie.py usam famílias de serviços específicas e os pareceres por commit. As linhas de atribuição e uso e os vínculos de mensagens são verificados no conteúdo do respectivo SHA. São regras direcionadas ao TrainTicket. Não usar a lista de famílias como detector universal. Os CSVs de revisão têm origem e commit. Arquivos auxiliares de quartis e entradas sem coluna de commit são contextualizados pela pasta da versão e pelo mapeamento em versoes.csv.
- serie_revisada.py integra fluxo.py e complemento.py. A leitura comum de fontes foi isolada em fontes.py sem mudança de filtros. A análise lê pareceres permanentes e grava material de trabalho em execucoes. Para publicação, o arquivo de revisões está em [arquitetura](../../resultados/TrainTicket/arquitetura/revisoes.csv).
- reconciliar.py compara as linhas dos pilotos quando disponíveis e aceita assinaturas permanentes e cópias da cobertura na ausência de temporários. O modo de assinaturas reproduziu as comparações. As cópias estão em auditoria/pilotos. A reprodução pública usa os scripts da série e as assinaturas permanentes. Os dados da coleta e os pareceres anteriores são distinguíveis pelo [manifesto anterior](auditoria/anterior/sha256.json).
- O diretório [auditoria](auditoria/) contém as contraprovas e o histórico. [Procedimento de reprodução](comandos.md). Não foi feito um ensaio limpo em outra estação. O JAR de CK deve corresponder ao SHA aprovado e pode exigir obtenção do artefato original. A comparação de arquivos publicados requer preservação de bytes. Os tempos de execução e ordenação de linhas de uma nova coleta podem variar.

### Preservação

Os metadados registram a versão dos scripts na data da coleta e da auditoria. Os hashes históricos identificam aquela implementação, inclusive utilitários intermediários. A organização posterior manteve os bytes dos resultados e os pareceres. Para repetir a análise, usar os [comandos atuais](comandos.md). A conversão automática de finais de linha foi desativada nos artefatos assinados. A identificação por hash dos autores é pseudonimização. Os resultados não atestam anonimato.

**Parecer final.** Encerrar a análise científica da série com as limitações descritas.
