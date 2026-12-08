from pathlib import Path
import argparse
import networkx as nx
import numpy as np

RAIZ = Path(__file__).resolve().parents[3]
parser = argparse.ArgumentParser()
parser.add_argument("--base", type=Path,
    default=RAIZ / "resultados/TeaStore/centrality/evolucao_teastore")
args = parser.parse_args()
base = args.base

versoes = [
    "v1.0.0",
    "v1.2.1",
    "v1.3.0",
    "v1.4.2",
    "HEAD"
]

for versao in versoes:
    for modelo in ["funcional", "completo"]:

        arquivo = (
            base / versao / "centrality"
            / f"grafo_{modelo}.graphml"
        )

        G = nx.read_graphml(arquivo)

        A = nx.to_numpy_array(
            G,
            nodelist=sorted(G.nodes()),
            weight=None
        )

        autovalores = np.linalg.eigvals(A)

        print(f"\n=== {versao} - {modelo} ===")
        print("Vertices:", G.number_of_nodes())
        print("Arestas:", G.number_of_edges())

        print(
            "Fortemente conexo:",
            nx.is_strongly_connected(G)
        )

        print(
            "Grafo aciclico:",
            nx.is_directed_acyclic_graph(G)
        )

        print("Autovalores:", autovalores)

        print(
            "Raio espectral:",
            np.max(np.abs(autovalores))
        )