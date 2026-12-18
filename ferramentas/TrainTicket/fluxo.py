from par import P,TAGS,HASHES
from base import *
from arquitetura.evidencias import clean, reviewed, independence
from arquitetura.modelos import architectural, classify
from centrality.grafos import models, centrality
from consolidacao.tabelas import save,coverage,package
from granularidade.medir import loc,other_routes
from evolucao.historico import age,interval
import csv,time,tempfile,collections,shutil,statistics,math
import networkx as nx

DOC=ROOT/'documentacao/TrainTicket'/('evidencias_'+P.name)
NODE='ts-ticket-office-service'
def name(short):
    return 'ts-'+short+'-service'


from fontes import read,extract

def review(v,raw):
    tag,h=v['id'],v['commit']
    src=P/tag
    target=DOC/tag
    target.mkdir(parents=True,exist_ok=True)
    meta=dict(versao=tag,commit=h,escopo='todos')
    inv=read(src/'inventario.csv')
    services={r['servico'] for r in inv if r['estado']=='confirmado estaticamente'}
    assert len(services)==len(inv)
    codes={p:clean(p,d) for p,d in raw.items() if p.endswith(('.java','.js','.py','.go'))}
    evidence=read(src/'evidencias.csv')
    active=[r for r in evidence if r['estado']=='estatica']
    known={(r['origem'],r['destino']) for r in active}
    fixes=[]
    manual=DOC/'revisoes.csv'
    events=[]
    for r in read(manual) if manual.exists() else []:
        if r['commit']!=h:continue
        if r['tipo']=='assincrona':
            events.append(r)
            continue
        lines=codes[r['arquivo']].splitlines()
        assert r['destino'] in lines[int(r['linha'])-1]
        assert r['chamada'] in lines[int(r['fim'])-1]
        fixes.append(r)
    save(target/'filas.csv',events,meta)
    active+=reviewed(fixes+events,services,h)
    save(target/'dependencias.csv',active,meta)
    unresolved=[r for r in evidence if r['estado']=='revisar' and r['tipo'] in ('funcional','inicializacao')
                and (r['origem'],r['destino']) not in {(e['origem'],e['destino']) for e in active}]
    save(target/'pendencias_rotas.csv',unresolved,meta)
    proxy='ts-ui-dashboard/nginx.conf'
    if proxy in raw:
        for dest in sorted(set(re.findall(r'(?m)^\s*proxy_pass\s+http://(ts-[\w-]+-service)',raw[proxy])) & services):
            active.append(dict(origem='ts-ui-dashboard',destino=dest,tipo='funcional',estado='revisada',evidencia=proxy))
    save(target/'dependencias.csv',active,meta)
    for r in unresolved:
        r['modelo']='roteamento' if r['origem']=='ts-ui-dashboard' or 'gateway' in r['origem'] else 'funcional'
    save(target/'pendencias_rotas.csv',unresolved,meta)
    graph=models(services,active,True)
    for model,g in graph.items():
        edges=sorted(g.edges)
        assert not list(nx.selfloop_edges(g)) and len(set(edges))==len(edges)
        ctx=dict(meta,modelo=model)
        save(target/(model+'_nos.csv'),[dict(servico=s,isolado=nx.is_isolate(g,s)) for s in sorted(g)],ctx)
        if not edges:
            (target/(model+'_arestas.csv')).write_text('projeto;versao;commit;escopo;modelo;origem;destino\n','utf-8-sig')
        save(target/(model+'_arestas.csv'),[dict(origem=a,destino=b) for a,b in edges],ctx)
    return graph,services

