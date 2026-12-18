"""Uma versão ou um intervalo por chamada. Nunca altera o checkout."""
import argparse
import subprocess
import json
import tempfile
from datetime import datetime
from pathlib import Path
import networkx as nx
from base import CFG, REPO, OUT, VERS, SCOPES, version, inventory, git, production, read_tree
from arquitetura.evidencias import scan, reviewed, independence
from arquitetura.modelos import architectural, classify
from centrality.grafos import centrality, models
from ck.medir import aggregate, measure
from granularidade.medir import structure, loc, ned, opn, other_routes
from evolucao.historico import age, interval
from consolidacao.tabelas import save, coverage

CK_NAMES=['wmc','dit','noc','cbo','rfc','lcom']


def snapshot(v,out,review,subset=None):
    sha=v['commit']
    meta=dict(versao=v['id'],commit=sha,escopo='todos')
    inv=inventory(v,subset)
    save(out/'inventario.csv',inv,meta)
    services={x['servico'] for x in inv if x['entrada'] and x['estado'].startswith('confirmado')}
    if not services:
        raise ValueError('Inventário sem serviços confirmados')
    java={s for s in services if v['evidencias'][s]['linguagem']=='Java'}
    paths=git('ls-tree','-r','--name-only',sha).splitlines()
    groups={s:[] for s in services|{'ts-common'}}
    configs=[]
    for p in paths:
        module=production(p,'multilingue')
        if module in groups:
            groups[module].append(p)
        elif p.split('/')[0] in groups and (p.endswith('/pom.xml') or '/src/main/resources/application' in p and p.endswith(('.yml','.yaml','.properties'))):
            configs.append(p)
        elif p=='ts-ui-dashboard/nginx.conf':
            configs.append(p)
    evidence=[]
    endpoints=[]
    failures=[]
    raw=read_tree(sha,configs+[p for files in groups.values() for p in files])
    for p,data in raw.items():
        if p.endswith(('.py','.go','.js')):
            try:
                for number,kind in other_routes(p,data.decode('utf-8-sig')):
                    endpoints.append(dict(servico=p.split('/')[0],arquivo=p,linha=number,origem=kind))
            except (SyntaxError,UnicodeError) as exc:
                failures.append(dict(servico=p.split('/')[0],etapa='REST',erro=type(exc).__name__))
        evidence.extend(scan(p.split('/')[0],p,data.decode('utf8','replace'),services))
    if review and review.get('commit')!=sha:
        raise ValueError('Revisão para outra versão')
    for rejected in review.get('descartadas',[]):
        hits=[r for r in evidence if all(r[k]==rejected[k] for k in ('arquivo','linha','destino','tipo'))]
        if not hits or not rejected.get('motivo'):
            raise ValueError('Descarte sem vínculo ou motivo')
        for r in hits:
            r.update(estado='descartada',motivo=rejected['motivo'])
    evidence.extend(reviewed(review.get('arestas',[]),services|{'ts-ui-dashboard'},sha))
    save(out/'evidencias.csv',evidence,meta)
    save(out/'rotas_para_revisao.csv',endpoints,meta)
    graphs=models(services,evidence,review.get('dashboard',False))
    arch=architectural(graphs)
    graph_ok=review.get('grafo_validado') is True and len(services)==len(inv)
    coverage_rows=[]
    def cover(numbers,eligible,done,scope,reason=''):
        for n in numbers:
            coverage_rows.append(coverage(n,eligible,done,scope,reason))
    cover([15],{x['servico'] for x in inv},services,'todos')
    main={s:dict(servico=s) for s in sorted(services)}
    summary={'nms_total':len(services) if len(services)==len(inv) else None}
    for name,g in graphs.items():
        nx.write_graphml(g,out/(name+'.graphml'))
        context=dict(meta,modelo=name,estado_grafo='revisado' if graph_ok else 'parcial')
        a=arch[name]
        save(out/name/'arquitetura_por_versao.csv',[a['resumo']],context)
        save(out/name/'arquitetura_por_servico.csv',a['servicos'],context)
        (out/(name+'.json')).write_text(json.dumps(a,indent=2),'utf8')
        cent=centrality(g)
        save(out/name/'centrality.csv',cent,context)
        reason='grafo revisado' if graph_ok else 'grafo parcial, sem validação de cobertura'
        cover(range(7,12),set(g),{r['servico'] for r in cent},name,reason)
        cover([12],set(g),{r['servico'] for r in cent if r['eigenvector'] is not None},name,reason)
        if graph_ok and cent and cent[0]['eigenvector_status']=='não aplicável':
            coverage_rows[-1].update(situacao='Não aplicável',observacao='Sem conexão forte')
        if cent and cent[0]['eigenvector_status']=='não convergiu':
            coverage_rows[-1].update(situacao='Falha de extração',observacao='Não convergiu')
        cover([30,31,32,33,34,37,39,42],set(g),set(g),name,reason)
        if name=='arquitetural':
            summary.update({'arq_'+k:z for k,z in a['resumo'].items()})
            for r in a['servicos']:
                main[r['servico']].update({'arq_'+k:z for k,z in r.items() if k!='servico'})
        if name in ('arquitetural','completo'):
            label='funcional' if name=='arquitetural' else name
            for r in cent:
                main[r['servico']].update({'centralidade_'+label+'_'+k:z for k,z in r.items() if k!='servico'})
    summary['estado_grafo']='revisado' if graph_ok else 'parcial'
    cover([13],services,set(),'temporal','Requer série e validação independente')
    coverage_rows[-1]['situacao']='Pendente'
    if not graph_ok:
        for row in coverage_rows:
            if row['observacao'].startswith('grafo parcial') and row['analisados']:
                row['situacao']='Extraída parcialmente'
    verified=set(review.get('dados_revisados',[])) & services
    records=review.get('dados',[])
    if any(r.get('servico') not in services for r in records):
        raise ValueError('Serviço de dados desconhecido')
    save(out/'dados_revisados.csv',[{k:r.get(k) for k in ('tipo','servico','id','direto','proprietario','evidencia','validado')} for r in records],meta)
    ds=independence(records,verified==services and len(inv)==len(services))
    summary.update({'dados_'+k:z for k,z in ds.items()})
    cover([38,40,41],services,verified,'todos','ver estados de evidência')
    save(out/'metricas_por_servico.csv',list(main.values()),meta)
    save(out/'metricas_por_versao.csv',[summary],meta)
    classes=[]
    rows={sc:{} for sc in SCOPES}
    def attempt(s,label,fn):
        try:
            return fn()
        except Exception as exc:
            failures.append(dict(servico=s,etapa=label,erro=type(exc).__name__))
            return None
    with tempfile.TemporaryDirectory(dir=out) as tmp:
        work=Path(tmp)
        for s in sorted(services):
            if not groups[s]:
                failures.append(dict(servico=s,etapa='fontes',erro='sem arquivos elegíveis'))
                continue
            root=work/s
            for p in groups[s]+(groups['ts-common'] if s in java else []):
                target=root/p
                target.parent.mkdir(parents=True,exist_ok=True)
                target.write_bytes(raw[p])
            for sc in SCOPES:
                if sc=='java' and s not in java:
                    continue
                values=rows[sc][s]=dict(servico=s)
                values['loc']=attempt(s,'cloc '+sc,lambda:loc(root/s,sc))
                stats=attempt(s,'blame',lambda:age(REPO,sha,groups[s]))
                if stats:
                    values.update({'idade_'+k:z for k,z in stats.items()})
            if s in java:
                values=rows['java'][s]
                info=attempt(s,'JavaParser',lambda:structure(root,s,work))
                if info:
                    values.update(info[0])
                    save(out/'estrutura'/f'{s}.csv',[dict(tipo=k,origem=p,elemento=n) for k,p,n in info[1]],
                         dict(meta,escopo='java',servico=s))
                result=attempt(s,'CK',lambda:measure(root,s,out/'ck'/s))
                if result:
                    classes.extend(result)
                    values.update({'ck_'+k:z for k,z in aggregate(result).items()})
    jm=dict(meta,escopo='java')
    save(out/'java/metricas_por_classe.csv',classes,jm)
    for sc,records in rows.items():
        pop=java if sc=='java' else services
        ctx=dict(meta,escopo=sc)
        for n,key in ((14,'loc'),(26,'idade_code_age_medio')):
            cover([n],pop,{s for s,r in records.items() if r.get(key) is not None},sc)
        sizes=[records.get(s,{}).get('loc') for s in pop]
        total=dict(loc_total=sum(sizes) if sizes and None not in sizes else None)
        count=sum(r.get('idade_linhas_analisadas',0) for r in records.values())
        total['idade_code_age_medio_ponderado']=sum(r['idade_linhas_analisadas']*r['idade_code_age_medio']
            for r in records.values() if r.get('idade_linhas_analisadas'))/count if count and all(
                'idade_linhas_analisadas' in records.get(s,{}) for s in pop) else None
        if sc=='java':
            if all('ck_classes' in records.get(s,{}) for s in pop):
                total.update({'ck_'+k:z for k,z in aggregate(classes).items()})
            for key,name in [('number_of_classes','number_of_classes'),('number_of_entities','number_of_entities'),('wsic_rest','total_rest')]:
                if pop and all(records.get(s,{}).get(key) is not None for s in pop):
                    total[name]=sum(records[s][key] for s in pop)
            total['ned_ned']=ned([records.get(s,{}).get('number_of_classes') for s in pop])
            total['opn_rest_provisorio']=opn([records.get(s,{}).get('wsic_rest') for s in pop])
            for nums,key in [(range(1,7),'ck_classes'),([16,17],'wsic_rest'),([18,19],'number_of_classes'),([20],'number_of_entities')]:
                done={s for s,r in records.items() if r.get(key) is not None}
                cover(nums,pop,done,sc,'OPN provisória, cobertura de entradas' if 17 in nums else '')
            extra=review.get('rest_revisado',{})
            if not set(extra)<=services-java or any(not isinstance(x,list) or not all(isinstance(y,str) and y for y in x) for x in extra.values()):
                raise ValueError('Operações revisadas inválidas')
            if extra:
                save(out/'rest_complementar.csv',[dict(servico=s,wsic_rest=len(set(ops))) for s,ops in extra.items()],dict(meta,escopo='outros frameworks'))
            cover([16],services-java,set(extra),'outros frameworks','revisar evidências por operação')
            cover([17],services-java,set(),'outros frameworks','OPN comparável apenas Java')
            eligible_rows=[dict(servico=s,loc=r.get('loc'),classes=r.get('number_of_classes'),
                wsic=r.get('wsic_rest'),wmc_total=r.get('ck_wmc_soma'),wmc_medio=r.get('ck_wmc_media'),
                lcom_medio=r.get('ck_lcom_media'),grau_total=main[s]['arq_degree_total'])
                for s,r in records.items()]
            compatible=all(r['classes']==records[r['servico']].get('ck_classes') for r in eligible_rows)
            smells=classify(eligible_rows) if compatible and graph_ok and len(records)==len(pop) else None
            if smells:
                limits,candidates=smells
                save(out/sc/'candidatos_granularidade.csv',candidates,dict(ctx,estado='experimental'))
                save(out/sc/'limiares_granularidade.csv',[dict(metrica=k,**z) for k,z in limits.items()],ctx)
            cover([35,36],pop,pop if smells else set(),sc,'candidatos experimentais na população Java')
        save(out/sc/'metricas_por_versao.csv',[total],ctx)
        save(out/sc/'metricas_por_servico.csv',list(records.values()),ctx,('servico',))
    save(out/'cobertura.csv',coverage_rows,meta)
    save(out/'falhas.csv',failures,meta)


