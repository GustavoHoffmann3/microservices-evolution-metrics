import json
import subprocess as sp
import sys
from pathlib import Path

sys.path.insert(0,str(Path(__file__).resolve().parents[1]))
from base import GRAPH
from TeaStore.arquitetura import extrair_granularidade_smells_teastore as smells

MODELS = {
    'funcional': {'funcional'},
    'funcional_normalizado': {'funcional'},
    'arquitetural': {'funcional','inicializacao'},
    'completo': {'funcional','inicializacao','infraestrutura'},
    'assincrono': {'assincrona'},
    'sincrono_assincrono': {'funcional','assincrona'},
}


def classify(rows):
    if len(rows)<4 or any(r.get(k) is None for r in rows for k in smells.METRICAS):
        return None
    limits=smells.calcular_limites(rows)
    return limits,[dict(servico=r['servico'],**smells.classificar(r,limits)) for r in rows]


def architectural(graphs):
    payload={name:[sorted(g),sorted(g.edges)] for name,g in graphs.items()}
    return json.loads(sp.check_output([GRAPH,'-B',__file__],input=json.dumps(payload).encode()))


if __name__=='__main__':
    import networkx as nx
    from TeaStore.arquitetura.extrair_arquitetura_grafos_teastore import calcular
    result={}
    for name,(nodes,edges) in json.load(sys.stdin).items():
        g=nx.DiGraph()
        g.add_nodes_from(nodes)
        g.add_edges_from(edges)
        r=calcular(g)
        result[name]={k:r[k] for k in ('resumo','servicos','ciclos','componentes')}
    print(json.dumps(result))

