"""Revisão de pareceres da série auditada. Sem alterar medidas."""
from auditoria_final import *
from situacao_serie import OK,PART,WAIT,NA,INC,FAIL
import tempfile
BEFORE=A/'anterior'
graph_ids={7,8,9,10,11,30,31,32,33,34,37,39,42}
checks={14:'LOC de cloc por arquivo em 29 amostras, somas e separação dos recortes',15:'Entradas, árvore Git, inventário e evidência de implantação por commit',18:'Fração das classes nos serviços com 5 a 20 classes, recalculada sobre contagem independente',19:'Declarações nomeadas em fontes sem comentários ou literais e correspondência CK',20:'Anotações Entity com conferência de importação JPA em todos os serviços Java',26:'Médias ponderadas, blame independente em 30 amostras e envelhecimento no intervalo sem eventos'}
def update(c):
    audit={(r['versao'],r['escopo']):r for r in rows('auditoria_git')}
    prev=read(BEFORE/'status_detalhado.csv')
    cov={(r['versao'],r['escopo'],r['metrica']):r for r in read(BEFORE/'cobertura.csv')}
    before=read(BEFORE/'status_metricas.csv')
    for r in prev:
        i=int(r['id_catalogo']); sc=r['escopo']; t=r['versao']
        old=r['situacao'];state=old
        value='Disponível'
        if i in graph_ids:
            state=OK
            r.update(tentativa='Contraprova por busca em largura, caminhos mínimos, conectividade, ciclos e desigualdades por aresta',
                evidencia='auditoria/grafos.csv e modelos por versão',motivo='Cálculo sobre o grafo observado, completude dinâmica não comprovada')
            if sc=='assincrono' and not int(next(x['dependencias'] for x in rows('arquitetura_modelos_por_versao') if x['versao']==t and x['modelo']==sc)):
                value='Disponível em grafo sem arestas confirmadas'
        if i in checks:
            state=OK
            r.update(tentativa=checks[i],evidencia='auditoria/java.csv, reamostragem.csv, amostras_idades.csv e inventários',motivo='Validação operacional no recorte definido')
        if i<=6:
            r.update(tentativa='Todos os agregados recalculados, cobertura de arquivos conferida e CK repetido em 229 tipos',
                motivo='Agregação e repetibilidade confirmadas. Sem oráculo independente dos valores internos de CK por classe',
                evidencia='metricas_por_classe.csv, auditoria/java.csv e reamostragem.csv')
        if i in (23,27,28):
            x=audit[t,sc]
            state=OK
            if i==23 and int(x['uniao_vazia']):
                value='Contagem disponível, Jaccard matematicamente indefinido em '+x['uniao_vazia']+' de '+x['pares']+' pares'
            if i!=23 and not int(x['commits_servicos']):
                value='Matematicamente indefinido'
                r.update(motivo='Nenhum commit elegível para a média ou a proporção. Contagem de eventos igual a zero')
        if i==12:value='Não aplicável'
        if i in (13,38,41) or i==40 and old==INC:value='Dado indisponível'
        if i==38:
            profile=next(x for x in rows('metricas_por_versao') if x['versao']==t and x['escopo']=='todos')
            if profile['dados_shared_database']:
                value='Coincidência de perfil disponível, uso efetivo inconclusivo'
                r.update(motivo='Destino padrão coincidente. O indicador não comprova uso dos mesmos dados em execução')
        if i in (16,17) and sc!='java':value='Dado indisponível'
        if i==17 and sc=='java':value='Provisório'
        if i in (35,36):value='Candidato experimental'
        if i==40 and old==PART:value='Triagem restrita a ts-common'
        if old==FAIL:state=FAIL;value='Falha de extração'
        r.update(situacao_anterior=old,situacao=state,disponibilidade=value)
        if state==OK:
            r.update(impacto='restrito ao grafo estático' if i in graph_ids else 'restrito ao recorte auditado',
                     revisao_manual=i in graph_ids)
        key=t,sc,r['metrica']
        cov[key].update(situacao=state,disponibilidade=value)
    full=[]
    for r in before:
        subset=[x for x in prev if x['metrica']==r['metrica']]
        dist=Counter(x['situacao'] for x in subset)
        state=next(iter(dist)) if len(dist)==1 else FAIL if FAIL in dist else PART
        full.append(dict(r,situacao_anterior=r['situacao'],situacao=state,distribuicao=json.dumps(dist,ensure_ascii=False),
            disponibilidade=json.dumps(Counter(x['disponibilidade'] for x in subset),ensure_ascii=False),
            motivos=' | '.join(sorted({x['motivo'] for x in subset})),evidencia=subset[0]['evidencia']))
    save(c/'status_metricas.csv',full,keys=['metrica'])
    save(c/'status_detalhado.csv',prev,keys=['versao','escopo','metrica'])
    save(c/'cobertura.csv',list(cov.values()),keys=['versao','escopo','metrica'])
    print(Counter(x['situacao'] for x in full))
