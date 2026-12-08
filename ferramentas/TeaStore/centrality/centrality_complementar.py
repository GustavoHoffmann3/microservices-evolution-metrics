from pathlib import Path
import csv
import re
import argparse
import networkx as nx
import numpy as np


parser = argparse.ArgumentParser()
parser.add_argument(
    "--metrica",
    choices=["eigenvector", "ccp", "todas"],
    default="todas"
)
RAIZ = Path(__file__).resolve().parents[3]
parser.add_argument("--base", type=Path,
    default=RAIZ / "resultados/TeaStore/centrality/evolucao_teastore")
parser.add_argument("--saida", type=Path,
    default=RAIZ / "execucoes/TeaStore/centrality_complementar")
args = parser.parse_args()

BASE = args.base
SAIDA = args.saida
SAIDA.mkdir(parents=True, exist_ok=True)


def ordem_versao(pasta):
    if pasta.name == "HEAD":
        return (999, 999, 999)

    return tuple(
        int(n) for n in pasta.name[1:].split(".")
    )


versoes = sorted(
    [
        pasta for pasta in BASE.iterdir()
        if pasta.is_dir() and (
            pasta.name == "HEAD"
            or re.fullmatch(r"v\d+\.\d+\.\d+", pasta.name)
        )
    ],
    key=ordem_versao
)


def salvar_csv(nome, colunas, dados, delimitador=";"):
    with open(
        SAIDA / nome,
        "w",
        newline="",
        encoding="utf-8-sig"
    ) as arquivo:

        writer = csv.writer(
            arquivo,
            delimiter=delimitador
        )

        writer.writerow(colunas)
        writer.writerows(dados)


def calcular_eigenvector():

    resultados = []

    for versao in versoes:

        for modelo in ["funcional", "completo"]:

            arquivo = (
                versao / "centrality"
                / f"grafo_{modelo}.graphml"
            )

            G = nx.read_graphml(arquivo)
            U = G.to_undirected()

            if not nx.is_connected(U):
                print(
                    f"{versao.name}: grafo desconexo"
                )
                for servico in U.nodes():
                    resultados.append([
                        versao.name,
                        modelo,
                        servico,
                        None
                    ])
                continue

            valores = nx.eigenvector_centrality(
                U,
                max_iter=10000,
                tol=1e-10
            )

            for servico, valor in valores.items():

                resultados.append([
                    versao.name,
                    modelo,
                    servico,
                    valor
                ])

                print(
                    versao.name,
                    modelo,
                    servico,
                    valor
                )

    salvar_csv(
        "eigenvector_evolucao.csv",
        [
            "versao",
            "modelo",
            "servico",
            "eigenvector_nao_direcionado"
        ],
        resultados
    )


def calcular_ccp():

    import tenetan

    resultados = []

    for modelo in ["funcional", "completo"]:

        rede_temporal = []
        servicos_anteriores = None

        for indice, versao in enumerate(
            versoes, start=1
        ):

            arquivo = (
                versao / "centrality"
                / f"grafo_{modelo}.graphml"
            )

            G = nx.read_graphml(arquivo)

            servicos = set(G.nodes())

            if (
                servicos_anteriores is not None
                and servicos != servicos_anteriores
            ):
                raise ValueError(
                    "Conjunto de serviços mudou."
                )

            servicos_anteriores = servicos

            if list(nx.isolates(G)):
                raise ValueError(
                    "Existem serviços isolados. "
                    "Revisar representação temporal."
                )

            for origem, destino in G.edges():

                rede_temporal.append([
                    origem,
                    destino,
                    f"{indice:03d}",
                    1
                ])

            nome = (
                f"rede_temporal_{modelo}_"
                f"{versao.name}.csv"
            )

            caminho = SAIDA / nome

            with open(
                caminho,
                "w",
                newline="",
                encoding="utf-8"
            ) as arquivo_csv:

                writer = csv.writer(arquivo_csv)

                writer.writerow([
                    "source",
                    "target",
                    "version",
                    "weight"
                ])

                writer.writerows(rede_temporal)

            # Carregar a rede temporal acumulada

            tempnet = (
                tenetan.networks.SnapshotGraph()
            )

            tempnet.load_csv(
                str(caminho),
                source_col="source",
                target_col="target",
                time_col="version",
                weight_col="weight",
                sort_timestamps=True,
                sort_vertices=True
            )

            # Aplicar o algoritmo de Taylor

            taylor = (
                tenetan.centrality.eigenvector
                .TaylorSupraMatrix(tempnet)
            )

            try:
                taylor.compute_centrality()
                taylor.zero_first_order_expansion()

                tac = np.asarray(taylor.tac).ravel()
                fom = np.asarray(taylor.fom).ravel()

                if (
                    not np.all(np.isfinite(fom))
                    or np.max(np.abs(fom.imag)) > 1e-8
                ):
                    raise ValueError("FOM inválido")

                fom = fom.real

                norma = np.linalg.norm(fom)

                if norma > 1e-10:
                    fom_norm = fom / norma
                else:
                    fom_norm = np.full(
                        fom.shape, np.nan
                    )

                mapeamento = (
                    tempnet._vertex_index_mapping
                )

                for servico, posicao in (
                    mapeamento.items()
                ):

                    normalizado = fom_norm[posicao]

                    resultados.append([
                        versao.name,
                        modelo,
                        servico,
                        tac[posicao],
                        fom[posicao],
                        normalizado
                        if np.isfinite(normalizado)
                        else None,
                        "calculado"
                        if norma > 1e-10
                        else "norma_zero"
                    ])

                print(
                    f"Taylor: {versao.name} "
                    f"({modelo}) concluido"
                )

            except Exception as erro:

                print(
                    f"Falha: {versao.name}: {erro}"
                )

                for servico in sorted(servicos):
                    resultados.append([
                        versao.name,
                        modelo,
                        servico,
                        None,
                        None,
                        None,
                        str(erro)
                    ])

    salvar_csv(
        "ccp_fom_evolucao.csv",
        [
            "versao",
            "modelo",
            "servico",
            "Taylor_TAC",
            "Taylor_FOM",
            "Taylor_FOM_NORM",
            "status"
        ],
        resultados
    )


if __name__ == "__main__":

    print("Versoes encontradas:", len(versoes))

    if not versoes:
        raise SystemExit("Nenhuma versao encontrada.")

    if args.metrica in ["eigenvector", "todas"]:
        calcular_eigenvector()

    if args.metrica in ["ccp", "todas"]:
        calcular_ccp()

    print("Processamento finalizado.")