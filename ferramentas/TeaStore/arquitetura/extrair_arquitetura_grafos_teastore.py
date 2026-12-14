
import argparse
import csv
import json
import sys
from pathlib import Path
from statistics import median
from fractions import Fraction

import networkx as nx


RAIZ = Path(__file__).resolve().parents[3]

BASE = (
    RAIZ / "resultados/TeaStore/centrality"
    / "evolucao_teastore"
)

SAIDA_PADRAO = (
    RAIZ / "resultados/TeaStore/arquitetura"
)

SERVICOS = {
    "Auth", "Image", "Persistence",
    "Recommender", "Registry", "WebUI"
}

MODELOS = {
    "funcional": {"funcional"},
    "funcional_normalizado": {"funcional"},
    "arquitetural": {"funcional", "inicializacao"},
    "completo": {
        "funcional", "inicializacao",
        "infraestrutura"
    }
}

VERSOES = [
    "v1.0.0", "v1.0.1", "v1.0.2",
    "v1.1.0", "v1.2.0", "v1.2.1",
    "v1.3.0", "v1.3.1", "v1.3.2",
    "v1.3.3", "v1.3.4", "v1.3.5",
    "v1.3.6", "v1.3.7", "v1.3.8",
    "v1.3.9", "v1.4.0", "v1.4.1",
    "v1.4.2", "HEAD"
]


def salvar_csv(caminho, linhas, campos):

    with caminho.open(
        "w", encoding="utf-8-sig", newline=""
    ) as arquivo:

        writer = csv.DictWriter(
            arquivo,
            fieldnames=campos,
            delimiter=";"
        )

        writer.writeheader()
        writer.writerows(linhas)


def carregar_versao(versao):

    pasta = BASE / versao / "arquitetura"

    metadados = json.loads(
        (pasta / "metadados_extracao.json")
        .read_text(encoding="utf-8-sig")
    )

    with (pasta / "dependencias.csv").open(
        encoding="utf-8-sig", newline=""
    ) as arquivo:

        dependencias = list(
            csv.DictReader(arquivo)
        )

    servicos = set(metadados["servicos"])

    if servicos != SERVICOS:
        raise ValueError(
            f"Servicos inesperados: {versao}"
        )

    if len(dependencias) != metadados["arestas"]:
        raise ValueError(
            f"Quantidade de arestas invalida: {versao}"
        )

    pares = set()

    for d in dependencias:

        origem = d["origem"]
        destino = d["destino"]
        tipo = d["tipo"]

        if origem not in servicos or destino not in servicos:
            raise ValueError("Servico desconhecido")

        if origem == destino:
            raise ValueError("Autodependencia")

        if tipo not in MODELOS["completo"]:
            raise ValueError(f"Tipo desconhecido: {tipo}")

        if (origem, destino) in pares:
            raise ValueError("Dependencia duplicada")

        pares.add((origem, destino))

    return metadados, dependencias


def construir_grafo(modelo, dependencias):

    g = nx.DiGraph()

    nos = (
        SERVICOS - {"Registry"}
        if modelo == "funcional"
        else SERVICOS
    )

    g.add_nodes_from(sorted(nos))

    for d in dependencias:

        if d["tipo"] in MODELOS[modelo]:

            g.add_edge(
                d["origem"],
                d["destino"],
                tipo=d["tipo"]
            )

    if set(g.nodes()) != nos:
        raise ValueError("Nos inesperados")

    return g


def validar_graphml(versao, modelo, g, dependencias):

    if modelo not in {"funcional", "completo"}:
        return None

    caminho = (
        BASE / versao / "centrality"
        / f"grafo_{modelo}.graphml"
    )

    original = nx.read_graphml(caminho)

    if modelo == "funcional":

        # Reproduz a metodologia da centralidade.
        # Inclui inicializacao, mas exclui Registry
        # e dependencias de infraestrutura.

        comparacao = nx.DiGraph()

        comparacao.add_nodes_from(
            sorted(SERVICOS - {"Registry"})
        )

        for d in dependencias:

            origem = d["origem"]
            destino = d["destino"]

            if (
                d["tipo"] != "infraestrutura"
                and origem in comparacao
                and destino in comparacao
                and origem != destino
            ):
                comparacao.add_edge(origem, destino)

    else:

        comparacao = g

    return (
        original.is_directed()
        and not original.is_multigraph()
        and set(original.nodes())
            == set(comparacao.nodes())
        and set(original.edges())
            == set(comparacao.edges())
    )


