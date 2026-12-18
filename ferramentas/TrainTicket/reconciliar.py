"""Compara linhas por chave natural, preservando a execução de origem."""
from validar_serie import *

BASE=ROOT/'documentacao/TrainTicket'/'auditoria'/'pilotos'
def assinatura(rows):
    data=sorted(json.dumps({k:v for k,v in r.items() if v},sort_keys=True) for r in rows)
    return hashlib.sha256(chr(10).join(data).encode()).hexdigest()

def reconcile(c,referencias=False):
    summary=[]
    diffs=[]
    for pilot in ['piloto_01/reexecucao','piloto_02','piloto_03']:
        prev=OUT/pilot/'consolidado'
        base=BASE/pilot.split('/')[0]
        if referencias or not prev.exists():prev=base
        ref=json.loads((base/'assinaturas.json').read_text())
        vs=set(ref['versoes'])
        assert vs
        for name,keys in TABLES.items():
            def index(folder):
                result={}
                for r in read(folder/(name+'.csv')):
                    if r['versao'] not in vs or r.get('versao_anterior') and r['versao_anterior'] not in vs:continue
                    k=tuple(r[z] for z in ('escopo',*keys))
                    assert k not in result
                    result[k]=r
                return result
            new=index(c)
            if prev==base and name!='cobertura':
                assert assinatura(new.values())==ref[name],(pilot,name,'divergência com piloto')
                summary.append(dict(piloto=pilot,tabela=name,versoes='|'.join(t for t in tags if t in vs),anterior=ref[name+'_n'],atual=len(new),diferencas_campos=0))
                continue
            old=index(prev)
            assert assinatura(old.values())==ref[name]
            n=0
            for k in sorted(old.keys()|new.keys()):
                a,b=old.get(k,{}),new.get(k,{})
                for field in sorted(a.keys()|b.keys()):
                    x,y=a.get(field,''),b.get(field,'')
                    if x==y:continue
                    if x and y:
                        try:
                            if math.isclose(float(x),float(y),rel_tol=1e-12,abs_tol=1e-14):continue
                        except ValueError:pass
                    diffs.append(dict(piloto=pilot,tabela=name,chave='|'.join(k),coluna=field,anterior=x,atual=y))
                    n+=1
            summary.append(dict(piloto=pilot,tabela=name,versoes='|'.join(t for t in tags if t in vs),
                anterior=len(old),atual=len(new),diferencas_campos=n))
            if n:print(pilot,name,n,flush=True)
    save(c/'reconciliacao_pilotos.csv',summary)
    save((c if referencias else P)/'diferencas_pilotos.csv',diffs)
    return diffs
def package_series():
    from consolidacao.tabelas import package
    c=P/'consolidado'
    if c.exists():c.rename(P/('consolidado_'+str(time.time_ns())))
    package([R/t for t in tags]+[P/'historico'/t for t in tags[1:]],c)
    checks=verify_tables(c)
    save(c/'validacao_consolidacao.csv',checks)
    reconcile(c)
def verify_published():
    """Reconstitui a projeção pré-enriquecimento para conferir as assinaturas dos pilotos."""
    c=ROOT/'resultados/TrainTicket/consolidado'
    stage=P/'verificar_pilotos'
    stage.mkdir(parents=True,exist_ok=True)
    for table in TABLES:
        src=c/(table.replace('arquitetura_por_', 'arquitetura_modelos_por_')+'.csv')
        drop=set()
        if table=='cobertura':
            src=BASE.parent/'anterior/cobertura.csv'
        elif table=='arquitetura_por_versao':
            drop={'isolados','eigenvector_status'}
        elif table in ('metricas_por_versao','metricas_por_servico','metricas_por_classe'):
            drop={'ordem_versao','data','publicacao_utc'}
        elif table.startswith('metricas_'):
            drop={'ordem_intervalo'}
            if table!='metricas_por_intervalo':
                drop.update(('duracao_dias','commits_repositorio'))
            if table=='metricas_por_commit':
                drop.update(('commit_release','bot_conhecido','quantidade_servicos','adicionadas','removidas'))
            else:
                drop.update(('commit','data','crescimento_loc_anterior','crescimento_loc_atual','crescimento_variacao_loc','crescimento_service_growth_rate'))
        save(stage/(table+'.csv'),[{k:v for k,v in r.items() if k not in drop} for r in read(src)])
    diffs=reconcile(stage,referencias=True)
    assert read(stage/'reconciliacao_pilotos.csv')==read(c/'reconciliacao_pilotos.csv')
    assert not any(r['tabela']!='cobertura' for r in diffs)
    print('Reconciliação publicada conferida nos três pilotos.')

if __name__=='__main__':
    if sys.argv[1:]==['--publicados']:verify_published()
    else:package_series()
