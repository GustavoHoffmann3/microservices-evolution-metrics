from base import VERS,git,read_tree
from fontes import extract,read
from consolidacao.tabelas import save
from collections import Counter
from arquitetura.modelos import classify
import re

def check(v,src,doc):
    tag=v['id']
    meta=dict(versao=tag,commit=v['commit'])
    raw=extract(v)
    types=read(src/'java/metricas_por_classe.csv')
    rows=[]
    parsed=[]
    for file in (src/'estrutura').glob('*.csv'):
        parsed.extend(read(file))
    keys=Counter((r['origem'].replace('\\','/'),r['elemento']) for r in parsed if r['tipo']=='class')
    for r in types:
        k=r['file'],re.split(r'[.$]',r['class'])[-1]
        match=keys[k]>0
        if match:keys[k]-=1
        rows.append(dict(arquivo=k[0],classe=r['class'],tipo=r['type'],nomeada=match,agregada=r['type']=='class',
                         justificativa={'class':'classe ordinária','innerclass':'interna nomeada','anonymous':'sem nome','enum':'enum','interface':'interface'}.get(r['type'],'rever')))
    print(tag,Counter((r['tipo'],r['nomeada']) for r in rows),sum(keys.values()))
    save(doc/'correspondencia.csv',rows,meta)
    shared=[p for p in raw if p.startswith('ts-common/') and re.search(r'@Entity\b|@Document\b|JdbcTemplate|extends \w+Repository',raw[p])]
    deps=[]
    for p,d in raw.items():
        if p.endswith('/pom.xml'):
            for mod in re.findall(r'<artifactId>(ts-[^<]+)</artifactId>',re.sub(r'<!--.*?-->','',d,flags=re.S)):
                if mod!=p.split('/')[0]:deps.append(dict(pom=p,modulo=mod))
    save(doc/'modulos.csv',deps,meta)
    print('shared',shared,Counter(r['modulo'] for r in deps))
    configs=[]
    paths=git('ls-tree','-r','--name-only',v['commit']).splitlines()
    files=read_tree(v['commit'],[p for p in paths if ('compose' in p or p.startswith('deployment/') or '/application' in p) and p.endswith(('.yml','.yaml','.sample','.properties'))])
    for s in ('order','price','route','station-food','wait-order'):
        for p,b in files.items():
            for i,line in enumerate(b.decode('utf8','replace').splitlines(),1):
                for token in re.findall(r'\b'+s.upper().replace('-','_')+r'_MYSQL_(?:HOST|PORT|DATABASE)\b',line):
                    configs.append(dict(servico=s,arquivo=p,linha=i,variavel=token))
    save(doc/'substituicoes.csv',configs,meta)
    print('substituições externas',set(r['arquivo'] for r in configs if '/application' not in r['arquivo']))
    return raw,types

def sensitivity(inputs,ck,doc,tag):
    results=[]
    for model in ('oficial','harmonizado'):
        sample=[dict(r,classes=ck[r['servico']] if model=='harmonizado' else r['classes']) for r in inputs]
        result=classify(sample)
        if not result:print('incompleta');return
        limits,rows=result
        save(doc/(model+'_quartis.csv'),[dict(metrica=k,**v) for k,v in limits.items()])
        for r in rows:
            if r['candidato_god_service'] or r['candidato_nano_service']:print(model,r['servico'],r['candidato_god_service'],r['indicadores_altos'],r['indicadores_baixos'])
            results.append(dict(modelo=model,**r))
    save(doc/'sensibilidade.csv',results,dict(versao=tag,commit=VERS[tag]['commit']))
