"""Contraprovas por arquivo e contexto de ts-common sem atribuir seus valores aos serviços."""
from serie_git import *
from granularidade.medir import structure,loc
from arquitetura.evidencias import clean
import tempfile
def sample(t):
    v=version(t)
    h=v['commit']
    context=dict(versao=t,commit=h)
    paths=git('ls-tree','-r','--name-only',h).splitlines()
    common=[p for p in paths if production(p)=='ts-common']
    result=dict(context,arquivos=len(common),loc=None,classes=None,estado='sem fontes elegíveis')
    if common:
        with tempfile.TemporaryDirectory(dir=P) as work:
            w=Path(work)
            for p,z in read_tree(h,common).items():
                (w/p).parent.mkdir(parents=True,exist_ok=True)
                (w/p).write_bytes(z)
            stats,_=structure(w,'ts-common',w)
            result.update(loc=loc(w/'ts-common','java'),classes=stats['number_of_classes'],estado='complementar')
    choice=[p for p in paths if production(p) in ('ts-order-service','ts-station-service','ts-admin-basic-info-service') and
        p.endswith(('/Order.java','/Station.java','/PriceInfo.java','/OrderController.java'))]
    files=[]
    for p,z in read_tree(h,choice).items():
        data=clean(p,z.decode('utf8','replace'))
        lines=data.splitlines()
        classes=re.findall(r'\bclass\s+(\w+)',data)
        # Candidatos manuais. RequestMapping de classe não é somado.
        mappings=[i for i,l in enumerate(lines,1) if re.search(r'@(Get|Post|Delete|Put|Patch)Mapping\b',l)]
        files.append(dict(context,arquivo=p,servico=p.split('/')[0],linhas_sem_brancos_comentarios=sum(bool(x.strip()) for x in lines),
            classes='|'.join(classes),mapeamentos_especificos='|'.join(map(str,mappings)),
            entidade=bool(re.search(r'@Entity\b',data)),documento=bool(re.search(r'@Document\b',data))))
    return result,files
if __name__=='__main__':
    stats=[];files=[]
    for t in tags:
        row,items=sample(t)
        print(t,row['loc'],row['classes'],len(items),flush=True)
        stats.append(row);files.extend(items)
        save(P/'biblioteca.csv',stats)
        save(P/'amostras.csv',files)