def data_review(v,raw,services):
    # Somente identificação lógica, sem endereços ou credenciais exportados.
    profiles=collections.defaultdict(list)
    details=[]
    for s in sorted(services):
        subset={p:d for p,d in raw.items() if p.startswith(s+'/')}
        repos=[p for p,d in subset.items() if p.endswith('.java') and re.search(r'extends\s+(Jpa|Crud|Mongo)Repository',d)]
        uses=[(p,i) for p,d in subset.items() if p.endswith('.java')
              for i,l in enumerate(clean(p,d).splitlines(),1) if re.search(r'(?i)\w*repository\.\w+\(',l)]
        jdbc=[(p,i,line) for p,d in subset.items() if '/application.y' in p for i,line in enumerate(d.splitlines(),1)
              if re.search(r'^\s*url:\s*jdbc:mysql://',line)]
        ref=None
        if jdbc:
            p,i,url=jdbc[0]
            ref=f'{p}:{i}'
            key=re.sub(r'\$\{[^:}]+:([^}]*)\}',r'\1',url.split('?')[0]).split('//')[-1].strip()
            if repos and uses:
                profiles[key].append(s)
        elif any('mongodb:' in d for p,d in subset.items() if '/application.y' in p):
            for p,d in subset.items():
                if '/application.y' not in p or 'mongodb:' not in d:continue
                ref=p+':mongodb'
                parts=dict(re.findall(r'(?m)^\s*(host|port|database):\s*([^\s#]+)',d.split('mongodb:',1)[1].split('\n\n')[0]))
                if repos and uses and 'host' in parts and 'database' in parts:
                    profiles[('mongo',parts['host'],parts.get('port'),parts['database'])].append(s)
                break
        else:
            ref=next((f'{p}:{i}' for p,d in subset.items() if p.endswith(('.py','.js','.go')) for i,line in enumerate(d.splitlines(),1) if re.search(r'MongoClient|mongoose.connect|mysql.createConnection|sql.open',line,re.I)),None)
        details.append(dict(servico=s,configuracao=ref,repositorios='|'.join(repos),
                 exemplo_acesso=f'{uses[0][0]}:{uses[0][1]}' if uses else None,
                 ts_common='ts-common' in subset.get(s+'/pom.xml',''),
                 estado='sem acesso identificado nos padrões pesquisados' if not ref else 'perfil a confirmar'))
    records=[]
    for i,ss in enumerate(profiles.values(),1):
        for s in ss:
            d=next(r for r in details if r['servico']==s)
            d.update(grupo=f'J{i:02}',estado='mesmo destino padrão' if len(ss)>1 else 'destino padrão distinto')
            records.append(dict(tipo='banco',servico=s,id=d['grupo'],evidencia=d['configuracao'],direto=True,validado=True))
    common=[p for p,d in raw.items() if p.startswith('ts-common/') and p.endswith('.java') and
            re.search(r'@Entity\b|@Document\b|extends\s+\w*Repository|EntityManager|JdbcTemplate',clean(p,d))]
    results=independence(records,False)
    if not common and any(p.startswith('ts-common/src/main/java/') for p in raw):
        results.update(shared_persistence=0,shared_persistence_estado='não identificado no escopo ts-common')
    save(DOC/v['id']/'persistencia.csv',details,dict(versao=v['id'],commit=v['commit'],escopo='defaults estáticos'))
    return results


def first_stage(v):
    start=time.perf_counter()
    tag=v['id']
    raw=extract(v)
    graphs,services=review(v,raw)
    target=DOC/tag
    data=data_review(v,raw,services)
    src=P/tag
    dest=P/'revisado'/tag
    dest.mkdir(parents=True,exist_ok=True)
    shutil.copyfile(src/'metadados.json',dest/'metadados.json')
    meta=dict(versao=tag,commit=v['commit'],escopo='todos')
    totals=dict(nms_total=len(services),**{'dados_'+k:x for k,x in data.items()})
    main={s:dict(servico=s) for s in sorted(services)}
    t=time.perf_counter()
    arch=architectural(graphs)
    ta=time.perf_counter()-t
    t=time.perf_counter()
    overview=[]
    for m,g in graphs.items():
        nx.write_graphml(g,dest/(m+'.graphml'))
        ctx=dict(meta,modelo=m)
        ar=arch[m]
        r=ar['resumo']
        # Fecho reflexivo por Warshall independente de NetworkX.
        reach={s:{s,*g.successors(s)} for s in g}
        for mid in g:
            for s in g:
                if mid in reach[s]:
                    reach[s]|=reach[mid]
        assert math.isclose(r['propagation_cost'],sum(map(len,reach.values()))*100/len(g)**2)
        assert r['largest_scc']==max(sum(s in reach[y] and y in reach[s] for y in g) for s in g)
        cent=centrality(g)
        assert sum(g.in_degree(s) for s in g)==sum(g.out_degree(s) for s in g)==r['dependencias']
        assert len(cent)==len(g)
        save(dest/m/'centrality.csv',cent,ctx)
        save(dest/m/'arquitetura_por_servico.csv',ar['servicos'],ctx)
        save(dest/m/'arquitetura_por_versao.csv',[r],ctx)
        (dest/(m+'.json')).write_text(json.dumps(ar,indent=2),'utf8')
        overview.append(dict(modelo=m,**r,isolados=len(list(nx.isolates(g))),eigenvector=cent[0]['eigenvector_status']))
        if m=='arquitetural':
            totals.update({'arq_'+k:z for k,z in r.items()})
            for row in ar['servicos']:
                main[row['servico']].update({'arq_'+k:z for k,z in row.items() if k!='servico'})
        if m in ('arquitetural','completo'):
            label='funcional' if m=='arquitetural' else m
            for row in cent:
                main[row['servico']].update({'centralidade_'+label+'_'+k:z for k,z in row.items() if k!='servico'})
    save(dest/'metricas_por_versao.csv',[totals],meta)
    save(dest/'metricas_por_servico.csv',list(main.values()),meta)
    save(target/'modelos.csv',overview,meta)
    tc=time.perf_counter()-t
    routes=[]
    for p,d in raw.items():
        if p.endswith(('.go','.py','.js')):
            for i,kind in other_routes(p,d):
                routes.append(dict(servico=p.split('/')[0],arquivo=p,linha=i,framework=kind))
    save(target/'rotas_complementares.csv',routes,dict(meta,escopo='outros frameworks'))
    print(tag,totals,collections.Counter(r['servico'] for r in routes),flush=True)
    (dest/'tempo_revisao.json').write_text(json.dumps(dict(arquitetura=ta,centralidade_e_controles=tc,total=time.perf_counter()-start)),'utf8')