def calcular(g):

    n = len(g)

    if not n:
        raise ValueError("Grafo vazio")

    if (
        not g.is_directed()
        or g.is_multigraph()
        or nx.number_of_selfloops(g)
    ):
        raise ValueError("Grafo invalido")

    ciclos = []

    for ciclo in nx.simple_cycles(g):

        inicio = ciclo.index(min(ciclo))

        canonico = (
            ciclo[inicio:] + ciclo[:inicio]
        )

        ciclos.append(canonico)

    ciclos.sort()

    componentes = sorted(
        [
            sorted(c)
            for c in nx.strongly_connected_components(g)
        ],
        key=lambda c: (-len(c), c)
    )

    nao_triviais = [
        c for c in componentes if len(c) > 1
    ]

    em_ciclos = {
        no for ciclo in ciclos for no in ciclo
    }

    em_scc = {
        no for c in nao_triviais for no in c
    }

    if em_ciclos != em_scc:
        raise ValueError("Divergencia entre ciclos e SCC")

    mediana_in = median(
        dict(g.in_degree()).values()
    )

    mediana_out = median(
        dict(g.out_degree()).values()
    )

    instabilidade = {}
    hubs = []

    for no in sorted(g.nodes()):

        entrada = g.in_degree(no)
        saida = g.out_degree(no)
        total = entrada + saida

        instabilidade[no] = (
            Fraction(saida, total)
            if total else None
        )

        if (
            entrada > mediana_in
            and saida > mediana_out
            and abs(entrada - saida) * 4 < total
        ):
            hubs.append(no)

    violacoes = sorted(
        (a, b)
        for a, b in g.edges()
        if instabilidade[a] < instabilidade[b]
    )

    por_servico = []

    for no in sorted(g.nodes()):

        entrada = g.in_degree(no)
        saida = g.out_degree(no)

        quantidade = sum(
            1 for a, b in violacoes if a == no
        )

        proporcao = (
            quantidade / saida
            if saida else None
        )

        candidatos = (
            quantidade * 10 > saida * 3
            if saida else False
        )

        por_servico.append({
            "servico": no,
            "in_degree": entrada,
            "out_degree": saida,
            "degree_total": entrada + saida,
            "instabilidade": (
                float(instabilidade[no])
                if instabilidade[no] is not None
                else None
            ),
            "em_ciclo": no in em_ciclos,
            "hub_like": no in hubs,
            "dependencias_instaveis": quantidade,
            "percentual_dependencias_instaveis": (
                proporcao * 100
                if proporcao is not None else None
            ),
            "candidato_unstable_dependency": candidatos,
            "servicos_alcancaveis": len(
                nx.descendants(g, no)
            ),
            "servicos_dependentes_indiretos_ou_diretos": len(
                nx.ancestors(g, no)
            )
        })

    alcance = sum(
        len(nx.descendants(g, no))
        for no in g.nodes()
    )

    custo = (alcance + n) / n**2 * 100

    fechamento = nx.transitive_closure(
        g, reflexive=True
    )

    if fechamento.number_of_edges() != alcance + n:
        raise ValueError("Divergencia na alcançabilidade")

    resumo = {
        "microsservicos": n,
        "dependencias": g.number_of_edges(),
        "cyclic_dependency": len(ciclos),
        "services_in_cycles": len(em_ciclos),
        "percentage_services_in_cycles":
            len(em_ciclos) / n * 100,
        "non_trivial_scc": len(nao_triviais),
        "largest_scc": max(map(len, componentes)),
        "largest_non_trivial_scc": max(
            map(len, nao_triviais), default=0
        ),
        "hub_like_dependency": len(hubs),
        "unstable_dependency_arestas": len(violacoes),
        "unstable_dependency_servicos": sum(
            r["candidato_unstable_dependency"]
            for r in por_servico
        ),
        "propagation_cost": custo
    }

    propagacao = {
        "microsservicos": n,
        "pares_alcancaveis": alcance,
        "pares_com_diagonal": alcance + n,
        "pares_possiveis": n**2,
        "propagation_cost": custo
    }

    return {
        "resumo": resumo,
        "servicos": por_servico,
        "ciclos": ciclos,
        "componentes": componentes,
        "hubs": hubs,
        "violacoes": violacoes,
        "instabilidade": instabilidade,
        "mediana_in": mediana_in,
        "mediana_out": mediana_out,
        "propagacao": propagacao
    }


