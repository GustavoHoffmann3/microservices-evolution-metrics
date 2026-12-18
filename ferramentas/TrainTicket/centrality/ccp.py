"""Tenetan 0.3.0, isolado dos consolidados."""
import csv
import tempfile
from pathlib import Path
import networkx as nx


def temporal(graphs):
    import numpy as np
    import tenetan
    if len(graphs)<2:
        raise ValueError('Série insuficiente')
    nodes=set(graphs[0])
    if not nodes or any(set(g)!=nodes or list(nx.isolates(g)) for g in graphs):
        raise ValueError('População variável ou isolados')
    rows=[]
    result=[]
    with tempfile.TemporaryDirectory() as tmp:
        path=Path(tmp)/'serie.csv'
        for i,g in enumerate(graphs,1):
            rows.extend((s,t,f'{i:03d}',1) for s,t in sorted(g.edges))
            with path.open('w',newline='',encoding='utf8') as f:
                w=csv.writer(f)
                w.writerow(['source','target','version','weight'])
                w.writerows(rows)
            net=tenetan.networks.SnapshotGraph()
            net.load_csv(str(path),source_col='source',target_col='target',time_col='version',
                         weight_col='weight',sort_timestamps=True,sort_vertices=True)
            alg=tenetan.centrality.eigenvector.TaylorSupraMatrix(net)
            alg.compute_centrality()
            alg.zero_first_order_expansion()
            tac=np.asarray(alg.tac).ravel()
            fom=np.asarray(alg.fom).ravel()
            if not np.all(np.isfinite(fom)) or np.max(np.abs(fom.imag))>1e-8:
                raise ValueError('FOM inválido')
            norm=np.linalg.norm(fom.real)
            for s,j in net._vertex_index_mapping.items():
                result.append(dict(ordem=i,servico=s,Taylor_TAC=str(tac[j]),Taylor_FOM=float(fom.real[j]),
                    Taylor_FOM_NORM=float(fom.real[j]/norm) if norm>1e-10 else None,estado='experimental'))
    return result


if __name__=='__main__':
    import argparse
    import json
    import sys
    sys.path.insert(0,str(Path(__file__).resolve().parents[1]))
    from base import version, OUT
    from consolidacao.tabelas import save
    cli=argparse.ArgumentParser()
    cli.add_argument('modelo',choices=['arquitetural','completo'])
    cli.add_argument('pastas',nargs='+',type=Path)
    args=cli.parse_args()
    versions=[]
    graphs=[]
    for folder in args.pastas:
        meta=json.loads((folder/'metadados.json').read_text('utf8'))
        v=version(meta['versao'])
        if v['commit']!=meta['commit'] or versions and v['ordem']!=versions[-1]['ordem']+1:
            cli.error('Ordem ou hash divergente')
        versions.append(v)
        graphs.append(nx.read_graphml(folder/(args.modelo+'.graphml')))
    rows=temporal(graphs)
    for row in rows:
        v=versions[row['ordem']-1]
        row.update(versao=v['id'],commit=v['commit'],modelo=args.modelo,escopo='experimental')
    save(OUT/'experimental'/f"ccp_{args.modelo}_{versions[0]['id']}_{versions[-1]['id']}.csv",rows)

