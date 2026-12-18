"""Avaliação de elegibilidade temporal, sem promover números de CCP."""
from base import OUT,version,ROOT
from centrality.ccp import temporal
from consolidacao.tabelas import save
import networkx as nx
import sys
P=OUT/sys.argv[1]
tags=sys.argv[2:]
rows=[]
for path in sorted((P/'revisado'/tags[0]).glob('*.graphml')):
    gs=[nx.read_graphml(P/'revisado'/t/path.name) for t in tags]
    reason='cálculo experimental, estabilidade requer validação'
    try:
        temporal(gs)
    except (ValueError,ArithmeticError,RuntimeError) as exc:
        reason=str(exc)
    rows.append(dict(modelo=path.stem,versoes=len(gs),populacao_estavel=all(set(g)==set(gs[0]) for g in gs),
        isolados='|'.join(str(len(list(nx.isolates(g)))) for g in gs),estado='Inconclusiva',motivo=reason))
for d in (P,ROOT/'documentacao/TrainTicket'/('evidencias_'+P.name)):
    save(d/'ccp.csv',rows,dict(escopo='temporal',commits='|'.join(version(t)['commit'] for t in tags)))
