"""Tabelas de auditoria derivadas da entrega assinada."""
from publicar_serie import *

def table(rows,cols):
    def cell(x):
        return str(x).replace('|',', ').replace('\n',' ') if x!='' else '—'
    return '\n'.join(['| '+' | '.join(cols.values())+' |','|'+'---|'*len(cols)]+['| '+' | '.join(cell(r[k]) for k in cols)+' |' for r in rows])
def report():
    c=FINAL/'consolidado'
    assert manifest(FINAL)==json.loads((c/'sha256.json').read_text())
    versions=read(c/'versoes.csv')
    status_rows=read(c/'status_metricas.csv')
    history=read(c/'auditoria_git.csv')
    meta=json.loads((c/'metadados_consolidacao.json').read_text())
    text=['# TrainTicket · extração de dez versões e nove intervalos',
          'Fonte exclusiva [FudanSELab/train-ticket](https://github.com/FudanSELab/train-ticket). Resultados submetidos à revisão do pesquisador. A conclusão operacional não substitui validação científica. Os dados sem valor estão vazios nos CSVs e aparecem como traço nas tabelas abaixo.',
          '## Estados e rastreabilidade',
          table(versions,dict(versao='Versão',commit='SHA',data='Commit',publicacao_utc='Publicação UTC')),
          'A ancestralidade segue a ordem de configuração. A publicação de v0.1.0 antecede o commit ao qual a tag aponta. As durações usam o instante do commit. Não há deduplicação de estados por semelhança de conteúdo.',
          '## Tamanho e granularidade',
          table(versions,dict(versao='Versão',servicos_multilingue='Serviços',servicos_java='Java',loc_java='LOC Java',loc_multilingue='LOC multi',classes='JavaParser',ck='CK',wsic='WSIC Java',jpa='JPA',documentos='Mongo',ned='NED')),
          'As classes CK agregadas são do tipo class. Classes internas nomeadas participam da contagem de JavaParser. Os registros CK individuais retêm os demais tipos para auditoria. NED usa a fração de classes em serviços com 5 a 20 classes. WSIC usa mapeamentos REST e OPN é provisório. Conferir a soma e média de cada medida CK diretamente nas classes elegíveis, sem média das médias.',
          '### Contexto de ts-common',
          table(read(c/'biblioteca.csv'),dict(versao='Versão',arquivos='Arquivos Java',loc='LOC',classes='Classes')),
          'A biblioteca é contexto de análise e permanece fora das métricas dos serviços. A queda inicial de classes é distribuída também em serviços persistentes, com order e order-other passando de 39 para 13 classes cada. A movimentação de 34 arquivos para ts-common na reconstrução foi discutida no [estudo de reconstrução](relatorio_validacao.md#pilotos-e-decisões). Não se atribui a variação inteira a transferências.',
          '## Modelo arquitetural e sensibilidade',
          table(versions,dict(versao='Versão',dependencias='Arestas',isolados='Isolados',cyclic_dependency='Ciclos',largest_scc='Maior SCC',propagation_cost='PC %',hub_like_dependency='Hub',unstable_dependency_servicos='Instáveis',oficial_god='God',harmonizado_god='God CK',oficial_nano='Nano',harmonizado_nano='Nano CK')),
          'Os modelos funcional, funcional normalizado, arquitetural e completo permanecem separados. As direções são cliente → fornecedor e, na mensageria, consumidor → produtor. O modelo assíncrono exige fila, produtor, invocação e listener. O combinado inclui chamadas e relações de eventos. O dashboard acrescenta apenas proxies explícitos ao grafo arquitetural. Roteamento está em roteamento.csv por versão e não cria arestas de negócio. Os cortes de quartis, entradas e classificações de God e Nano são experimentais. A variante harmonizada substitui somente a quantidade de classes pela população CK.',
          '## Intervalos consecutivos',
          table(history,dict(versao_anterior='De',versao='Até',escopo='Recorte',duracao_dias='Dias',commits_repositorio='Sem merge',commits_servicos='Elegíveis',number_of_contributors='Autores',code_churn='Churn',change_set_size_medio='Arquivos/commit',cross_service_changes='Fração cruzada',persistentes='Persistentes',pares='Pares',uniao_vazia='Jaccard vazio')),
          table([r for r in history if r['escopo']=='multilingue' and (r['adicionados'] or r['removidos'])],dict(versao='Até',adicionados='Adicionados',removidos='Removidos')),
          'Commits de produção são definidos por arquivos elegíveis, sem merges. Para serviços persistentes, frequência é a contagem dividida pelos dias e crescimento é a variação percentual relativa ao LOC inicial positivo. A população de pares é a combinação de dois serviços persistentes sem ordem. A união vazia impede dividir a interseção para Jaccard. No intervalo das duas tags 0.1.0 a idade avança apesar da ausência de mudanças elegíveis. Não se substituem ausências de serviço ou denominadores vazios por zeros.',
          '## Situação das métricas',
          str(dict(Counter(x['situacao'] for x in status_rows)))+'. Cada métrica conta uma vez. A classificação é a comum aos recortes ou parcial se houver situações diferentes, com precedência de falhas. A situação validada refere-se às definições operacionais conferidas. Ver [status detalhado](../../resultados/TrainTicket/consolidado/status_detalhado.csv) para tentativas, impacto e alternativas.',
          table(status_rows,dict(id_catalogo='ID',metrica='Métrica',situacao='Síntese',avaliacoes='Avaliações')),
          '## Arquivos consolidados',
          table([dict(arquivo=k,registros=v) for k,v in sorted(meta['registros'].items())],dict(arquivo='CSV',registros='Registros')),
          'O [manifesto SHA-256](../../resultados/TrainTicket/consolidado/sha256.json) cobre todos os arquivos da entrega, exceto o manifesto. [Metadados](../../resultados/TrainTicket/consolidado/metadados_consolidacao.json), [comandos](comandos.md), [validação](relatorio_validacao.md) e [limitações](limitacoes.md).']
    return '\n\n'.join(text)+'\n'
if __name__=='__main__':
    dest=ROOT/'documentacao/TrainTicket'/'relatorio_final.md'
    with dest.open('x',encoding='utf8') as f:f.write(report())
