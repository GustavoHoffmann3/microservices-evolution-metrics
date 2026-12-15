
import argparse
import csv
import json
import sys

from pathlib import Path
from statistics import quantiles
from math import isclose, isfinite


RAIZ = Path(__file__).resolve().parents[3]

BASE = RAIZ / "resultados/TeaStore"

SAIDA_PADRAO = BASE / "arquitetura"

SERVICOS = {
    "Auth",
    "Image",
    "Persistence",
    "Recommender",
    "Registry",
    "WebUI"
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

METRICAS = [
    "loc",
    "classes",
    "wsic",
    "wmc_total",
    "wmc_medio",
    "lcom_medio",
    "grau_total"
]

COMPLEMENTARES_GOD = [
    "wmc_medio",
    "lcom_medio",
    "wsic",
    "grau_total"
]

COMPLEMENTARES_NANO = [
    "wmc_total",
    "wsic"
]

FONTES = {
    "loc":
        "granularidade/loc_evolucao_teastore.csv",
    "classes":
        "granularidade/classes_evolucao_teastore.csv",
    "wsic":
        "granularidade/wsic_evolucao_teastore.csv",
    "ck":
        "ck/ck_por_servico.csv",
    "arq":
        "arquitetura/arquitetura_por_servico.csv"
}


def salvar_csv(caminho, linhas, campos):

    with caminho.open(
        "w",
        encoding="utf-8-sig",
        newline=""
    ) as arquivo:

        writer = csv.DictWriter(
            arquivo,
            fieldnames=campos,
            delimiter=";"
        )

        writer.writeheader()
        writer.writerows(linhas)


def carregar(caminho, modelo=None):

    dados = {}

    with caminho.open(
        encoding="utf-8-sig",
        newline=""
    ) as arquivo:

        for r in csv.DictReader(
            arquivo,
            delimiter=";"
        ):

            if modelo and r["modelo"] != modelo:
                continue

            chave = (
                r["versao"],
                r["servico"]
            )

            if chave in dados:
                raise ValueError(
                    f"Registro duplicado: {chave}"
                )

            dados[chave] = r

    return dados


def carregar_fontes():

    fontes = {
        nome: carregar(
            BASE / caminho,
            modelo=(
                "arquitetural"
                if nome == "arq" else None
            )
        )
        for nome, caminho in FONTES.items()
    }

    esperados = {
        (v, s)
        for v in VERSOES
        for s in SERVICOS
    }

    for nome, dados in fontes.items():

        if set(dados) != esperados:
            raise ValueError(
                f"Cobertura invalida: {nome}"
            )

    return fontes


def reunir_dados(versao, fontes):

    dados = []

    for s in sorted(SERVICOS):

        chave = (versao, s)

        loc = fontes["loc"][chave]
        classes = fontes["classes"][chave]
        wsic = fontes["wsic"][chave]
        ck = fontes["ck"][chave]
        arq = fontes["arq"][chave]

        commits = {
            r["commit"]
            for r in [
                loc, classes, wsic, ck, arq
            ]
        }

        if len(commits) != 1:
            raise ValueError(
                f"Commits divergentes: {chave}"
            )

        quantidade = int(
            classes["number_of_classes"]
        )

        if quantidade != int(ck["classes"]):
            raise ValueError(
                f"Classes divergentes: {chave}"
            )

        registro = {
            "versao": versao,
            "commit": commits.pop(),
            "servico": s,
            "loc": int(loc["loc"]),
            "classes": quantidade,
            "wsic": int(wsic["wsic_rest"]),
            "wmc_total": float(ck["wmc_soma"]),
            "wmc_medio": float(ck["wmc_media"]),
            "lcom_medio": float(ck["lcom_media"]),
            "grau_total": int(arq["degree_total"]),
            "rest_declaradas": int(
                wsic["rest_declaradas"]
            ),
            "rest_herdadas": int(
                wsic["rest_herdadas"]
            ),
            "in_degree": int(arq["in_degree"]),
            "out_degree": int(arq["out_degree"])
        }

        for m in METRICAS:

            valor = registro[m]

            if not isfinite(valor) or valor < 0:
                raise ValueError(
                    f"Valor invalido: {chave} {m}"
                )

        if quantidade <= 0:
            raise ValueError(
                f"Servico sem classes: {chave}"
            )

        if not isclose(
            registro["wmc_total"] / quantidade,
            registro["wmc_medio"],
            rel_tol=1e-8
        ):
            raise ValueError(
                f"WMC inconsistente: {chave}"
            )

        if (
            registro["rest_declaradas"]
            + registro["rest_herdadas"]
            != registro["wsic"]
        ):
            raise ValueError(
                f"WSIC inconsistente: {chave}"
            )

        if (
            registro["in_degree"]
            + registro["out_degree"]
            != registro["grau_total"]
        ):
            raise ValueError(
                f"Graus inconsistentes: {chave}"
            )

        dados.append(registro)

    if len({r["commit"] for r in dados}) != 1:
        raise ValueError(
            f"Commits diferentes na versao {versao}"
        )

    return dados


def calcular_limites(amostra):

    if len(amostra) < 4:
        raise ValueError(
            "Amostra insuficiente para quartis"
        )

    limites = {}

    for m in METRICAS:

        valores = [r[m] for r in amostra]

        q1, q2, q3 = quantiles(
            valores,
            n=4,
            method="inclusive"
        )

        iqr = q3 - q1

        limites[m] = {
            "q1": q1,
            "mediana": q2,
            "q3": q3,
            "iqr": iqr,
            "limite_inferior": q1 - 1.5 * iqr,
            "limite_superior": q3 + 1.5 * iqr
        }

    return limites


def classificar(registro, limites):

    altos = [
        m for m in METRICAS
        if registro[m] > limites[m]["q3"]
    ]

    baixos = [
        m for m in METRICAS
        if registro[m] < limites[m]["q1"]
    ]

    complementares_god = [
        m for m in COMPLEMENTARES_GOD
        if m in altos
    ]

    complementares_nano = [
        m for m in COMPLEMENTARES_NANO
        if m in baixos
    ]

    god = (
        "loc" in altos
        and "classes" in altos
        and len(complementares_god) >= 2
    )

    nano = (
        "loc" in baixos
        and "classes" in baixos
        and len(complementares_nano) >= 1
    )

    outliers_altos = [
        m for m in METRICAS
        if registro[m] >
        limites[m]["limite_superior"]
    ]

    outliers_baixos = [
        m for m in METRICAS
        if registro[m] <
        limites[m]["limite_inferior"]
    ]

    return {
        "indicadores_altos": "|".join(altos),
        "indicadores_baixos": "|".join(baixos),
        "complementares_god": "|".join(
            complementares_god
        ),
        "complementares_nano": "|".join(
            complementares_nano
        ),
        "quantidade_complementares_god":
            len(complementares_god),
        "quantidade_complementares_nano":
            len(complementares_nano),
        "outliers_altos": "|".join(outliers_altos),
        "outliers_baixos": "|".join(outliers_baixos),
        "candidato_god_service": god,
        "candidato_nano_service": nano
    }


def testar_algoritmos():

    valores = [1, 2, 3, 4, 5, 6]

    amostra = [
        {m: valor for m in METRICAS}
        for valor in valores
    ]

    limites = calcular_limites(amostra)

    assert limites["loc"]["q1"] == 2.25
    assert limites["loc"]["q3"] == 4.75
    assert limites["loc"]["mediana"] == 3.5

    maior = {m: 6 for m in METRICAS}

    resultado = classificar(maior, limites)

    assert resultado["candidato_god_service"]
    assert not resultado["candidato_nano_service"]

    menor = {m: 1 for m in METRICAS}

    resultado = classificar(menor, limites)

    assert resultado["candidato_nano_service"]
    assert not resultado["candidato_god_service"]

    tamanho_apenas = {
        m: 3.5 for m in METRICAS
    }

    tamanho_apenas["loc"] = 6
    tamanho_apenas["classes"] = 6

    resultado = classificar(
        tamanho_apenas, limites
    )

    assert not resultado["candidato_god_service"]

    pequeno_apenas = {
        m: 3.5 for m in METRICAS
    }

    pequeno_apenas["loc"] = 1
    pequeno_apenas["classes"] = 1

    resultado = classificar(
        pequeno_apenas, limites
    )

    assert not resultado["candidato_nano_service"]

    for quartil in ["q1", "q3"]:

        fronteira = {
            m: limites[m][quartil]
            for m in METRICAS
        }

        resultado = classificar(
            fronteira, limites
        )

        assert not resultado["candidato_god_service"]
        assert not resultado["candidato_nano_service"]

    print("Todos os testes controlados passaram.")


def main():

    parser = argparse.ArgumentParser()

    parser.add_argument(
        "--versao",
        choices=VERSOES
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

    fontes = carregar_fontes()

    versoes = (
        [args.versao]
        if args.versao else VERSOES
    )

    candidatos = []
    god_services = []
    nano_services = []
    limiares = []
    resumos = []
    validacoes = []

    for versao in versoes:

        dados = reunir_dados(
            versao, fontes
        )

        commit = dados[0]["commit"]

        modelos = {
            "todos_servicos": dados,
            "sem_registry": [
                r for r in dados
                if r["servico"] != "Registry"
            ]
        }

        print(f"\n=== {versao}: {commit} ===")

        for modelo, amostra in modelos.items():

            limites = calcular_limites(amostra)

            prefixo = {
                "versao": versao,
                "commit": commit,
                "modelo": modelo
            }

            for metrica, valores in limites.items():

                limiares.append({
                    **prefixo,
                    "metrica": metrica,
                    "quantidade_servicos":
                        len(amostra),
                    **valores
                })

            god = []
            nano = []

            for r in amostra:

                classificacao = classificar(
                    r, limites
                )

                linha = {
                    **prefixo,
                    **r,
                    **classificacao
                }

                candidatos.append(linha)

                if linha["candidato_god_service"]:

                    god.append(r["servico"])
                    god_services.append(linha)

                if linha["candidato_nano_service"]:

                    nano.append(r["servico"])
                    nano_services.append(linha)

            resumos.append({
                **prefixo,
                "quantidade_servicos": len(amostra),
                "quantidade_candidatos_god": len(god),
                "quantidade_candidatos_nano": len(nano),
                "candidatos_god": "|".join(god),
                "candidatos_nano": "|".join(nano)
            })

            print(
                modelo,
                "| God:", god,
                "| Nano:", nano
            )

        validacoes.append({
            "versao": versao,
            "commit": commit,
            "servicos": len(dados),
            "fontes_consistentes": True,
            "classes_consistentes": True,
            "wmc_consistente": True,
            "wsic_consistente": True,
            "graus_consistentes": True,
            "valido": True
        })

    assert len(candidatos) == len(versoes) * 11
    assert len(limiares) == len(versoes) * 14
    assert len(resumos) == len(versoes) * 2
    assert len(validacoes) == len(versoes)

    chaves = {
        (r["versao"], r["modelo"], r["servico"])
        for r in candidatos
    }

    assert len(chaves) == len(candidatos)

    saida = args.saida.resolve()

    saida.mkdir(
        parents=True,
        exist_ok=True
    )

    campos_candidatos = list(candidatos[0])

    arquivos = [
        (
            "candidatos_granularidade.csv",
            candidatos,
            campos_candidatos
        ),
        (
            "god_service.csv",
            god_services,
            campos_candidatos
        ),
        (
            "nano_service.csv",
            nano_services,
            campos_candidatos
        ),
        (
            "limiares_granularidade.csv",
            limiares,
            list(limiares[0])
        ),
        (
            "resumo_granularidade_smells.csv",
            resumos,
            list(resumos[0])
        ),
        (
            "validacao_granularidade_smells.csv",
            validacoes,
            list(validacoes[0])
        )
    ]

    for nome, linhas, campos in arquivos:

        salvar_csv(
            saida / nome,
            linhas,
            campos
        )

    metadados = {
        "python": sys.version.split()[0],
        "metodo": (
            "Heuristica experimental para "
            "deteccao de candidatos"
        ),
        "smells_confirmados_automaticamente": False,
        "fontes": FONTES,
        "modelo_dependencias": "arquitetural",
        "modelo_principal": "todos_servicos",
        "modelo_sensibilidade": "sem_registry",
        "quartis": "inclusive",
        "fator_tukey": 1.5,
        "metricas": METRICAS,
        "god_service": {
            "tamanho": [
                "loc > Q3",
                "classes > Q3"
            ],
            "complementares": COMPLEMENTARES_GOD,
            "minimo_complementares_acima_q3": 2
        },
        "nano_service": {
            "tamanho": [
                "loc < Q1",
                "classes < Q1"
            ],
            "complementares": COMPLEMENTARES_NANO,
            "minimo_complementares_abaixo_q1": 1
        },
        "limitacoes": [
            "Amostra pequena por versao",
            "Sensibilidade a composicao da amostra",
            "WSIC restrito a operacoes REST",
            "LCOM mede coesao no nivel de classe",
            "Candidatos exigem revisao qualitativa"
        ],
        "versoes": [
            {
                "versao": r["versao"],
                "commit": r["commit"]
            }
            for r in validacoes
        ],
        "registros_individuais": len(candidatos),
        "registros_limiares": len(limiares),
        "registros_god_service": len(god_services),
        "registros_nano_service": len(nano_services),
        "divergencias": 0
    }

    caminho = (
        saida / "metadados_granularidade_smells.json"
    )

    caminho.write_text(
        json.dumps(
            metadados,
            indent=2,
            ensure_ascii=False
        ),
        encoding="utf-8"
    )

    print("\nProcessamento finalizado.")

    print("Versoes:", len(versoes))

    print(
        "Registros individuais:",
        len(candidatos)
    )

    print(
        "Registros de limiares:",
        len(limiares)
    )

    print(
        "Registros de candidatos God:",
        len(god_services)
    )

    print(
        "Registros de candidatos Nano:",
        len(nano_services)
    )

    print("Divergencias: 0")
    print("Resultados:", saida)


if __name__ == "__main__":
    main()
