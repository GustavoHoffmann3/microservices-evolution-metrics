from serie_git import *
from arquitetura.evidencias import scan,clean
from fontes import extract
from collections import Counter
def inspect(t):
    v=version(t)
    raw=extract(v)
    services=set(v['microsservicos_candidatos'])
    codes={p:clean(p,d) for p,d in raw.items() if p.endswith(('.java','.py','.js','.go'))}
    e=[r for p,z in raw.items() if p.split('/')[0] in services for r in scan(p.split('/')[0],p,z,services)]
    known={(r['origem'],r['destino']) for r in e if r['estado']=='estatica'}
    records=[]
    for r in e:
        a,b=r['origem'],r['destino']
        if r['tipo']!='funcional' or (a,b) in known or b not in services:continue
        p=r['arquivo']
        i=r['linha']
        if p not in codes:continue
        lines=codes[p].splitlines()
        match=re.search(r'(\w+)\s*=\s*["\x27]http',lines[i-1])
        if not match:continue
        var=match[1]
        for j in range(i,len(lines)):
            block=' '.join(lines[j:j+3])
            if ('.exchange(' in lines[j] and re.search(r'\.exchange\(\s*'+var+r'\b',block)) or ('urlopen(' in lines[j] and re.search(r'Request\(\s*'+var+r'\b',' '.join(lines[i:j]))):
                records.append(dict(versao=t,commit=v['commit'],origem=a,destino=b,arquivo=p,linha=i,fim=j+1,variavel=var,chamada='urlopen(' if 'urlopen(' in lines[j] else '.exchange(',tipo='funcional',evidencia=f'{p}:{i}-{j+1}',criterio='atribuição e uso, triagem automática seguida de revisão'))
                known.add((a,b))
                break
    pending=sorted(set((r['origem'],r['destino']) for r in e if r['tipo']=='funcional' and (r['origem'],r['destino']) not in known))
    print(t,len(services),len(known),len(records),pending[:12],flush=True)
    queues=[]
    for p,z in codes.items():
        for i,line in enumerate(z.splitlines(),1):
            if re.search(r'@RabbitListener|convertAndSend\(|\.send\(|class Queues|@Document\b|@Entity\b',line) or p.endswith('Queues.java') and 'static' in line:
                queues.append(dict(versao=t,commit=v['commit'],arquivo=p,linha=i,marca=' '.join(re.findall(r'@RabbitListener|convertAndSend|\.send|Queues|@Document|@Entity|food_delivery|email|[A-Z_]{4,}',line))))
    save(P/'triagem'/(t+'.csv'),records)
    save(P/'triagem'/(t+'_sinais.csv'),queues)
if __name__=='__main__':
    for t in tags:inspect(t)
