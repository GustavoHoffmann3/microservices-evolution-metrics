"""Mapeamento por tabela. Nomes iguais não implicam equivalência de população."""
from encerrar import *
def dtype(rs,k):
    vals={r[k] for r in rs if r[k]}
    if not vals:return 'sem observação'
    if {v.lower() for v in vals}<=set(('true','false')):return 'booleano'
    try:
        for x in vals:float(x)
        return 'numérico'
    except ValueError:return 'texto'
def compare():
    tea=ROOT/'resultados/TeaStore/consolidado'
    assert read(C/'dicionario_metricas.csv')==read(tea/'dicionario_metricas.csv')
    columns=[]
    for path in sorted(C.glob('*.csv')):
        target=tea/path.name
        left=read(target);right=read(path)
        if left:assert target.read_bytes().startswith(b'\xef\xbb\xbf') and len(left[0])>1,target
        x=set(left[0]) if left else set()
        y=set(right[0])
        aliases={'class':'classe','type':'tipo','file':'arquivo','lcom*':'lcom_normalizado'} if path.stem=='metricas_por_classe' else {}
        for col in sorted(y):
            origin=aliases.get(col,col)
            rule='exclusiva do TrainTicket'
            if origin in x:
                rule='metadado comum' if col in ('projeto','versao','servico','data','commit','data_anterior','versao_anterior','commit_anterior','ordem_intervalo','ordem_versao','commit_release') else 'verificar recorte e definição'
                if path.stem.startswith(('dicionario','validacao','evidencias_')):rule='documental, sem equivalência numérica'
                elif path.stem.startswith(('arquitetura','granularidade')) or col.startswith(('arq_','centralidade_')):rule='condicionada ao modelo e população'
                elif col.startswith('ck_') or path.stem=='metricas_por_classe' and col in ('cbo','dit','lcom','noc','rfc','wmc','lcom*'):rule='CK Java, igual definição instrumental'
                elif col in ('number_of_classes','number_of_entities','loc','ned_ned','loc_total','change_frequency','change_coupling','change_coupling_jaccard','number_of_commits','code_churn','cross_service_changes','change_set_size','change_set_size_medio','number_of_contributors','crescimento_service_growth_rate') or col.startswith('idade_'):rule='direta após filtro Java e população compatível'
                elif col in ('nms_total','duracao_dias','commits_repositorio'):rule='direta no nível da tabela'
                elif col in aliases:rule='chave com nome diferente, normalizar caminho'
            columns.append(dict(tabela=path.name,TrainTicket=col,TeaStore=origin if origin in x else '',regra=rule,
                tipo_train=dtype(right,col),tipo_tea=dtype(left,origin) if origin in x else '',
                vazios_train=sum(not r[col] for r in right),vazios_tea=sum(not r[origin] for r in left) if origin in x else ''))
        for col in sorted(x-{aliases.get(z,z) for z in y}):
            columns.append(dict(tabela=path.name,TrainTicket='',TeaStore=col,regra='somente no esquema TeaStore',tipo_tea=dtype(left,col)))
    save(A/'colunas.csv',columns)
    print(len(columns),Counter(x['regra'] for x in columns))
def final_checks():
    counts=audit(FINAL)
    assert manifest(FINAL)==json.loads((C/'sha256.json').read_text())
    assert counts==json.loads((C/'metadados_consolidacao.json').read_text())['registros']
    assert all(int(r['observado'])==counts[r['tabela']+'.csv'] for r in integrity(C))
    old=json.loads((BEFORE/'sha256.json').read_text())
    changes=[k for k,v in manifest(FINAL).items() if old.get(k)!=v]
    assert all(k.split('/')[-1] in ('metadados_consolidacao.json','dicionario_colunas.csv','status_metricas.csv','status_detalhado.csv','validacao_consolidacao.csv','cobertura.csv') for k in changes)
    print(changes)
    assert {r['metrica'] for r in rows('status_metricas')}=={r['metrica'] for r in CATALOG}
    for r in rows('status_detalhado'):
        assert int(r['analisados'])+int(r['nao_analisados'])==int(r['elegiveis'])
        assert r['disponibilidade']
    for r in rows('metricas_por_par_servicos'):
        a,b,n=[int(r[k]) for k in ('commits_a','commits_b','change_coupling')]
        if a+b-n:near(r['change_coupling_jaccard'],n/(a+b-n))
        else:assert not r['change_coupling_jaccard']
    for r in rows('metricas_por_intervalo'):
        if not int(r['commits_servicos']):assert not r['change_set_size_medio'] and not r['cross_service_changes']
    import test_serie as ts,unittest
    ts.WORK=FINAL
    assert unittest.TextTestRunner().run(unittest.defaultTestLoader.loadTestsFromTestCase(ts.Serie)).wasSuccessful()
if __name__=='__main__':
    compare()
    final_checks()