def run_interval(a,b,out):
    confirmed={v['id']:{r['servico'] for r in inventory(v) if r['estado'].startswith('confirmado')} for v in (a,b)}
    for sc in SCOPES:
        def population(v):
            return {s for s in confirmed[v['id']] if sc!='java' or v['evidencias'][s]['linguagem']=='Java'}
        first,last=population(a),population(b)
        if any(len(confirmed[v['id']])!=len(v['microsservicos_candidatos']) for v in (a,b)):
            raise ValueError('Revisar inventário antes do intervalo para evitar falsas remoções')
        def sizes(v,pop):
            paths=git('ls-tree','-r','--name-only',v['commit']).splitlines()
            selected=[p for p in paths if production(p,sc) in pop]
            with tempfile.TemporaryDirectory(dir=out) as t:
                for p,data in read_tree(v['commit'],selected).items():
                    path=Path(t)/p
                    path.parent.mkdir(parents=True,exist_ok=True)
                    path.write_bytes(data)
                values={}
                for s in pop:
                    try:
                        values[s]=loc(Path(t)/s,sc) if (Path(t)/s).exists() else None
                    except (OSError,ValueError,RuntimeError,subprocess.SubprocessError) as exc:
                        values[s]=None
                        failures.append(dict(servico=s,versao=v['id'],erro=type(exc).__name__))
                return values
        failures=[]
        begin,end=sizes(a,first),sizes(b,last)
        tables=interval(REPO,a['commit'],b['commit'],first,last,sc,begin,end)
        ctx=dict(data_anterior=a['data'],data_final=b['data'],versao_anterior=a['id'],versao=b['id'],commit_anterior=a['commit'],
                 commit_final=b['commit'],escopo=sc)
        save(out/sc/'falhas_loc.csv',failures,ctx)
        for name,table in tables.items():
            save(out/sc/(name+'.csv'),table,ctx)
        common=first&last
        growth={r['servico'] for r in tables['metricas_servico_por_intervalo'] if r.get('service_growth_rate') is not None}
        save(out/sc/'cobertura.csv',[coverage(n,common,growth if n==29 else common,sc,
             'serviços persistentes, ver eventos e denominadores do intervalo') for n in (21,22,23,24,25,27,28,29)],ctx)


if __name__=='__main__':
    cli=argparse.ArgumentParser()
    cli.add_argument('versao',choices=VERS)
    cli.add_argument('--intervalo',action='store_true')
    cli.add_argument('--revisao',type=Path)
    args=cli.parse_args()
    v=version(args.versao)
    out=OUT/(datetime.now().strftime('%Y%m%d-%H%M%S-%f')+'-'+v['id'])
    out.mkdir(parents=True)
    print(out)
    index=v['ordem']-1
    if args.intervalo and not index:
        cli.error('Primeira versão sem intervalo')
    (out/'metadados.json').write_text(json.dumps(dict(commit=v['commit'],versao=v['id'],
        data=v['data'],publicacao=v['publicacao_utc'],ferramentas=CFG['ferramentas'],
        intervalo=args.intervalo),indent=2),'utf8')
    if args.intervalo:
        run_interval(version(list(VERS)[index-1]),v,out)
    else:
        snapshot(v,out,json.loads(args.revisao.read_text('utf-8-sig')) if args.revisao else {})

