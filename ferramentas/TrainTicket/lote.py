"""Fotografias isoladas e retomáveis. Cada tarefa preserva tentativas anteriores."""
from base import *
import concurrent.futures as cf,hashlib,time,os
P=OUT/'extracao_completa'
tags=list(VERS)
def digest(paths):
    h=hashlib.sha256()
    for p in sorted(paths):
        h.update(p.name.encode());h.update(p.read_bytes())
    return h.hexdigest()
def sources():
    return [ROOT/'configuracoes/TrainTicket.json',CK,JP,Path(__file__)]+[HERE/f for f in ('par.py','base.py','executar.py')]+[p for d in ('ck','arquitetura','centrality','granularidade','evolucao','consolidacao') for p in (HERE/d).glob('*.py')]
def job(t):
    marker=P/(t+'.ok')
    def signature():
        return digest(sources())+':'+digest((P/t).rglob('*.csv'))
    if marker.exists() and marker.read_text()==signature():return 0
    if (P/t).exists() or (P/(t+'.log')).exists():
        backup=P/'anteriores'/str(time.time_ns())
        backup.mkdir(parents=True)
        for path in [P/t,*P.glob(t+'.log'),marker,P/(t+'.tempos.json'),P/(t+'.erros')]:
            if path.exists():path.rename(backup/path.name)
    with (P/(t+'.log')).open('x') as log:
        status=sp.call([sys.executable,'-B',__file__,t],stdout=log,stderr=log)
    if not status and not (P/t/'falhas.csv').exists():
        marker.write_text(signature())
    else:status=1
    print(t,status,flush=True)
    return status
if __name__=='__main__':
    if len(sys.argv)>1:
        t=sys.argv[1]
        sys.argv=[__file__,P.name,t if t!=tags[0] else tags[1]]
        import par
        par.run(t)
    else:
        P.mkdir(parents=True,exist_ok=True)
        h=[version(t)['commit'] for t in tags]
        assert len(set(h))==len(tags) and all(git('merge-base',a,b)==a for a,b in zip(h,h[1:]))
        with cf.ThreadPoolExecutor(4) as pool:
            results=list(pool.map(job,tags))
        sys.exit(int(any(results)))
