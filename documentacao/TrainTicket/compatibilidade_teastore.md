
# Comparabilidade com o TeaStore

Os dois dicionários de métricas coincidem nas 42 linhas e 13 campos. A referência científica é a definição por nível de análise. As situações do TeaStore no catálogo não classificam o TrainTicket.

O [mapa por tabela e coluna](auditoria/colunas.csv) cobre 700 associações incluindo campos sem par. Há 305 pares pelo nome ou alias, 289 posições exclusivas do esquema TrainTicket e 106 exclusivas do TeaStore. Exclusividade significa ausência naquela tabela, mesmo se outra tabela representar o conceito. Os tipos observados são inferidos apenas de valores preenchidos. Dois pares não têm observação no TrainTicket, outliers_baixos e dados_cross_service_data_access. Não interpretar ausência como valor booleano falso ou zero.

## Seleção dos recortes

| Métricas | Regra para comparação |
|---|---|
| NMS | Comparação direta no nível do sistema, usando escopo todos e a fronteira de serviço documentada. O dashboard não entra no NMS principal. |
| LOC, classes, entidades, NED | Selecionar java no TrainTicket. Unidade de produção Java, classes nomeadas, entidades JPA e proporção entre zero e um. Selecionar a população integral de serviços elegíveis para NED. Excluir documentos Mongo e ts-common. |
| WMC, DIT, NOC, CBO, RFC e LCOM | Mesma definição instrumental e versão de CK. Filtrar type ou tipo igual a class. LCOM* é complementar. Somar ou calcular estatísticas diretamente sobre as classes. O desvio é populacional. Não comparar a média das médias com a média global. |
| Churn, frequência, commits, contribuidores, idade, tamanho, crescimento, mudanças cruzadas e acoplamento | Comparáveis em java com filtros de produção equivalentes. Conferir duração em dias, identidades, merges, população persistente e reconstruções. Churn em linhas, frequência em commits por dia, idade em dias, crescimento em %, mudanças cruzadas e Jaccard em fração. Comparar contagens de coalteração separadas de Jaccard. Não substituir ausências por zero. |
| Degree, In-Degree, Out-Degree, Betweenness e Closeness | Comparar o mesmo grafo dirigido e a mesma normalização. Preferir centrality.csv com modelo explícito e conferir sentido de entrada e saída. A projeção centralidade_funcional_* do resumo do TrainTicket é preenchida a partir do grafo arquitetural. Os pares coincidem nesta série, mas a equivalência não se generaliza. |
| Ciclos, serviços em ciclos, percentual, SCC não triviais, maior SCC, Hub, Unstable e Propagation Cost | Mesmas fórmulas no mesmo modelo. Ciclos e componentes são contagens, participação cíclica e custo de propagação são percentuais. Hub e Unstable dependem da distribuição de graus. A presença de infraestrutura e Registry difere entre sistemas. |
| WSIC e OPN | Comparar apenas o recorte REST documentado. Spring e outros frameworks expõem operações de maneiras diferentes. A média OPN é provisória e não demonstra uso entre serviços. |
| God e Nano | Heurísticas por população. Os modelos oficial e harmonizado não correspondem aos modelos todos_servicos e sem_registry do TeaStore. Comparar indicadores e sensibilidade com ressalvas, sem equiparar a prevalência de problemas confirmados. |
| Eigenvector e CCP | Sem série conjunta de valores oficiais comparáveis. Não imputar nós, preencher vazios ou usar janelas experimentais como série integral. |
| Shared Database, Shared Persistence e Cross-Service Data Access | Comparar evidências qualitativas e cobertura, não somar indícios de perfil como ocorrências em execução. |

## Junções e unidades

Usar UTF-8 com BOM, delimitador ponto e vírgula, decimal ponto e campo vazio para ausência. Datas e hashes são identificadores textuais. Em agregações interprojeto incluir projeto nas chaves. As [chaves do TrainTicket](../../resultados/TrainTicket/consolidado/validacao_consolidacao.csv) incluem escopo ou modelo quando pertinente. Para uma versão completa há linhas todos, java e multilingue. Não as somar.

- Em classes, arquivo, classe, tipo e lcom_normalizado do TeaStore correspondem a file, class, type e lcom* no TrainTicket. Normalizar separadores de caminho antes de cruzar arquivos. O campo loc do registro de classe do CK não é o LOC de produção do cloc.
- Em intervalos, commit e data são aliases da ponta final. Em metricas_por_commit identificam o evento. Usar commit_release para a ponta final. Não unir serviços adicionados ou removidos como se fossem persistentes.
- Os quatro modelos comuns são funcional, funcional_normalizado, arquitetural e completo. Os grafos assincrono, sincrono_assincrono e com_dashboard e o inventário de roteamento são complementares. A identificação funcional não equivale à presença de um proxy.
- Arquivos específicos incluem cobertura, avaliações detalhadas, amostras, biblioteca, janelas, auditoria Git, tempos e reconciliação. O mapa contém campos com o mesmo nome que requerem inspeção de população, em especial indicadores de persistência, autores pseudonimizados e agregações de serviço. Não cruzar identidades entre projetos como pessoas verificadas.

