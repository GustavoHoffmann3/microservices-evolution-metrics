"""Monta em área temporária. Publicação explícita após reconciliação."""
from situacao_serie import *
from collections import defaultdict
import csv,platform,importlib.metadata as md
FINAL=ROOT/'resultados/TrainTicket'
WORK=P/'entrega'
def copy(p,q):
    if p.is_file():
        q.parent.mkdir(parents=True,exist_ok=True)
        shutil.copyfile(p,q)
def enrich(c):
    history={(r['versao'],r['escopo']):r for r in read(P/'auditoria_git.csv')}
    sizes={}
    for table in ('metricas_por_versao','metricas_por_servico','metricas_por_classe'):
        path=c/(table+'.csv')
        rows=read(path)
        for r in rows:
            t=r['versao']
            r.update(ordem_versao=tags.index(t)+1,data=VERS[t]['data'],publicacao_utc=VERS[t]['publicacao_utc'])
            if table=='metricas_por_servico' and r['loc']:sizes[t,r['escopo'],r['servico']]=int(r['loc'])
        save(path,rows)
    churn=defaultdict(lambda:[0,0])
    for t in tags[1:]:
        for sc in SCOPES:
            for r in read(P/'historico'/t/sc/'evidencias_historico.csv'):
                sums=churn[t,sc,r['commit']]
                sums[0]+=int(r['adicionadas'])
                sums[1]+=int(r['removidas'])
    for table in ('metricas_por_intervalo','metricas_servico_por_intervalo','metricas_por_par_servicos','metricas_por_commit'):
        path=c/(table+'.csv')
        rows=read(path)
        for r in rows:
            t,sc=r['versao'],r['escopo']
            info=history[t,sc]
            r.update(ordem_intervalo=tags.index(t),duracao_dias=info['duracao_dias'],commits_repositorio=info['commits_repositorio'])
            if table=='metricas_por_commit':
                plus,minus=churn[t,sc,r['commit']]
                assert plus+minus==int(r['code_churn'])
                r.update(commit_release=r['commit_final'],bot_conhecido=r['bot'],quantidade_servicos=len(r['servicos'].split('|')),adicionadas=plus,removidas=minus)
            else:r.update(commit=r['commit_final'],data=r['data_final'])
            if 'servico' in r:
                a=sizes.get((r['versao_anterior'],sc,r['servico']))
                b=sizes.get((t,sc,r['servico']))
                r.update(crescimento_loc_anterior=a,crescimento_loc_atual=b,crescimento_variacao_loc=b-a if a is not None and b is not None else None,crescimento_service_growth_rate=r['service_growth_rate'])
        save(path,rows)
