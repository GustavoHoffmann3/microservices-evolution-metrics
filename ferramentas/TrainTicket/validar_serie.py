"""Controles independentes do empacotamento. Não altera observações."""
from serie_revisada import *
from consolidacao.tabelas import TABLES,CATALOG
import math,networkx as nx
from collections import Counter
from datetime import datetime
from itertools import combinations
def check_version(t):
    v=version(t)
    d=R/t
    summary={}
    for sc in SCOPES:
        items=read(d/sc/'metricas_por_servico.csv')
        total=read(d/sc/'metricas_por_versao.csv')[0]
        assert int(total['loc_total'])==sum(int(r['loc']) for r in items)
        lines=sum(int(r['idade_linhas_analisadas']) for r in items)
        mean=sum(int(r['idade_linhas_analisadas'])*float(r['idade_code_age_medio']) for r in items)/lines
        assert math.isclose(mean,float(total['idade_code_age_medio_ponderado']))
        summary['servicos_'+sc]=len(items)
        summary['loc_'+sc]=total['loc_total']
        summary['idade_'+sc]=mean
        if sc=='java':
            for k in ('number_of_classes','number_of_entities','ck_classes'):
                assert sum(int(r[k]) for r in items)==int(total[k])
            counts=[int(r['number_of_classes']) for r in items]
            assert math.isclose(sum(x for x in counts if 5<=x<=20)/sum(counts),float(total['ned_ned']))
            assert math.isclose(sum(int(r['wsic_rest']) for r in items)/len(items),float(total['opn_rest_provisorio']))
            summary.update(ck=total['ck_classes'],classes=sum(counts),wsic=total['total_rest'],jpa=total['number_of_entities'],
                documentos=sum(int(r['documentos_mongo_complementar']) for r in items),ned=total['ned_ned'])
    services={r['servico'] for r in read(DOC/t/'servicos.csv')}
    assert len(services)==int(read(d/'metricas_por_versao.csv')[0]['nms_total'])
    for r in read(DOC/t/'modelos.csv'):
        model=r['modelo']
        g=nx.read_graphml(d/(model+'.graphml'))
        assert set(g.edges)=={(x['origem'],x['destino']) for x in read(DOC/t/(model+'_arestas.csv'))}
        assert len(g)==int(r['microsservicos'])
        # Contraprova pelos comprimentos mínimos no grafo e no transposto.
        for x in read(d/model/'centrality.csv'):
            s=x['servico']
            for key,n in [('degree',g.degree(s)),('in_degree',g.in_degree(s)),('out_degree',g.out_degree(s))]:
                assert abs(float(x[key])-n/(len(g)-1))<=1e-8
            for key,gg in [('closeness_entrada',g.reverse(copy=False)),('closeness_saida',g)]:
                lens=nx.single_source_shortest_path_length(gg,s)
                val=(len(lens)-1)**2/(sum(lens.values())*(len(g)-1)) if len(lens)>1 else 0
                assert abs(float(x[key])-val)<=1e-8
            if not nx.is_strongly_connected(g):assert not x['eigenvector']
        if model=='arquitetural':
            summary.update({k:r[k] for k in ('dependencias','isolados','cyclic_dependency','largest_scc','propagation_cost','hub_like_dependency','unstable_dependency_servicos')})
    for model in ('oficial','harmonizado'):
        sample=[r for r in read(DOC/t/'sensibilidade.csv') if r['modelo']==model]
        assert len(sample)==summary['servicos_java']
        for kind in ('god','nano'):
            summary[model+'_'+kind]=sum(x['candidato_'+kind+'_service']=='True' for x in sample)
    return dict(versao=t,commit=v['commit'],data=v['data'],publicacao_utc=v['publicacao_utc'],**summary)
def series():
    save(P/'versoes.csv',[check_version(t) for t in tags])
    history=read(P/'auditoria_git.csv')
    assert len(history)==2*(len(tags)-1) and all(r['divergencias']=='0' for r in history)
    for a,b in zip(tags,tags[1:]):
        for sc in SCOPES:
            pair(a,b,sc)
            complete(a,b,sc)
            def locs(t):return {r['servico']:int(r['loc']) for r in read(R/t/sc/'metricas_por_servico.csv')}
            x,y=locs(a),locs(b)
            for r in read(P/'historico'/b/sc/'metricas_servico_por_intervalo.csv'):
                s=r['servico']
                if x.get(s) and s in y:assert math.isclose(float(r['service_growth_rate']),100*(y[s]-x[s])/x[s])
                else:assert not r.get('service_growth_rate')
def verify_tables(c):
    counts=[]
    models={t:read(DOC/t/'modelos.csv') for t in tags}
    inv={t:read(DOC/t/'servicos.csv') for t in tags}
    audit=read(P/'auditoria_git.csv')
    n=sum(len(v) for v in inv.values())
    java=sum(r['linguagem']=='Java' for v in inv.values() for r in v)
    nodes=sum(int(r['microsservicos']) for rs in models.values() for r in rs)
    expected=dict(metricas_por_versao=len(tags)*(len(SCOPES)+1),metricas_por_servico=n*2+java,
        metricas_por_classe=sum(len(read(DOC/t/'correspondencia.csv')) for t in tags),
        metricas_por_intervalo=len(audit),metricas_por_commit=sum(int(r['commits_servicos']) for r in audit),
        metricas_por_par_servicos=sum(math.comb(int(r['persistentes']),2) for r in audit),
        metricas_servico_por_intervalo=sum(int(r['persistentes'])+sum(len(list(filter(None,r[k].split('|')))) for k in ('adicionados','removidos')) for r in audit),
        arquitetura_por_servico=nodes,centrality=nodes,arquitetura_por_versao=sum(map(len,models.values())))
    for table,keys in TABLES.items():
        p=c/(table+'.csv')
        rows=read(p)
        assert p.read_bytes().startswith(b'\xef\xbb\xbf')
        assert len(rows)==len({tuple(r[k] for k in ('escopo',*keys)) for r in rows})
        for r in rows:
            assert None not in r and None not in r.values() and r['escopo'] and r['projeto']=='TrainTicket'
            assert (r.get('commit_final') or r['commit'])==VERS[r['versao']]['commit']
            if r.get('versao_anterior'):
                assert VERS[r['versao_anterior']]['commit']==r['commit_anterior'] and tags.index(r['versao'])==tags.index(r['versao_anterior'])+1
        if table=='cobertura':
            for t in tags:
                present={r['metrica'] for r in rows if r['versao']==t}
                assert present=={m['metrica'] for i,m in enumerate(CATALOG,1) if t!=tags[0] or i not in (21,22,23,24,25,27,28,29)}
            expected[table]=sum(len(read(R/t/'cobertura.csv')) for t in tags)+len(audit)*8
        assert len(rows)==expected[table],(table,len(rows),expected[table])
        counts.append(dict(tabela=table,observado=len(rows),esperado=expected[table],chaves='|'.join(('escopo',*keys)),estado='OK'))
    return counts
if __name__=='__main__':series()