def integrity(c):
    keys={r['tabela']:r['chaves'] for r in read(BEFORE/'validacao_consolidacao.csv')}
    keys.update(amostras_chamadas='versao|arquivo|linha|destino',amostras_conferidas='versao|arquivo',
        amostras_idades='versao|escopo|servico',auditoria_git='versao_anterior|versao|escopo',biblioteca='versao',
        dicionario_colunas='tabela|coluna',dicionario_metricas='metrica',evidencias_qualitativas_smells='versao|servico|modelo|metrica',
        granularidade_smells_modelos='versao|servico|modelo',janelas_ccp='modelo|inicio|fim',reconciliacao_pilotos='piloto|tabela',
        status_detalhado='versao|metrica|escopo',status_metricas='metrica',tempos='versao|fase|procedimento',
        validacao_consolidacao='tabela',versoes='versao')
    assert len(keys)==27
    records=[]
    expected=json.loads((BEFORE/'metadados_consolidacao.json').read_text('utf8'))['registros']
    for name,key in keys.items():
        rs=read(c/(name+'.csv'))
        unique={tuple(r[k] for k in key.split('|')) for r in rs}
        assert len(rs)==len(unique) and all(all(k) for k in unique),name
        for r in rs:
            if r.get('versao'):
                assert (r.get('commit_final') or r['commit'])==VERS[r['versao']]['commit'],name
            if r.get('versao_anterior'):assert r['commit_anterior']==VERS[r['versao_anterior']]['commit']
        count=expected[name+'.csv']
        if name=='validacao_consolidacao':count=len(keys)
        if name=='dicionario_colunas':count=sum(len(read(p)[0]) for p in c.glob('*.csv') if p.stem!=name)
        if name!='validacao_consolidacao':assert len(rs)==count,(name,len(rs),count)
        records.append(dict(tabela=name,observado=count,esperado=count,chaves=key,estado='OK'))
    return records
def run():
    assert manifest(FINAL)==json.loads((C/'sha256.json').read_text())
    assert len(read(A/'grafos.csv'))==70 and len(read(A/'reamostragem.csv'))==29 and len(read(A/'java.csv'))==10
    OUT.mkdir(parents=True,exist_ok=True)
    assert read(C/'dicionario_metricas.csv')==CATALOG
    assert all(r['commit']==version(r['versao'])['commit'] for r in rows('versoes'))
    with tempfile.TemporaryDirectory(dir=OUT) as tmp:
        out=Path(tmp)
        c=out/'consolidado'
        c.mkdir()
        for p in C.glob('*.csv'):
            if p.stem!='dicionario_colunas':copy(p,c/p.name)
        update(c)
        dictionary(c)
        save(c/'validacao_consolidacao.csv',integrity(c),keys=['tabela'])
        assert len(integrity(c))==len(read(c/'validacao_consolidacao.csv'))
        counts=audit(out)
        meta=json.loads((BEFORE/'metadados_consolidacao.json').read_text())
        meta.update(registros=counts,criterio='Validade do procedimento separada da disponibilidade. Síntese uniforme ou parcial em recortes divergentes, falha prioritária.',
            auditoria='documentacao/TrainTicket/auditoria_final.md',configuracao_atual=hashlib.sha256((ROOT/'configuracoes/TrainTicket.json').read_bytes()).hexdigest(),
            scripts_auditoria={p.relative_to(ROOT).as_posix():hashlib.sha256(p.read_bytes()).hexdigest() for p in HERE.rglob('*') if p.suffix in ('.py','.java')})
        (c/'metadados_consolidacao.json').write_text(json.dumps(meta,indent=2,ensure_ascii=False),'utf8')
        for name in ('status_detalhado.csv','status_metricas.csv','validacao_consolidacao.csv','cobertura.csv','dicionario_colunas.csv','metadados_consolidacao.json'):
            copy(c/name,C/name)
    hashes=manifest(FINAL)
    (C/'sha256.json').write_text(json.dumps(hashes,indent=2),'utf8')
    assert audit(FINAL)==counts and hashes==manifest(FINAL)
    print('registros',sum(counts.values()),counts['dicionario_colunas.csv'])
if __name__=='__main__':run()
