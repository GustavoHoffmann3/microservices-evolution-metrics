import argparse
import csv
import json
import re

from pathlib import Path

import networkx as nx


parser = argparse.ArgumentParser()

parser.add_argument(
    "--base",
    default=(
        "resultados/TeaStore/centrality/"
        "evolucao_teastore"
    )
)

parser.add_argument(
    "--saida",
    default="resultados/TeaStore/acoplamento"
)

parser.add_argument(
    "--versao",
    default=None,
    help="Analisa somente uma versao"
)

args = parser.parse_args()

BASE = Path(args.base)
SAIDA = Path(args.saida)

SAIDA.mkdir(parents=True, exist_ok=True)


def identificar_versoes():

    versoes = [
        p.name for p in BASE.iterdir()
        if p.is_dir() and (
            re.fullmatch(r"v\d+\.\d+\.\d+", p.name)
            or p.name == "HEAD"
        )
    ]

    versoes.sort(
        key=lambda v: (
            (1, ()) if v == "HEAD"
            else (0, tuple(map(int, v[1:].split("."))))
        )
    )

    if args.versao:

        if args.versao not in versoes:
            raise ValueError("Versao nao encontrada")

        return [args.versao]

    if not versoes:
        raise ValueError("Nenhuma versao encontrada")

    return versoes


def carregar_arquitetura(versao):

    pasta = BASE / versao / "arquitetura"

    servicos = [
        linha.strip()
        for linha in (
            pasta / "servicos.txt"
        ).read_text(
            encoding="utf-8-sig"
        ).splitlines()
        if linha.strip()
    ]

    if not servicos or len(servicos) != len(set(servicos)):
        raise ValueError(
            f"Lista de servicos invalida: {versao}"
        )

    with open(
        pasta / "dependencias.csv",
        encoding="utf-8-sig",
        newline=""
    ) as arquivo:

        dependencias = list(
            csv.DictReader(arquivo)
        )

    with open(
        pasta / "metadados_extracao.json",
        encoding="utf-8-sig"
    ) as arquivo:

        metadados = json.load(arquivo)

    pares = set()

    for dep in dependencias:

        origem = dep["origem"]
        destino = dep["destino"]
        tipo = dep["tipo"]

        if (
            origem not in servicos
            or destino not in servicos
            or origem == destino
            or (origem, destino) in pares
            or tipo not in {
                "funcional",
                "inicializacao",
                "infraestrutura"
            }
        ):
            raise ValueError(
                f"Dependencia invalida: {versao}: {dep}"
            )

        pares.add((origem, destino))

    return (
        servicos,
        dependencias,
        metadados["commit"]
    )


def criar_grafo(servicos, dependencias, modelo):

    grafo = nx.DiGraph()

    for servico in servicos:

        if modelo != "completo" and servico == "Registry":
            continue

        grafo.add_node(servico)

    for dep in dependencias:

        origem = dep["origem"]
        destino = dep["destino"]
        tipo = dep["tipo"]

        if origem not in grafo or destino not in grafo:
            continue

        if modelo == "funcional_estrito":

            if tipo != "funcional":
                continue

        elif modelo == "arquitetural":

            if tipo not in {
                "funcional",
                "inicializacao"
            }:
                continue

        grafo.add_edge(origem, destino)

    return grafo


def validar_grafo(grafo, versao, modelo):

    if modelo == "funcional_estrito":
        return

    nome = (
        "grafo_completo.graphml"
        if modelo == "completo"
        else "grafo_funcional.graphml"
    )

    caminho = (
        BASE / versao / "centrality" / nome
    )

    anterior = nx.read_graphml(caminho)

    if (
        not anterior.is_directed()
        or set(anterior.nodes()) != set(grafo.nodes())
        or set(anterior.edges()) != set(grafo.edges())
    ):
        raise ValueError(
            f"Divergencia com grafo anterior: {caminho}"
        )


def calcular_por_servico(grafo):

    resultados = []

    for servico in sorted(grafo.nodes()):

        ais = grafo.in_degree(servico)
        ads = grafo.out_degree(servico)

        acs = ais * ads

        instability = (
            ads / (ais + ads)
            if ais + ads > 0 else None
        )

        resultados.append({
            "servico": servico,
            "ais": ais,
            "ads": ads,
            "acs": acs,
            "instability": instability
        })

    return resultados


