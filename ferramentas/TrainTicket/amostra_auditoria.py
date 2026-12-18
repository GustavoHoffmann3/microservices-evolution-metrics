from auditoria_final import *
from ck.medir import measure
from granularidade.medir import structure
import tempfile
def sample():
    result=[]
    for t in ('0.0.1','0.1.0','v0.2.1','v1.0.0','HEAD'):
        h=version(t)['commit']
        paths=git('ls-tree','-r','--name-only',h).splitlines()
        for s in ['ts-order-service','ts-travel-service','ts-ticket-office-service','ts-voucher-service','ts-news-service','ts-avatar-service']:
            src=[p for p in paths if production(p,'multilingue')==s]
            if not src:continue
            java=any(x.endswith('.java') for x in src)
            with tempfile.TemporaryDirectory() as tmp:
                w=Path(tmp);root=w/'src'
                if java:src+=[p for p in paths if production(p)=='ts-common']
                for p,z in read_tree(h,src).items():
                    file=root/(p+'.js' if p.endswith('/bin/www') else p)
                    file.parent.mkdir(parents=True,exist_ok=True);file.write_bytes(z)
                raw=json.loads(sp.check_output(['cloc',root/s,'--by-file','--include-lang=Java,Python,Go,JavaScript','--json','--quiet'],env=dict(os.environ,LC_ALL='C',LANG='C',LC_CTYPE='C')))
                n=sum(v['code'] for k,v in raw.items() if k not in ('header','SUM'))
                item=dict(versao=t,commit=h,servico=s,loc=n)
                for r in rows('metricas_por_servico'):
                    if r['versao']==t and r['servico']==s and r['escopo'] in SCOPES:near(r['loc'],n)
                if java:
                    old=[r for r in rows('metricas_por_classe') if r['versao']==t and r['servico']==s]
                    new=measure(root,s,w/'out')
                    def index(rs):return sorted(tuple(str(x[k]) for k in ('file','class','type','cbo','wmc','rfc','lcom','noc','dit')) for x in rs)
                    assert index(new)==index(old)
                    st,_=structure(root,s,w)
                    rec=next(r for r in rows('metricas_por_servico') if r['versao']==t and r['servico']==s and r['escopo']=='java')
                    for k in ('number_of_classes','number_of_entities','wsic_rest'):near(st[k],rec[k])
                    item.update(tipos=len(old),wsic=st['wsic_rest'])
                print(t,s,n,flush=True)
                result.append(item)
    save(A/'reamostragem.csv',result)
if __name__=='__main__':sample()