def add_data(out):
    c=out/'consolidado'
    enrich(c)
    times=[]
    for t in tags:
        v=version(t)
        for phase,path in [('fotografia',P/(t+'.tempos.json')),('revisao',R/t/'tempo_revisao.json')]:
            for name,value in json.loads(path.read_text()).items():
                times.append(dict(versao=t,commit=v['commit'],fase=phase,procedimento=name,segundos=value))
        if t!=tags[0]:
            for sc in SCOPES:
                times.append(dict(versao=t,commit=v['commit'],fase='intervalo',procedimento=sc,segundos=json.loads((P/'intervalos'/t/sc/'ok.json').read_text())['tempo']))
    save(c/'tempos.csv',times)
    path=c/'arquitetura_por_versao.csv'
    models={(t,r['modelo']):r for t in tags for r in read(DOC/t/'modelos.csv')}
    data=read(path)
    for r in data:
        src=models[r['versao'],r['modelo']]
        assert all(src[k]==x for k,x in r.items())
        r.update(isolados=src['isolados'],eigenvector_status=src['eigenvector'])
    save(path,data)
    copy(P/'diferencas_pilotos.csv',out/'auditoria/diferencas_pilotos.csv')
    samples=read(P/'amostras_conferidas.csv')
    assert set(r['versao'] for r in samples)==set(tags)
    assert all(r['mesmas_classes']=='True' and r.get('mesmas_operacoes')!='False' for r in samples)
    assert len(read(P/'janelas_ccp.csv'))==len(read(DOC/tags[0]/'modelos.csv'))*math.comb(len(tags),2)
    for table in ('versoes','auditoria_git','biblioteca','amostras_conferidas','janelas_ccp'):
        copy(P/(table+'.csv'),c/(table+'.csv'))
    copy(ROOT/'catalogo/dicionario_metricas.csv',c/'dicionario_metricas.csv')
    for level in ('versao','servico'):
        p=c/('arquitetura_por_'+level+'.csv')
        p.rename(c/('arquitetura_modelos_por_'+level+'.csv'))
    checks=read(c/'validacao_consolidacao.csv')
    for r in checks:
        r['tabela']=r['tabela'].replace('arquitetura_por','arquitetura_modelos_por')
    save(c/'validacao_consolidacao.csv',checks)
    copy(DOC/'revisoes.csv',out/'arquitetura/revisoes.csv')
    smells=[]
    qualitative=[]
    for t in tags:
        doc=DOC/t
        raw=P/t
        reviewed=R/t
        ar=out/'arquitetura'/t
        gr=out/'granularidade'/t
        ck=out/'ck'/t
        graph=out/'centrality'/t
        ev=out/'evolucao'/t
        for p in doc.glob('*.csv'):
            dest=ck if p.name=='correspondencia.csv' else gr if p.name in ('rotas_complementares.csv','entradas.csv','sensibilidade.csv','oficial_quartis.csv','harmonizado_quartis.csv') else ar
            copy(p,dest/p.name)
        copy(raw/'evidencias.csv',ar/'descoberta.csv')
        copy(raw/'metadados.json',ar/'metadados.json')
        copy(raw/'java/metricas_por_classe.csv',ck/'metricas_por_classe.csv')
        shutil.copytree(raw/'estrutura',gr/'estrutura')
        for sc in SCOPES:
            for level in ('servico','versao'):
                name='metricas_por_'+level+'.csv'
                rows=read(reviewed/sc/name)
                for folder,accept in ((ck,lambda k:k.startswith('ck_')),(ev,lambda k:k.startswith('idade_')),(gr,lambda k:not k.startswith(('idade_','ck_')))):
                    if folder==ck and sc!='java':continue
                    save(folder/sc/name,[{k:v for k,v in r.items() if k in ('projeto','versao','servico','commit','escopo') or accept(k)} for r in rows])
        for p in reviewed.glob('*.graphml'):
            copy(p,graph/p.name)
            copy(p.with_suffix('.json'),ar/p.with_suffix('.json').name)
            for q in (reviewed/p.stem).glob('*.csv'):
                copy(q,(graph if q.name=='centrality.csv' else ar)/p.stem/q.name)
        if t!=tags[0]:
            shutil.copytree(P/'historico'/t,ev/'intervalo')
        inputs={r['servico']:r for r in read(doc/'entradas.csv')}
        degrees={r['servico']:r for r in read(reviewed/'arquitetural/arquitetura_por_servico.csv')}
        counts={r['servico']:r['ck_classes'] for r in read(reviewed/'java/metricas_por_servico.csv')}
        for r in read(doc/'sensibilidade.csv'):
            s=r['servico']
            values=dict(inputs[s])
            if r['modelo']=='harmonizado':values['classes']=counts[s]
            smells.append(dict(values|r,escopo='java',in_degree=degrees[s]['in_degree'],out_degree=degrees[s]['out_degree']))
            for kind in ('god','nano'):
                if r['candidato_'+kind+'_service']!='True':continue
                qualitative.append(dict(versao=t,commit=r['commit'],servico=r['servico'],modelo=r['modelo'],escopo='java',
                    metrica=kind.title()+' Service',indicadores=r['indicadores_altos' if kind=='god' else 'indicadores_baixos'],
                    estado='candidato experimental',evidencia='granularidade/'+t+'/entradas.csv',
                    revisao='examinar concentração de responsabilidades' if kind=='god' else 'examinar autonomia e especialização'))
        for r in read(doc/'persistencia.csv'):
            qualitative.append(dict(versao=t,commit=r['commit'],servico=r['servico'],modelo='perfil estático',escopo='todos',
                metrica='independência de dados',estado=r['estado'],evidencia='arquitetura/'+t+'/persistencia.csv',
                revisao='conferir proprietário, perfil ativo e esquema'))
    save(c/'granularidade_smells_modelos.csv',smells,keys=['versao','modelo','servico'])
    save(c/'evidencias_qualitativas_smells.csv',qualitative,keys=['versao','servico','modelo','metrica'])
    for name in ('chamadas','idades'):
        save(c/('amostras_'+name+'.csv'),[r for t in tags for r in read(P/'amostra_git'/t/(name+'.csv'))])
    status(c)