def testar_algoritmos():

    from math import isclose

    casos = [
        (
            [("A", "B"), ("B", "C")],
            ["A", "B", "C"],
            (0, 0, 0, 1, 6 / 9 * 100)
        ),
        (
            [("A", "B"), ("B", "C"), ("C", "A")],
            ["A", "B", "C"],
            (1, 3, 1, 3, 100)
        ),
        (
            [
                ("A", "B"), ("B", "C"),
                ("C", "A"), ("C", "D")
            ],
            ["A", "B", "C", "D"],
            (1, 3, 1, 3, 81.25)
        ),
        (
            [],
            ["A", "B", "C"],
            (0, 0, 0, 1, 100 / 3)
        )
    ]

    for arestas, nos, esperado in casos:

        g = nx.DiGraph()
        g.add_nodes_from(nos)
        g.add_edges_from(arestas)

        r = calcular(g)["resumo"]

        obtido = (
            r["cyclic_dependency"],
            r["services_in_cycles"],
            r["non_trivial_scc"],
            r["largest_scc"],
            r["propagation_cost"]
        )

        assert obtido[:4] == esperado[:4]
        assert isclose(obtido[4], esperado[4])

    g = nx.DiGraph([
        ("A", "H"), ("B", "H"), ("C", "H"),
        ("H", "D"), ("H", "E"), ("H", "F")
    ])

    assert calcular(g)["hubs"] == ["H"]

    g = nx.DiGraph([
        ("X", "A"), ("Y", "A"), ("Z", "A"),
        ("A", "B"), ("B", "C"), ("B", "D")
    ])

    r = calcular(g)

    assert r["violacoes"] == [("A", "B")]

    assert (
        r["resumo"]["unstable_dependency_servicos"]
        == 1
    )

    print("Todos os seis testes controlados passaram.")


