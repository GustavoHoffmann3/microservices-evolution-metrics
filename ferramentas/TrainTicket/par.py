"""Executa um par consecutivo aprovado. Registra tempo de parede por função."""
from base import OUT, version, CFG
import executar as ex
import json, time, sys, subprocess, concurrent.futures
from collections import Counter
from pathlib import Path

from base import VERS,git
import argparse,re
cli=argparse.ArgumentParser()
cli.add_argument('pasta')
cli.add_argument('final',choices=list(VERS)[1:])
cli.add_argument('etapa',nargs='?',choices=['inicio','fim','intervalo'])
args=cli.parse_args()
if not re.fullmatch('[A-Za-z0-9_-]+',args.pasta):cli.error('pasta inválida')
P=OUT/args.pasta
i=list(VERS).index(args.final)
TAGS=list(VERS)[i-1:i+1]
HASHES=[version(t)['commit'] for t in TAGS]
assert HASHES[0]!=HASHES[1] and git('merge-base',*HASHES)==HASHES[0]
def run(key):
    vs=[version(t) for t in TAGS]
    if [v['commit'] for v in vs]!=HASHES:
        raise ValueError('Divergência de versão')
    dest=P/key
    dest.mkdir(parents=True,exist_ok=False)
    v=vs[0 if key==TAGS[0] else 1]
    meta={k:v[k] for k in ('commit','data','publicacao_utc')}
    meta.update(versao=v['id'],intervalo=key=='intervalo',ferramentas=CFG['ferramentas'])
    (dest/'metadados.json').write_text(json.dumps(meta,indent=2),'utf8')
    times=Counter()
    def wrap(label,fn):
        def call(*args,**kwargs):
            start=time.perf_counter()
            try:
                return fn(*args,**kwargs)
            except Exception as err:
                with (P/(key+'.erros')).open('a',encoding='utf8') as f:
                    print(label,type(err).__name__,str(err)[:200],file=f)
                raise
            finally:
                times[label]+=time.perf_counter()-start
        return call
    for name in ('inventory','structure','measure','loc','scan','models','architectural','centrality','independence','other_routes','age','interval','classify'):
        setattr(ex,name,wrap(name,getattr(ex,name)))
    start=time.perf_counter()
    try:
        if key=='intervalo':
            ex.run_interval(*vs,dest)
        else:
            ex.snapshot(v,dest,{})
    finally:
        times['total']=time.perf_counter()-start
        (P/(key+'.tempos.json')).write_text(json.dumps(times,indent=2),'utf8')


if __name__=='__main__':
    P.mkdir(parents=True,exist_ok=True)
    if args.etapa:
        key=dict(inicio=TAGS[0],fim=TAGS[1],intervalo='intervalo')[args.etapa]
        if key not in TAGS+['intervalo']:
            raise ValueError(key)
        run(key)
    else:
        def child(k):
            with (P/(k+'.log')).open('x') as log:
                return subprocess.call([sys.executable,'-B',__file__,args.pasta,args.final,dict(zip(TAGS+['intervalo'],['inicio','fim','intervalo']))[k]],stdout=log,stderr=log)
        with concurrent.futures.ThreadPoolExecutor(3) as pool:
            codes=list(pool.map(child,TAGS+['intervalo']))
        print(codes)
        sys.exit(int(any(codes)))


