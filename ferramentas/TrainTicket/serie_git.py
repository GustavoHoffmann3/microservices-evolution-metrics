from lote import *
from evolucao.historico import interval,growth
from consolidacao.tabelas import save,coverage
from csv import DictReader
def read(p):
    if not p.exists():return []
    with p.open(encoding='utf-8-sig') as f:return list(DictReader(f,delimiter=';'))
def pair(a,b,sc):
    from base import inventory
    v,w=version(a),version(b)
    h,k=v['commit'],w['commit']
    dest=P/'intervalos'/b
    d=dest/sc
    d.mkdir(parents=True,exist_ok=True)
    def pop(x):
        inv=inventory(x)
        assert all(r['estado']=='confirmado estaticamente' for r in inv)
        return {r['servico'] for r in inv if sc!='java' or x['evidencias'][r['servico']]['linguagem']=='Java'}
    first,last=pop(v),pop(w)
    meta=dict(data_anterior=v['data'],data_final=w['data'],versao_anterior=a,versao=b,commit_anterior=h,commit_final=k,escopo=sc)
    marker=d/'ok.json'
    key=digest(sources()+[Path(__file__)])
    if marker.exists():
        prev=json.loads(marker.read_text())
        assert prev['key']==key and prev['csv']==digest(d.glob('*.csv'))
        return
    start=time.perf_counter()
    tables=interval(REPO,h,k,first,last,sc)
    for name,table in tables.items():save(d/(name+'.csv'),table,meta)
    (dest/'metadados.json').write_text(json.dumps(dict(versao=b,commit=k,commit_anterior=h,intervalo=True)),'utf8')
    marker.write_text(json.dumps(dict(key=key,csv=digest(d.glob('*.csv')),tempo=time.perf_counter()-start)))
    print(b,sc,tables['metricas_por_intervalo'],flush=True)
def complete(a,b,sc):
    d=P/'intervalos'/b/sc
    target=P/'historico'/b
    target.mkdir(parents=True,exist_ok=True)
    import shutil
    shutil.copyfile(d.parent/'metadados.json',target/'metadados.json')
    for p in d.glob('*.csv'):
        (target/sc).mkdir(exist_ok=True)
        shutil.copyfile(p,target/sc/p.name)
    def sizes(t):
        return {r['servico']:int(r['loc']) for r in read(P/t/sc/'metricas_por_servico.csv')}
    x,y=sizes(a),sizes(b)
    rows=read(d/'metricas_servico_por_intervalo.csv')
    assert {r['servico'] for r in rows}==x.keys()|y.keys()
    common=x.keys()&y.keys()
    for r in rows:
        s=r['servico']
        if s in common:r['service_growth_rate']=growth(x[s],y[s])
        else:assert not r.get('number_of_commits')
    save(target/sc/'metricas_servico_por_intervalo.csv',rows)
    total=read(d/'metricas_por_intervalo.csv')[0]
    meta={k:total[k] for k in list(total)[:8]}
    cov=[]
    for i in (21,22,23,24,25,27,28,29):
        row=coverage(i,common,{s for s in common if x[s]} if i==29 else common,sc,'serviços persistentes')
        if not int(total['commits_servicos']) and i in (23,27,28):
            row.update(situacao='Extraída parcialmente' if i==23 else 'Não aplicável',observacao='Jaccard indefinido' if i==23 else 'Sem commits elegíveis')
        cov.append(row)
    save(target/sc/'cobertura.csv',cov,meta)
if __name__=='__main__':
    for a,b in zip(tags,tags[1:]):
        for sc in SCOPES:pair(a,b,sc)