from complemento import check,sensitivity
from ck.medir import aggregate
from granularidade.medir import ned
from consolidacao.tabelas import CATALOG,TABLES
from collections import Counter
from datetime import datetime
from hashlib import sha256

R=P/'revisado'
C=P/'consolidado'

def stage(tag):
    v=version(tag)
    src=P/tag
    dest=R/tag
    doc=DOC/tag
    raw,types=check(v,src,doc)
    inv=read(src/'inventario.csv')
    save(doc/'servicos.csv',[dict(r,linguagem=v['evidencias'][r['servico']]['linguagem']) for r in inv])
    for sc in SCOPES:
        (dest/sc).mkdir(exist_ok=True)
        for f in (src/sc).glob('*.csv'): shutil.copyfile(f,dest/sc/f.name)
    java=read(src/'java/metricas_por_servico.csv')
    sysrow=read(src/'java/metricas_por_versao.csv')[0]
    def validate(rows,tot):
        for key in ('wmc','dit','noc','cbo','rfc','lcom'):
            nums=[int(r[key]) for r in rows if r['type']=='class']
            assert math.isclose(sum(nums)/len(nums),float(tot['ck_'+key+'_media']))
            assert sum(nums)==int(tot['ck_'+key+'_soma'])
    validate(types,sysrow)
    graph={r['servico']:int(r['degree_total']) for r in read(dest/'arquitetural/arquitetura_por_servico.csv')}
    inputs=[]
    for r in java:
        s=r['servico']
        validate([row for row in types if row['servico']==s],r)
        inputs.append(dict(servico=s,loc=int(r['loc']),classes=int(r['number_of_classes']),wsic=int(r['wsic_rest']) if r['wsic_rest'] else None,wmc_total=int(r['ck_wmc_soma']),wmc_medio=float(r['ck_wmc_media']),lcom_medio=float(r['ck_lcom_media']),grau_total=graph[s]))
    assert math.isclose(ned([x['classes'] for x in inputs]),float(sysrow['ned_ned']))
    save(doc/'entradas.csv',inputs)
    sensitivity(inputs,Counter(r['servico'] for r in types if r['type']=='class'),doc,tag)
    if (doc/'sensibilidade.csv').exists():
        save(dest/'java/candidatos_granularidade.csv',[r for r in read(doc/'sensibilidade.csv') if r['modelo']=='oficial'])
    cov=read(src/'cobertura.csv')
    for r in cov:
        if r['metrica']==CATALOG[11]['metrica'] and all(x['eigenvector'].startswith('n') for x in read(doc/'modelos.csv')):r.update(situacao='Não aplicável',observacao='Sem conexão forte')
        if r['metrica'] in [CATALOG[i-1]['metrica'] for i in (35,36)] and (doc/'sensibilidade.csv').exists():
            r.update(analisados=len(java),nao_analisados=0,ausentes='',situacao='Extraída parcialmente',observacao='candidatos',escopo='java')
        if r['metrica'] in [CATALOG[i-1]['metrica'] for i in (38,40,41)]:
            r.update(analisados=len(inv),nao_analisados=0,ausentes='',observacao='Triagem de padrões estáticos',situacao='Inconclusiva' if r['metrica']==CATALOG[40]['metrica'] else 'Extraída parcialmente')
    models_by_id={x['modelo']:x for x in read(doc/'modelos.csv')}
    for r in list(cov):
        if r['escopo']=='arquitetural':
            count=int(models_by_id['com_dashboard']['microsservicos'])
            cov.append(dict(r,escopo='com_dashboard',elegiveis=count,analisados=count,nao_analisados=0,ausentes=''))
    for r in cov:
        model=models_by_id.get(r['escopo'])
        if model:
            r.update(situacao='Extraída, aguardando validação',observacao='Grafo revisto, completude pendente')
            if r['metrica']==CATALOG[11]['metrica']:
                done=model['eigenvector']=='calculada'
                r.update(analisados=int(r['elegiveis']) if done else 0,nao_analisados=0 if done else int(r['elegiveis']),
                    ausentes='' if done else '|'.join(x['servico'] for x in read(doc/(r['escopo']+'_nos.csv'))),
                    situacao='Extraída, aguardando validação' if done else ('Não aplicável' if model['eigenvector']=='não aplicável' else 'Inconclusiva'),observacao=model['eigenvector'])
        if r['metrica']==CATALOG[12]['metrica']:
            r.update(situacao='Inconclusiva',observacao='Consultar ccp.csv por modelo')
        if r['metrica']==CATALOG[37]['metrica']:
            r.update(situacao='Inconclusiva',observacao='Perfis estáticos, verificar persistencia.csv')
    save(dest/'cobertura.csv',cov)
    for sc in SCOPES:
        rows=read(src/sc/'metricas_por_servico.csv')
        assert sum(int(r['loc']) for r in rows)==int(read(src/sc/'metricas_por_versao.csv')[0]['loc_total'])
        for s in sorted(r['servico'] for r in rows)[:1]:
            files=[p for p in raw if production(p,sc)==s]
            dates={}
            ages=[]
            for p in files:
                for l in git('blame','--porcelain',v['commit'],'--',p).splitlines():
                    if re.match(r'^[a-f0-9]{40} ',l):key=l.split()[0]
                    elif l.startswith('committer-time '):dates[key]=int(l.split()[1])
                    elif l.startswith('\t'):ages.append((datetime.fromisoformat(v['data']).timestamp()-dates[key])/86400)
            assert math.isclose(sum(ages)/len(ages),float(next(r['idade_code_age_medio'] for r in rows if r['servico']==s)))

