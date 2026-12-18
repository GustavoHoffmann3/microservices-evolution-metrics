"""Integra o fluxo dos pilotos com as fotografias da série."""
from serie_git import *
from revisar_serie import DOC
import shutil,traceback
from unittest.mock import patch
with patch.object(sys,'argv',['fluxo',P.name,tags[1]]):
    import fluxo as f
f.DOC=DOC
R=P/'revisado'
def process(t):
    assert (P/(t+'.ok')).read_text()==digest(sources())+':'+digest((P/t).rglob('*.csv'))
    key=digest([P/(t+'.ok'),DOC/'revisoes.csv',Path(__file__),HERE/'fluxo.py',HERE/'complemento.py',HERE/'fontes.py'])
    marker=P/(t+'.rev')
    if marker.exists() and marker.read_text()==key+digest((R/t).rglob('*.csv'))+digest((DOC/t).rglob('*.csv')):return
    v=version(t)
    f.first_stage(v)
    f.stage(t)
    inv=read(DOC/t/'servicos.csv')
    services={r['servico'] for r in inv}
    for sc in SCOPES:
        rows=read(R/t/sc/'metricas_por_servico.csv')
        assert {r['servico'] for r in rows}=={x['servico'] for x in inv if sc!='java' or x['linguagem']=='Java'}
    reviewed=read(DOC/t/'dependencias.csv')
    # Rotas e perfis são evidências separadas. Não promovê-los a chamadas.
    routes=[r for r in read(P/t/'evidencias.csv') if r['origem'] in ('ts-ui-dashboard','ts-gateway-service') and r['tipo']=='funcional']
    save(DOC/t/'roteamento.csv',routes)
    for row in read(DOC/t/'modelos.csv'):
        model=row['modelo']
        nodes={r['servico'] for r in read(DOC/t/(model+'_nos.csv'))}
        assert nodes==services|({'ts-ui-dashboard'} if model=='com_dashboard' else set())
        edges={(r['origem'],r['destino']) for r in read(DOC/t/(model+'_arestas.csv'))}
        assert len(edges)==int(row['dependencias'])
        assert edges<={(x['origem'],x['destino']) for x in reviewed}
    marker.write_text(key+digest((R/t).rglob('*.csv'))+digest((DOC/t).rglob('*.csv')))
def main():
    failed=[]
    for t in tags:
        if not (P/(t+'.ok')).exists():continue
        try:
            with (P/(t+'.revisao.log')).open('a') as log:
                import contextlib
                with contextlib.redirect_stdout(log):process(t)
            print(t,'ok',flush=True)
        except Exception:
            traceback.print_exc()
            failed.append(t)
    if failed:raise RuntimeError(failed)
if __name__=='__main__':main()

