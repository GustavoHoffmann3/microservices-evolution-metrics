"""Contraprovas sobre arquivos publicados e árvores Git fixadas. Não requer execucoes/."""
from publicar_serie import *
from collections import deque
from statistics import median
from arquitetura.evidencias import clean
A=ROOT/'documentacao/TrainTicket'/'auditoria'
C=FINAL/'consolidado'
def rows(name):return read(C/(name+'.csv'))
def near(x,y):
    assert math.isclose(float(x),float(y),abs_tol=1e-8,rel_tol=1e-10),(x,y)
def graphs():
    cent={(r['versao'],r['modelo'],r['servico']):r for r in rows('centrality')}
    ar={(r['versao'],r['modelo'],r['servico']):r for r in rows('arquitetura_modelos_por_servico')}
    checks=[]
    for r in rows('arquitetura_modelos_por_versao'):
        t,m=r['versao'],r['modelo']
        folder=FINAL/'arquitetura'/t
        nodes={x['servico'] for x in read(folder/(m+'_nos.csv'))}
        out={s:set() for s in nodes}
        for x in read(folder/(m+'_arestas.csv')):
            out[x['origem']].add(x['destino'])
        assert sum(map(len,out.values()))==int(r['dependencias'])
        n=len(out)
        dist={};paths={}
        for s in nodes:
            q=deque([s]);d={s:0};p=Counter({s:1})
            while q:
                v=q.popleft()
                for w in out[v]:
                    if w not in d:d[w]=1+d[v];q.append(w)
                    if d[w]==1+d[v]:p[w]+=p[v]
            dist[s],paths[s]=d,p
        components={frozenset(v for v in dist[s] if s in dist[v]) for s in nodes}
        assert len(components)>1 and r['eigenvector_status']=='não aplicável'
        cyclic=set().union(*(x for x in components if len(x)>1))
        def cycles(s,v,seen):
            return sum(1 if w==s else cycles(s,w,seen|{w}) for w in out[v] if w==s or (w>s and w not in seen and s in dist[w]))
        assert sum(cycles(s,s,{s}) for s in cyclic)==int(r['cyclic_dependency'])
        near(r['services_in_cycles'],len(cyclic))
        near(r['percentage_services_in_cycles'],100*len(cyclic)/n)
        near(r['non_trivial_scc'],sum(len(x)>1 for x in components))
        near(r['largest_scc'],max(map(len,components)))
        near(r['propagation_cost'],100*sum(map(len,dist.values()))/n**2)
        inc={s:sum(s in x for x in out.values()) for s in nodes}
        deg={s:len(out[s]) for s in nodes}
        total={s:inc[s]+deg[s] for s in nodes}
        hubs=unstable=bad=0
        for s in nodes:
            c=cent[t,m,s];a=ar[t,m,s]
            assert c['eigenvector']=='' and c['eigenvector_status']=='não aplicável'
            for k,u in [('in_degree',inc[s]),('out_degree',deg[s]),('degree',total[s])]:
                near(c[k],u/(n-1));near(a['degree_total' if k=='degree' else k],u)
            for k,l in [('entrada',[dist[u][s] for u in nodes if s in dist[u]]),('saida',list(dist[s].values()))]:
                near(c['closeness_'+k],(len(l)-1)**2/((n-1)*sum(l)) if sum(l) else 0)
            b=sum(paths[u][s]*paths[s][w]/paths[u][w] for u in nodes if u!=s and s in dist[u]
                  for w in dist[s] if w!=s and dist[u][s]+dist[s][w]==dist[u][w])
            near(c['betweenness'],b/((n-1)*(n-2)))
            hub=inc[s]>median(inc.values()) and deg[s]>median(deg.values()) and 4*abs(inc[s]-deg[s])<total[s]
            violations=sum(deg[s]*total[w]<deg[w]*total[s] for w in out[s])
            flag=violations*10>3*deg[s]
            assert (a['hub_like'],a['candidato_unstable_dependency'],a['em_ciclo'])==(str(hub),str(flag),str(s in cyclic))
            near(a['dependencias_instaveis'],violations)
            if total[s]:near(a['instabilidade'],deg[s]/total[s])
            else:assert a['instabilidade']==''
            hubs+=hub;bad+=violations;unstable+=flag
        assert (hubs,bad,unstable)==tuple(int(r[k]) for k in ('hub_like_dependency','unstable_dependency_arestas','unstable_dependency_servicos'))
        checks.append(dict(versao=t,commit=r['commit'],modelo=m,nos=n,arestas=r['dependencias'],componentes=len(components),estado='OK'))
    save(A/'grafos.csv',checks)
    print('grafos',len(checks),sum(r['nos'] for r in checks))