def main():

    parser = argparse.ArgumentParser()

    parser.add_argument(
        "--versao", choices=VERSOES
    )

    parser.add_argument(
        "--saida",
        type=Path,
        default=SAIDA_PADRAO
    )

    parser.add_argument(
        "--testes",
        action="store_true"
    )

    args = parser.parse_args()

    testar_algoritmos()

    if args.testes:
        return

    versoes = (
        [args.versao]
        if args.versao else VERSOES
    )

    resumos = []
    servicos = []
    ciclos = []
    componentes = []
    hubs = []
    violacoes = []
    propagacoes = []
    validacoes = []
    metadados_versoes = []

    for versao in versoes:

        meta, dependencias = carregar_versao(versao)

        commit = meta["commit"]

        metadados_versoes.append({
            "versao": versao,
            "commit": commit
        })

        print(f"\n=== {versao}: {commit} ===")

        grafos = {
            modelo: construir_grafo(
                modelo, dependencias
            )
            for modelo in MODELOS
        }

        assert (
            set(grafos["funcional"].edges())
            == set(
                grafos["funcional_normalizado"].edges()
            )
        )

        assert (
            set(grafos["funcional"].edges())
            <= set(grafos["arquitetural"].edges())
            <= set(grafos["completo"].edges())
        )

        for modelo, g in grafos.items():

            prefixo = {
                "versao": versao,
                "commit": commit,
                "modelo": modelo
            }

            graphml_ok = validar_graphml(
                versao, modelo, g, dependencias
            )

            if graphml_ok is False:
                raise ValueError(
                    f"GraphML divergente: {versao} {modelo}"
                )

            r = calcular(g)

            resumos.append({
                **prefixo, **r["resumo"]
            })

            servicos.extend(
                {**prefixo, **item}
                for item in r["servicos"]
            )

            propagacoes.append({
                **prefixo, **r["propagacao"]
            })

            for i, ciclo in enumerate(
                r["ciclos"], 1
            ):

                ciclos.append({
                    **prefixo,
                    "ciclo_id": i,
                    "tamanho": len(ciclo),
                    "ciclo": " -> ".join(
                        ciclo + [ciclo[0]]
                    )
                })

            for i, componente in enumerate(
                r["componentes"], 1
            ):

                componentes.append({
                    **prefixo,
                    "scc_id": i,
                    "tamanho": len(componente),
                    "nao_trivial": len(componente) > 1,
                    "servicos": "|".join(componente)
                })

            for no in r["hubs"]:

                hubs.append({
                    **prefixo,
                    "servico": no,
                    "in_degree": g.in_degree(no),
                    "out_degree": g.out_degree(no),
                    "mediana_in": r["mediana_in"],
                    "mediana_out": r["mediana_out"]
                })

            for a, b in r["violacoes"]:

                violacoes.append({
                    **prefixo,
                    "origem": a,
                    "destino": b,
                    "tipo": g[a][b]["tipo"],
                    "instabilidade_origem": float(
                        r["instabilidade"][a]
                    ),
                    "instabilidade_destino": float(
                        r["instabilidade"][b]
                    )
                })

            validacoes.append({
                **prefixo,
                "nos": len(g),
                "arestas": g.number_of_edges(),
                "graphml_comparado":
                    graphml_ok is not None,
                "graphml_equivalente": graphml_ok,
		"modelo_comparacao_graphml": (
    			"funcional_legado"
    			if modelo == "funcional"
    			else "completo"
    			if modelo == "completo"
    			else None
			),
                "ciclos_scc_consistentes": True,
                "alcance_consistente": True,
                "valido": True
            })

            print(
                modelo,
                "| Nos:", len(g),
                "| Arestas:", g.number_of_edges(),
                "| Ciclos:", r["resumo"]["cyclic_dependency"],
                "| Hubs:", len(r["hubs"]),
                "| UD:", len(r["violacoes"]),
                "| PC:", round(
                    r["resumo"]["propagation_cost"], 4
                )
            )

    saida = args.saida.resolve()
    saida.mkdir(parents=True, exist_ok=True)

    prefixo = ["versao", "commit", "modelo"]

    arquivos = [
        (
            "arquitetura_por_versao.csv",
            resumos,
            list(resumos[0])
        ),
        (
            "arquitetura_por_servico.csv",
            servicos,
            list(servicos[0])
        ),
        (
            "ciclos_teastore.csv",
            ciclos,
            prefixo + [
                "ciclo_id", "tamanho", "ciclo"
            ]
        ),
        (
            "componentes_scc.csv",
            componentes,
            prefixo + [
                "scc_id", "tamanho",
                "nao_trivial", "servicos"
            ]
        ),
        (
            "hub_like_dependency.csv",
            hubs,
            prefixo + [
                "servico", "in_degree", "out_degree",
                "mediana_in", "mediana_out"
            ]
        ),
        (
            "unstable_dependency.csv",
            violacoes,
            prefixo + [
                "origem", "destino", "tipo",
                "instabilidade_origem",
                "instabilidade_destino"
            ]
        ),
        (
            "propagation_cost.csv",
            propagacoes,
            list(propagacoes[0])
        ),
        (
            "validacao_arquitetura.csv",
            validacoes,
            list(validacoes[0])
        )
    ]

    for nome, linhas, campos in arquivos:

        salvar_csv(saida / nome, linhas, campos)

    metadados = {
        "python": sys.version.split()[0],
        "networkx": nx.__version__,
        "modelo_principal": "arquitetural",
        "modelos": {
            m: sorted(t) for m, t in MODELOS.items()
        },
        "registry_excluido": ["funcional"],
	"validacao_graphml": {
   		"funcional": (
        	"Comparacao com grafo legado de centralidade: "
        	"funcionais e inicializacao, sem Registry"
    	),
    		"completo": (
        		"Comparacao direta com grafo completo original"
    		),
    		"funcional_normalizado": (
        		"Validacao interna, sem GraphML original"
    		),
    		"arquitetural": (
        		"Validacao interna, sem GraphML original"
    		)
	},
        "direcao": "consumidor -> dependencia",
        "hub_like": {
            "graus": "estritamente acima das medianas",
            "diferenca_relativa_maxima": 0.25,
            "comparacao": "estritamente menor"
        },
        "unstable_dependency": {
            "violacao": "I(origem) < I(destino)",
            "limiar_servico": 0.30,
            "comparacao": "estritamente maior"
        },
        "instabilidade_isolado": None,
        "propagation_cost_inclui_diagonal": True,
        "testes_controlados": 6,
        "versoes": metadados_versoes,
        "registros_por_versao": len(resumos),
        "registros_por_servico": len(servicos),
        "comparacoes_graphml": sum(
            r["graphml_comparado"]
            for r in validacoes
        ),
        "divergencias": 0
    }

    (saida / "metadados_arquitetura.json").write_text(
        json.dumps(
            metadados,
            indent=2,
            ensure_ascii=False
        ),
        encoding="utf-8"
    )

    print("\nProcessamento finalizado.")
    print("Versoes:", len(versoes))
    print("Registros por versao:", len(resumos))
    print("Registros por servico:", len(servicos))
    print("Divergencias: 0")
    print("Resultados:", saida)


if __name__ == "__main__":
    main()