def finish():
    dest=P/'intervalo'
    for sc in SCOPES:
        folder=dest/sc
        row=read(folder/'metricas_por_intervalo.csv')[0]
        if not int(row['commits_servicos']):empty(folder)
    package([R/t for t in TAGS]+[dest],C)
    coverage_path=C/'cobertura.csv'
    rows=read(coverage_path)
    for sc in SCOPES:
        if int(read(dest/sc/'metricas_por_intervalo.csv')[0]['commits_servicos'])==0:
            for r in rows:
                if r['escopo']==sc and r['metrica'] in [CATALOG[i]['metrica'] for i in (22,26,27)]:
                    pair=r['metrica']==CATALOG[22]['metrica']
                    r.update(situacao='Extraída parcialmente' if pair else 'Não aplicável',observacao='Jaccard indefinido' if pair else 'Sem commits elegíveis')
    save(coverage_path,rows)
    if not (C/'metricas_por_commit.csv').exists():empty(C)
    summary=[]
    for table,keys in TABLES.items():
        path=C/(table+'.csv')
        rows=read(path)
        assert path.read_bytes().startswith(b'\xef\xbb\xbf') and len(rows)==len({tuple(r[k] for k in ('escopo',*keys)) for r in rows})
        for row in rows:
            assert (row.get('commit_final') or row['commit'])==VERS[row['versao']]['commit']
            assert row['escopo'] and None not in row.values()
        summary.append(dict(tabela=table,registros=len(rows),sha256=sha256(path.read_bytes()).hexdigest()))
    save(DOC/'integridade.csv',summary)
    print('Total',sum(r['registros'] for r in summary))

