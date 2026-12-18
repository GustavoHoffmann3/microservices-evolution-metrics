"""Revisões de famílias de chamadas inspecionadas, validadas em cada blob."""
from triagem import *
DOC=P/'evidencias'
def review_tag(t):
    v=version(t)
    raw=extract(v)
    code={p:clean(p,z).splitlines() for p,z in raw.items() if p.endswith(('.java','.py'))}
    def ref(p,i):return f'{p}:{i}'
    def name(s):return 'ts-'+s+'-service'
    fixed=[]
    allowed={'admin-basic-info':('station','price'),'voucher':('order','order-other'),'rebook':('travel','travel2','order','order-other')}
    for r in read(P/'triagem'/(t+'.csv')):
        p=r['arquivo']
        i,j=int(r['linha']),int(r['fim'])
        assert r['commit']==v['commit'] and r['destino'][3:-8] in allowed[r['origem'][3:-8]]
        assert r['destino'] in code[p][i-1] and r['chamada'] in code[p][j-1]
        r.update(origem_parecer='revisão de padrão e reverificação automática no commit')
        fixed.append(r)
    # Os pilotos recentes possuem parecer individual para URLs obtidas por descoberta.
    for pilot in ('01','02'):
        path=ROOT/'documentacao/TrainTicket'/('evidencias_piloto_'+pilot)/t/'dependencias.csv'
        if not path.exists():continue
        for r in read(path):
            if r['estado']!='revisada' or r['tipo']!='funcional' or r['origem']=='ts-ui-dashboard':continue
            if any((x['origem'],x['destino'])==(r['origem'],r['destino']) for x in fixed):continue
            p=r['arquivo']
            i=int(r['linha'])
            lines=code[p]
            assert r['commit']==v['commit'] and r['destino'] in lines[i-1]
            call='urlopen(' if p.endswith('.py') else '.exchange('
            j=next(n for n in range(i,len(lines)) if call in lines[n])
            var=lines[i-1].split('=')[0].split()[-1]
            assert re.search(r'\b'+re.escape(var)+r'\b',' '.join(lines[i:j+6])),(t,p,i,var)
            fixed.append(dict(versao=t,commit=v['commit'],origem=r['origem'],destino=r['destino'],tipo='funcional',
                arquivo=p,linha=i,fim=j+1,chamada=call,variavel=var,evidencia=ref(p,i)+'-'+str(j+1),
                criterio='parecer por SHA e uso da variável',origem_parecer=str(path.relative_to(ROOT))))
    # Verificar declaração, binding e invocação efetiva, sem criar pares pelo broker.
    bindings={}
    for p,lines in code.items():
        if not p.endswith('/Queues.java'):continue
        for i,l in enumerate(lines,1):
            m=re.search(r'queueName\s*=\s*"([\w.-]+)"',l)
            if m:bindings[p.split('/')[0]]=m[1],ref(p,i)
    for a,(q,decl) in bindings.items():
        def find(s,suffix,pattern):
            return next((ref(p,i) for p,ls in code.items() if p.startswith(s+'/') and p.endswith(suffix)
                for i,l in enumerate(ls,1) if re.search(pattern,l)),None)
        send=find(a,'RabbitSend.java',r'convertAndSend\(\s*Queues.queueName')
        invoke=find(a,'ServiceImpl.java',r'\.send\(')
        if not send or not invoke:continue
        for b,(qb,other) in bindings.items():
            listen=find(b,'RabbitReceive.java',r'@RabbitListener\(.*Queues.queueName')
            if q!=qb or a==b or not listen:continue
            fixed.append(dict(versao=t,commit=v['commit'],origem=b,destino=a,tipo='assincrona',produtor=a,consumidor=b,
                binding=q,evidencia='|'.join([decl,other,send,listen,invoke]),origem_parecer='padrão RabbitMQ revisto',
                justificativa_direcao='consumidor depende do evento do produtor'))
    print(t,Counter(x['tipo'] for x in fixed),flush=True)
    return fixed
if __name__=='__main__':
    save(DOC/'revisoes.csv',[row for t in tags for row in review_tag(t)],keys=['commit','origem','destino','tipo'])