def calcular_por_versao(grafo):

    n = grafo.number_of_nodes()
    e = grafo.number_of_edges()

    scf = nx.density(grafo) if n > 1 else None

    adcs = e / n if n > 0 else None

    # SIY: pares com dependencias
    # em ambas as direcoes.

    siy = sum(
        grafo.has_edge(destino, origem)
        for origem, destino in grafo.edges()
    ) // 2

    # Informacoes complementares sobre ciclos.

    ciclos = list(nx.simple_cycles(grafo))

    servicos_em_ciclos = {
        servico
        for ciclo in ciclos
        for servico in ciclo
    }

    # Validacoes matematicas.

    assert sum(
        dict(grafo.in_degree()).values()
    ) == e

    assert sum(
        dict(grafo.out_degree()).values()
    ) == e

    return {
        "servicos": n,
        "number_of_dependencies": e,
        "scf": scf,
        "adcs": adcs,
        "siy": siy,
        "quantidade_ciclos": len(ciclos),
        "servicos_em_ciclos": len(servicos_em_ciclos),
        "dag": nx.is_directed_acyclic_graph(grafo)
    }


def salvar_csv(nome, registros):

    if not registros:
        raise ValueError("Nenhum registro encontrado")

    with open(
        SAIDA / nome,
        "w",
        encoding="utf-8-sig",
        newline=""
    ) as arquivo:

        writer = csv.DictWriter(
            arquivo,
            fieldnames=list(registros[0].keys()),
            delimiter=";"
        )

        writer.writeheader()
        writer.writerows(registros)


def main():

    versoes = identificar_versoes()

    resultados_servicos = []
    resultados_versoes = []

    modelos = [
        "funcional_estrito",
        "arquitetural",
        "completo"
    ]

    print("NetworkX:", nx.__version__)
    print("Versoes encontradas:", len(versoes))

    for versao in versoes:

        servicos, dependencias, commit = (
            carregar_arquitetura(versao)
        )

        print(f"\n=== {versao} ===")
        print("Commit:", commit)

        for modelo in modelos:

            grafo = criar_grafo(
                servicos,
                dependencias,
                modelo
            )

            validar_grafo(
                grafo, versao, modelo
            )

            base = {
                "versao": versao,
                "commit": commit,
                "modelo": modelo
            }

            for registro in calcular_por_servico(grafo):

                resultados_servicos.append({
                    **base,
                    **registro
                })

            resumo = calcular_por_versao(grafo)

            resultados_versoes.append({
                **base,
                **resumo
            })

            print(
                f"{modelo}: "
                f"N={resumo['servicos']}, "
                f"E={resumo['number_of_dependencies']}, "
                f"SCF={resumo['scf']}, "
                f"ADCS={resumo['adcs']}, "
                f"SIY={resumo['siy']}"
            )

    salvar_csv(
        "acoplamento_por_servico.csv",
        resultados_servicos
    )

    salvar_csv(
        "acoplamento_por_versao.csv",
        resultados_versoes
    )

    metadados = {
        "projeto": "TeaStore",
        "ferramenta": "NetworkX",
        "versao_networkx": nx.__version__,
        "metodo": "Analise estatica",
        "entrada": str(BASE),
        "versoes": versoes,
        "modelos": modelos,
        "grafo": "Dirigido, simples e sem lacos",
        "siy": "Pares bidirecionais distintos",
        "instability": "ADS / (AIS + ADS)",
        "acs": "AIS * ADS",
        "referencias": [
            "https://doi.org/10.1186/s13173-021-00120-y",
            "https://pmc.ncbi.nlm.nih.gov/articles/PMC8444086/"
        ]
    }

    with open(
        SAIDA / "metadados_acoplamento.json",
        "w",
        encoding="utf-8"
    ) as arquivo:

        json.dump(
            metadados,
            arquivo,
            indent=4,
            ensure_ascii=False
        )

    print("\nProcessamento finalizado.")
    print("Versoes:", len(versoes))
    print("Registros individuais:", len(resultados_servicos))
    print("Registros gerais:", len(resultados_versoes))
    print("Resultados:", SAIDA)


if __name__ == "__main__":
    main()