def empty(folder):
    path=folder/'metricas_por_commit.csv'
    if path.exists():
        assert not read(path)
        return
    path.write_text('projeto;data_anterior;data_final;versao_anterior;versao;commit_anterior;commit_final;escopo;commit;data;autor_id;bot;servicos;cross_service;change_set_size;code_churn\n','utf-8-sig')

def category(p):
    if p.startswith('ts-common/'):return 'biblioteca compartilhada'
    if '/test/' in p or 'test_' in p:return 'testes'
    if production(p,'multilingue'):return 'produção'
    if p.startswith(('deployment/','.env')) or 'compose' in p or 'Dockerfile' in p:return 'implantação'
    if p.startswith('hack/') or p.endswith(('pom.xml','.gradle')):return 'compilação e imagens'
    if p.endswith('.md'):return 'documentação'
    return 'outros'

def audit():
    rev='..'.join(HASHES)
    changes=[]
    merges=set(git('rev-list','--merges',rev).splitlines())
    for h in ['pontas']+git('rev-list','--reverse',rev).splitlines():
        args=HASHES if h=='pontas' else [h+'^',h]
        for line in git('diff','--no-renames','--numstat',*args).splitlines():
            a,b,p=line.split('\t')
            changes.append(dict(revisao=h,merge=h in merges,arquivo=p,categoria=category(p),mais=a,menos=b))
    save(DOC/'alteracoes.csv',changes,dict(commit_anterior=HASHES[0],commit_final=HASHES[1]))
    def tree(h):
        return {p:info for line in git('ls-tree','-r',h).splitlines() for info,p in [line.split('\t',1)] if production(p,'multilingue')}
    trees=list(map(tree,HASHES))
    same=trees[0]==trees[1]
    summary=[dict(tabela='produção Git',itens=len(trees[0]),igual=same)]
    for m in read(DOC/TAGS[0]/'modelos.csv'):
        graphs=[nx.read_graphml(R/t/(m['modelo']+'.graphml')) for t in TAGS]
        summary.append(dict(tabela=m['modelo'],itens=len(graphs[0].edges),igual=nx.utils.graphs_equal(*graphs)))
    for sc in SCOPES:
        d=P/'intervalo'/sc
        total=read(d/'metricas_por_intervalo.csv')[0]
        pairs=read(d/'metricas_por_par_servicos.csv') if (d/'metricas_por_par_servicos.csv').exists() else []
        services=read(d/'metricas_servico_por_intervalo.csv')
        n=sum(r['estado']=='presente nas duas pontas' for r in services)
        assert len(pairs)==n*(n-1)//2
        if not int(total['commits_servicos']):
            assert not total['change_set_size_medio'] and not total['cross_service_changes']
            assert all(total[k]=='0' for k in ('code_churn','number_of_contributors','cross_service_commits'))
            assert all(r['change_coupling']=='0' and not r['change_coupling_jaccard'] for r in pairs)
            assert not any(r['categoria']=='produção' and not r['merge'] and r['revisao']!='pontas' for r in changes), 'rever elegibilidade'
        for table in ['metricas_por_servico','metricas_por_versao']+(['metricas_por_classe'] if sc=='java' else []):
            rows=[read(R/t/sc/(table+'.csv')) for t in TAGS]
            def static(rs):
                return sorted(json.dumps({k:v for k,v in r.items() if not k.startswith('idade_') and k not in ('versao','commit','data','publicacao_utc')},sort_keys=True) for r in rs)
            summary.append(dict(tabela=sc+'/'+table,itens=len(rows[0]),igual=static(rows[0])==static(rows[1])))
            if same and table=='metricas_por_servico':
                old={r['servico']:float(r['idade_code_age_medio']) for r in rows[0]}
                deltas=[float(r['idade_code_age_medio'])-old[r['servico']] for r in rows[1]]
                assert all(math.isclose(x,float(total['duracao_dias'])) for x in deltas)
                summary.append(dict(tabela=sc+'/Code Age',itens=len(deltas),delta_min=min(deltas),delta_max=max(deltas)))
    save(DOC/'comparacao.csv',summary)

if __name__=='__main__':
    for tag in TAGS:
        first_stage(version(tag))
        stage(tag)
    sp.run([str(GRAPH),'-B',str(HERE/'serie_temporal.py'),P.name,*TAGS],check=True)
    audit()
    finish()

