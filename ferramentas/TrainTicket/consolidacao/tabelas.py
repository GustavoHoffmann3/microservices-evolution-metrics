import csv
from base import ROOT

with (ROOT/'catalogo/dicionario_metricas.csv').open(encoding='utf-8-sig') as f:
    CATALOG=list(csv.DictReader(f,delimiter=';'))


def coverage(number,eligible,analyzed,scope,reason=''):
    missing=set(eligible)-set(analyzed)
    if not set(analyzed)<=set(eligible):
        raise ValueError('Serviço fora da população')
    metric=CATALOG[number-1]
    return dict(metrica=metric['metrica'],categoria=metric['categoria'],escopo=scope,
                elegiveis=len(eligible),analisados=len(analyzed),nao_analisados=len(missing),
                ausentes='|'.join(sorted(missing)),observacao=reason,
                situacao=('Extraída parcialmente' if missing else 'Extraída, aguardando validação')
                if analyzed else 'Inconclusiva' if eligible else 'Pendente')


def save(path,rows,meta=None,keys=()):
    if any(r.get('projeto','TrainTicket')!='TrainTicket' for r in rows):
        raise ValueError('Projeto divergente')
    rows=[{'projeto':'TrainTicket',**(meta or {}),**r} for r in rows]
    if not rows:
        return
    if keys and len({tuple(r[k] for k in keys) for r in rows})!=len(rows):
        raise ValueError('Chave duplicada '+path.name)
    path.parent.mkdir(parents=True,exist_ok=True)
    fields=list(dict.fromkeys(k for r in rows for k in r))
    with path.open('w',encoding='utf-8-sig',newline='') as f:
        w=csv.DictWriter(f,fieldnames=fields,delimiter=';')
        w.writeheader()
        w.writerows(rows)
    with path.open(encoding='utf-8-sig') as f:
        if len(list(csv.DictReader(f,delimiter=';')))!=len(rows):
            raise ValueError('Falha na releitura')


def consolidate(paths,dest,keys):
    rows=[]
    for p in paths:
        with p.open(encoding='utf-8-sig') as stream:
            for row in csv.DictReader(stream,delimiter=';'):
                if row.pop('projeto')!='TrainTicket' or not row.get('escopo'):
                    raise ValueError('Origem ou escopo inválido')
                rows.append(row)
    save(dest,rows,keys=keys)


TABLES={
 'metricas_por_versao':('versao',),
 'metricas_por_servico':('versao','servico'),
 'metricas_por_classe':('versao','servico','file','class','type'),
 'metricas_por_intervalo':('versao_anterior','versao'),
 'metricas_servico_por_intervalo':('versao_anterior','versao','servico'),
 'metricas_por_par_servicos':('versao_anterior','versao','servico_a','servico_b'),
 'metricas_por_commit':('versao_anterior','versao','commit'),
 'arquitetura_por_versao':('versao','modelo'),
 'arquitetura_por_servico':('versao','modelo','servico'),
 'centrality':('versao','modelo','servico'),
 'cobertura':('versao','metrica'),
}


def package(folders,dest):
    from base import version
    import json
    dest.mkdir(parents=True,exist_ok=False)
    for folder in folders:
        meta=json.loads((folder/'metadados.json').read_text('utf8'))
        if meta['commit']!=version(meta['versao'])['commit']:
            raise ValueError('Hash divergente')
    for name,keys in TABLES.items():
        paths=[p for f in folders for p in f.rglob(name+'.csv')]
        if paths:
            consolidate(paths,dest/(name+'.csv'),('escopo',*keys))