def dictionary(c):
    columns=[]
    for path in sorted(c.glob('*.csv')):
        rows=read(path)
        assert rows
        for k in rows[0]:
            vals={r[k] for r in rows if r[k]}
            def numeric():
                try:return all(math.isfinite(float(x)) for x in vals)
                except ValueError:return False
            dtype='sem valores' if not vals else 'booleano' if vals<=set(['True','False']) else 'numérico' if numeric() else 'texto'
            origin=path.name
            if path.name.startswith('metricas_por_classe') or k.startswith('ck_'):origin='ck'
            elif 'intervalo' in path.name or 'idade_' in k or 'commit.csv' in path.name or 'par_servicos' in path.name:origin='evolucao'
            elif k.startswith('centralidade_') or path.name=='centrality.csv':origin='centrality'
            elif k.startswith(('arq_','dados_')) or path.name.startswith('arquitetura_'):origin='arquitetura'
            elif k.startswith(('loc','number_of_','ned','wsic','opn','total_rest')):origin='granularidade'
            unit=''
            if k.startswith('idade_') and k not in ('idade_linhas_analisadas','idade_idades_negativas') or k=='duracao_dias':unit='dias'
            elif k in ('change_frequency',):unit='commits/dia'
            elif k in ('cross_service_changes','change_coupling_jaccard','ned_ned'):unit='fração'
            elif k.endswith(('propagation_cost','service_growth_rate','percentage_services_in_cycles')):unit='%'
            elif k in ('code_churn','loc','loc_total','adicionadas','removidas'):unit='linhas'
            columns.append(dict(tabela=path.name,coluna=k,arquivo_origem=origin,coluna_origem=k,
                filtro='usar escopo, modelo, versão e nível da tabela quando presentes',tipo_observado=dtype,
                unidade=unit,vazios=sum(not r[k] for r in rows)))
    save(c/'dicionario_colunas.csv',columns,keys=['tabela','coluna'])
def manifest(out):
    return {p.relative_to(out).as_posix():hashlib.sha256(p.read_bytes()).hexdigest() for p in sorted(out.rglob('*')) if p.is_file() and p.name!='sha256.json'}
def audit(out):
    c=out/'consolidado'
    counts={}
    for p in out.rglob('*.csv'):
        b=p.read_bytes()
        assert b.startswith(b'\xef\xbb\xbf'),p
        with p.open(encoding='utf-8-sig',newline='') as stream:
            it=csv.reader(stream,delimiter=';',strict=True)
            fields=next(it)
            assert len(fields)>1 and len(set(fields))==len(fields),p
            n=0
            for row in it:
                assert len(row)==len(fields),p
                n+=1
            if p.parent==c:counts[p.name]=n
    for p in out.rglob('*.json'):json.loads(p.read_text('utf-8-sig'))
    assert counts['status_metricas.csv']==counts['dicionario_metricas.csv']==len(CATALOG)
    return counts
def build():
    if WORK.exists():WORK.rename(P/('entrega_'+str(time.time_ns())))
    c=WORK/'consolidado'
    shutil.copytree(P/'consolidado',c)
    add_data(WORK)
    dictionary(c)
    counts=audit(WORK)
    meta=dict(projeto='TrainTicket',repositorio='https://github.com/FudanSELab/train-ticket',
        versoes=read(P/'versoes.csv'),registros=counts,ferramentas=CFG['ferramentas'],
        python=platform.python_version(),pacotes={k:md.version(k) for k in ('networkx','pydriller','gitpython')},
        ambiente_grafos=(ROOT/'ambientes/TrainTicket/requirements-grafos.txt').read_text('utf-8-sig').splitlines(),
        sha256_configuracao=hashlib.sha256((ROOT/'configuracoes/TrainTicket.json').read_bytes()).hexdigest(),
        scripts={p.relative_to(ROOT).as_posix():hashlib.sha256(p.read_bytes()).hexdigest() for p in HERE.rglob('*') if p.suffix in ('.py','.java')},
        parametros_ck=['false','0','false'],java_parser='classes nomeadas',escopos=SCOPES,
        separador=';',decimal='.',codificacao='UTF-8 BOM',nulos='vazio, verificar status_detalhado e auditoria_git',
        criterio='situações distintas resumidas como parcial, falhas têm precedência. Escopo em cobertura pode designar modelo')
    (c/'metadados_consolidacao.json').write_text(json.dumps(meta,ensure_ascii=False,indent=2),'utf8')
    (c/'sha256.json').write_text(json.dumps(manifest(WORK),indent=2),'utf8')
    print(counts)
def publish():
    recorded=json.loads((WORK/'consolidado/sha256.json').read_text())
    assert manifest(WORK)==recorded
    assert not FINAL.exists()
    shutil.copytree(WORK,FINAL)
    assert manifest(FINAL)==recorded
    print('Verificados',len(recorded),audit(FINAL))
if __name__=='__main__':
    if sys.argv[1:]==['--publicar']:publish()
    else:build()