def java():
    types=rows('metricas_por_classe')
    results=[]
    for t in tags:
        h=version(t)['commit']
        inv=read(FINAL/'arquitetura'/t/'servicos.csv')
        assert all(r['commit']==h and r['entrada']=='True' and 'True' in [r['docker'],r['compose'],r['amostra_k8s']] for r in inv)
        paths=set(git('ls-tree','-r','--name-only',h).splitlines())
        assert {x['servico'] for x in inv}=={p.split('/')[0] for p in paths if re.match(r'ts-[\w-]+-service/',p)}
        near(next(x['nms_total'] for x in rows('metricas_por_versao') if x['versao']==t and x['escopo']=='todos'),len(inv))
        group=[x for x in types if x['versao']==t]
        src=read_tree(h,[p for p in paths if production(p) in {x['servico'] for x in inv}])
        assert set(src)=={x['file'] for x in group}
        named=Counter();entities=Counter()
        for path,blob in src.items():
            z=clean(path,blob.decode('utf8','replace'))
            z=re.sub(r'"(?:\\.|[^"\\])*"|\'(?:\\.|[^\'\\])*\'','',z)
            named[path.split('/')[0]]+=len(re.findall(r'(?<!\.)\bclass\s+[A-Za-z_$][\w$]*',z))
            if re.search(r'@Entity\b',z):
                assert re.search(r'import\s+(?:javax|jakarta)\.persistence\.(?:Entity|\*)\s*;',z),path
                entities[path.split('/')[0]]+=len(re.findall(r'@Entity\b',z))
        records=[r for r in rows('metricas_por_servico')+rows('metricas_por_versao') if r['versao']==t and r['escopo']=='java']
        for r in records:
            s=r.get('servico')
            eligible=[x for x in group if x['type']=='class' and (not s or s==x['servico'])]
            near(r['ck_classes'],len(eligible))
            near(r['number_of_classes'],named[s] if s else sum(named.values()))
            near(r['number_of_entities'],entities[s] if s else sum(entities.values()))
            for k in ('wmc','dit','noc','cbo','rfc','lcom'):
                vals=sorted(int(x[k]) for x in eligible)
                n=len(vals);avg=sum(vals)/n
                stats=dict(soma=sum(vals),media=avg,min=vals[0],max=vals[-1],mediana=(vals[n//2]+vals[(n-1)//2])/2,
                    desvio_padrao=math.sqrt(sum((v-avg)**2 for v in vals)/n))
                for stat,num in stats.items():near(r['ck_'+k+'_'+stat],num)
        vrow=next(x for x in records if not x.get('servico'))
        near(vrow['ned_ned'],sum(x for x in named.values() if 5<=x<=20)/sum(named.values()))
        results.append(dict(versao=t,commit=h,servicos=len(inv),java=len(records)-1,arquivos=len(src),tipos=len(group),
            classes_ck=vrow['ck_classes'],nomeadas=sum(named.values()),jpa=sum(entities.values()),agregacoes=len(records)*36))
        print(t,results[-1]['arquivos'],flush=True)
    save(A/'java.csv',results)
if __name__=='__main__':
    graphs()
    java()

