import networkx as nx
from arquitetura.modelos import MODELS


def models(services, evidence, dashboard=False):
    result={}
    for name,kinds in MODELS.items():
        g=nx.DiGraph()
        g.add_nodes_from(services)
        for r in evidence:
            a,b=r['origem'],r['destino']
            if r['tipo'] in kinds and r['estado'] in ('estatica','revisada') and a!=b and a in g and b in g:
                g.add_edge(a,b)
        result[name]=g
    if dashboard:
        g=result['arquitetural'].copy()
        g.add_node('ts-ui-dashboard')
        for r in evidence:
            if r['origem']=='ts-ui-dashboard' and r['estado']=='revisada' and r['destino'] in services:
                g.add_edge(r['origem'],r['destino'])
        result['com_dashboard']=g
    return result


def centrality(g):
    if len(g)<2:
        return []
    metrics=dict(degree=nx.degree_centrality(g),in_degree=nx.in_degree_centrality(g),
                 out_degree=nx.out_degree_centrality(g),betweenness=nx.betweenness_centrality(g),
                 closeness_entrada=nx.closeness_centrality(g),
                 closeness_saida=nx.closeness_centrality(g.reverse(copy=False)))
    eigen={}
    status='não aplicável'
    if nx.is_strongly_connected(g):
        try:
            eigen=nx.eigenvector_centrality(g,max_iter=10000,tol=1e-9)
            status='calculada'
        except nx.PowerIterationFailedConvergence:
            status='não convergiu'
    return [dict(servico=s,eigenvector=round(eigen[s],8) if s in eigen else None,eigenvector_status=status,
                 **{m:round(values[s],8) for m,values in metrics.items()}) for s in sorted(g)]

