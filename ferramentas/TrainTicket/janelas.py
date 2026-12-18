"""CCP sem imputação. Série integral e janelas contíguas como diagnóstico."""
from base import VERS,OUT
from centrality.ccp import temporal
from consolidacao.tabelas import save
import networkx as nx
import numpy as np
import importlib.metadata as md
import sys
print(sys.version,[(p,md.version(p)) for p in ('networkx','numpy','tenetan')])
P=OUT/'extracao_completa'
tags=list(VERS)
rows=[]
for path in sorted((P/'revisado'/tags[0]).glob('*.graphml')):
    gs=[nx.read_graphml(P/'revisado'/t/path.name) for t in tags]
    for n in range(len(gs),1,-1):
        for i in range(len(gs)-n+1):
            block=gs[i:i+n]
            fixed=all(set(g)==set(block[0]) for g in block)
            isolates=[len(list(nx.isolates(g))) for g in block]
            info=dict(modelo=path.stem,inicio=tags[i],fim=tags[i+n-1],versoes=n,populacao_estavel=fixed,
                isolados='|'.join(map(str,isolates)),estado='Inconclusiva',diferenca_maxima=None,
                commits='|'.join(VERS[t]['commit'] for t in tags[i:i+n]))
            try:
                a=temporal(block)
                b=temporal(block)
                def values(rows):return {(r['ordem'],r['servico']):r['Taylor_FOM_NORM'] for r in rows if r['ordem']>1}
                x,y=values(a),values(b)
                assert x.keys()==y.keys()
                if None in x.values() or None in y.values():info.update(motivo='normalização indefinida')
                else:
                    delta=max(abs(x[k]-y[k]) for k in x)
                    info.update(diferenca_maxima=delta,motivo='repetição experimental, insuficiente para validar a série')
            except Exception as ex:
                info.update(motivo=type(ex).__name__+' '+str(ex)[:180])
            rows.append(info)
save(P/'janelas_ccp.csv',rows,keys=['modelo','inicio','fim'])
print(len(rows))
