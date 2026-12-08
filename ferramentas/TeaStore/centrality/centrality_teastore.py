import argparse
import csv
import json
from pathlib import Path
import networkx as nx
import matplotlib.pyplot as plt

parser = argparse.ArgumentParser()
parser.add_argument('--saida', default='resultados_centrality')
parser.add_argument('--versao', default='arquitetura-documentada-2018')
parser.add_argument('--dependencias', help='CSV com colunas origem,destino,tipo')
parser.add_argument('--servicos', help='Arquivo TXT com um servico por linha')
args = parser.parse_args()
if bool(args.dependencias) != bool(args.servicos):
    parser.error('Informe --dependencias e --servicos juntos')

servicos = ['WebUI', 'Auth', 'Persistence', 'Image', 'Recommender', 'Registry']
arestas = [
    ('WebUI', 'Auth', 'funcional'),
    ('WebUI', 'Persistence', 'funcional'),
    ('WebUI', 'Image', 'funcional'),
    ('WebUI', 'Recommender', 'funcional'),
    ('Auth', 'Persistence', 'funcional'),
    ('Image', 'Persistence', 'inicializacao'),
    ('Recommender', 'Persistence', 'inicializacao'),
] + [(s, 'Registry', 'infraestrutura') for s in servicos if s != 'Registry']
if args.dependencias:
    servicos = list(dict.fromkeys(s.strip() for s in Path(args.servicos).read_text(encoding='utf-8-sig').splitlines() if s.strip()))
    with open(args.dependencias, encoding='utf-8-sig', newline='') as f:
        arestas = [(r['origem'].strip(), r['destino'].strip(), r['tipo'].strip()) for r in csv.DictReader(f)]
    if any(a not in servicos or b not in servicos for a,b,t in arestas):
        parser.error('Dependencia aponta para servico nao cadastrado')

out = Path(args.saida)
out.mkdir(parents=True, exist_ok=True)
for nome, incluir_registry in [('funcional', False), ('completo', True)]:
    G = nx.DiGraph()
    G.add_nodes_from(s for s in servicos if incluir_registry or s != 'Registry')
    G.add_edges_from((a,b) for a,b,t in arestas if a != b and a in G and b in G and (incluir_registry or t != 'infraestrutura'))
    if len(G) < 2:
        raise ValueError('Sao necessarios pelo menos dois servicos')
    metricas = {
        'degree': nx.degree_centrality(G),
        'in_degree': nx.in_degree_centrality(G),
        'out_degree': nx.out_degree_centrality(G),
        'betweenness': nx.betweenness_centrality(G),
        'closeness_entrada': nx.closeness_centrality(G),
        'closeness_saida': nx.closeness_centrality(G.reverse(copy=False)),
        'eigenvector': {},
    }
    # Nao substituir por zero se o grafo nao garantir uma solucao unica positiva.
    if nx.is_strongly_connected(G):
        try:
            metricas['eigenvector'] = nx.eigenvector_centrality(G, max_iter=10000, tol=1e-9)
        except nx.PowerIterationFailedConvergence:
            status = 'nao convergiu'
        else:
            status = 'calculada'
    else:
        status = 'nao calculada: grafo nao fortemente conexo'
    with (out / f'centrality_{nome}.csv').open('w', encoding='utf-8-sig', newline='') as f:
        writer = csv.DictWriter(f, fieldnames=['versao','servico',*metricas,'eigenvector_status'], delimiter=';')
        writer.writeheader()
        for s in G:
            writer.writerow({'versao':args.versao, 'servico':s, **{k: round(v[s], 8) if s in v else '' for k,v in metricas.items()}, 'eigenvector_status':status})
    nx.write_graphml(G, out / f'grafo_{nome}.graphml')
    plt.figure(figsize=(9,6))
    nx.draw_networkx(G, pos=nx.spring_layout(G, seed=42), arrows=True, node_size=2400, font_size=9, arrowsize=20)
    plt.title(f'TeaStore - {nome}')
    plt.axis('off')
    plt.tight_layout()
    plt.savefig(out / f'grafo_{nome}.png', dpi=150)
    plt.close()
    print(nome, len(G), G.number_of_edges(), status)
    for s in G:
        print(s, {k:round(v[s],4) if s in v else None for k,v in metricas.items()})
(out / 'metadados.json').write_text(json.dumps({'versao':args.versao,'networkx':nx.__version__,'fonte':'CSV informado' if args.dependencias else 'Arquitetura publicada no artigo TeaStore MASCOTS 2018','dependencias':arestas,'servicos':servicos}, indent=2), encoding='utf-8')
