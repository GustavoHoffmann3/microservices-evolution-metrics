"""Controles independentes de serviços, ligações e idade. Evidência sem segredos."""
from validar_serie import *
from arquitetura.evidencias import clean
from fontes import extract
def check(t):
    v=version(t)
    h=v['commit']
    raw=extract(v)
    meta=dict(versao=t,commit=h)
    refs=[]
    inv={r['servico']:r for r in read(DOC/t/'servicos.csv')}
    assert set(inv)==set(v['microsservicos_candidatos'])
    paths=set(git('ls-tree','-r','--name-only',h).splitlines())
    for s,r in inv.items():
        assert r['fonte'] in paths and r['entrada']=='True'
        assert any(production(p,'multilingue')==s for p in paths)
        assert ('True'==r['docker'])==(s+'/Dockerfile' in paths)
    graph=nx.read_graphml(R/t/'funcional.graphml')
    # Amostra de chamadas por dependência. Checar literal e invocação no contexto.
    for s in ['ts-seat-service','ts-travel-service','ts-travel2-service','ts-voucher-service','ts-rebook-service']:
        if s not in inv:continue
        for p,z in raw.items():
            if production(p,'multilingue')!=s:continue
            lines=clean(p,z).splitlines()
            for i,line in enumerate(lines):
                for dest in re.findall(r'(?:https?://|getServiceUrl\(\s*["\x27])(ts-[a-z0-9-]+-service)\b',line):
                    if dest==s:continue
                    call=next((j+1 for j in sorted(range(max(i-3,0),min(i+16,len(lines))),key=lambda k:abs(k-i))
                        if re.search(r'exchange\(|urlopen\(|getForObject\(|getForEntity\(|postForEntity\(',lines[j])),None)
                    refs.append(dict(**meta,origem=s,destino=dest,arquivo=p,linha=i+1,chamada_proxima=call,
                        consta_grafo=graph.has_edge(s,dest),observacao='proximidade é triagem, não estabelece fluxo'))
    # Auditoria de blame com agrupamento por commit e arquivo, sem usar autor.
    samples=[]
    for sc,s in [('java','ts-order-service'),('multilingue','ts-voucher-service'),('multilingue','ts-ticket-office-service')]:
        if s not in inv:continue
        dates={}
        counts=Counter()
        for p in sorted(p for p in paths if production(p,sc)==s):
            for l in git('blame','--porcelain',h,'--',p).split('\n'):
                if re.match(r'^[a-f0-9]{40} ',l):key=l.split()[0]
                elif l.startswith('committer-time '):dates[key]=int(l.split()[1])
                elif l.startswith('\t'):counts[key]+=1
        n=sum(counts.values())
        now=datetime.fromisoformat(v['data']).timestamp()
        mean=(now-sum(dates[k]*w for k,w in counts.items())/n)/86400
        rec=next(x for x in read(R/t/sc/'metricas_por_servico.csv') if x['servico']==s)
        assert math.isclose(mean,float(rec['idade_code_age_medio']),abs_tol=1e-9) and int(rec['idade_linhas_analisadas'])==n
        samples.append(dict(**meta,servico=s,escopo=sc,linhas=n,media_git=mean,media_extrator=rec['idade_code_age_medio']))
    return refs,samples
if __name__=='__main__':
    for t in tags:
        if not (P/(t+'.rev')).exists():continue
        d=P/'amostra_git'/t
        if (d/'idades.csv').exists() and (d/'controle.txt').read_text()==digest([Path(__file__),P/(t+'.rev')]):continue
        links,ages=check(t)
        print(t,len(links),len(ages),Counter((r['origem'],r['destino']) for r in links if not r['consta_grafo']),flush=True)
        save(d/'chamadas.csv',links)
        save(d/'idades.csv',ages)
        (d/'controle.txt').write_text(digest([Path(__file__),P/(t+'.rev')]))

