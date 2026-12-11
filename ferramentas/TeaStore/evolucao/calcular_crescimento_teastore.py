import argparse
import csv
import json
import re

from collections import defaultdict
from pathlib import Path


parser = argparse.ArgumentParser()

parser.add_argument(
    "--entrada",
    default=(
        "resultados/TeaStore/granularidade/"
        "loc_evolucao_teastore.csv"
    )
)

parser.add_argument(
    "--saida",
    default="resultados/TeaStore/evolucao"
)

args = parser.parse_args()

ENTRADA = Path(args.entrada).resolve()
SAIDA = Path(args.saida).resolve()

SAIDA.mkdir(parents=True, exist_ok=True)


def crescimento(anterior, atual):

    if anterior == 0:
        return None

    return (
        (atual - anterior) / anterior
    ) * 100


def ordenar_versao(versao):

    if versao == "HEAD":
        return (1, ())

    if not re.fullmatch(
        r"v\d+\.\d+\.\d+", versao
    ):
        raise ValueError(
            f"Versao invalida: {versao}"
        )

    return (
        0,
        tuple(map(int, versao[1:].split(".")))
    )


def salvar_csv(nome, registros):

    with open(
        SAIDA / nome,
        "w",
        encoding="utf-8-sig",
        newline=""
    ) as arquivo:

        writer = csv.DictWriter(
            arquivo,
            fieldnames=list(registros[0]),
            delimiter=";"
        )

        writer.writeheader()
        writer.writerows(registros)


def main():

    with open(
        ENTRADA,
        encoding="utf-8-sig",
        newline=""
    ) as arquivo:

        registros = list(
            csv.DictReader(
                arquivo, delimiter=";"
            )
        )

    dados = defaultdict(dict)
    commits = {}

    for linha in registros:

        versao = linha["versao"]
        servico = linha["servico"]
        commit = linha["commit"]

        if servico in dados[versao]:
            raise ValueError(
                f"Registro duplicado: "
                f"{versao}/{servico}"
            )

        if (
            versao in commits
            and commits[versao] != commit
        ):
            raise ValueError(
                f"Commits divergentes: {versao}"
            )

        commits[versao] = commit

        dados[versao][servico] = int(
            linha["loc"]
        )

        if dados[versao][servico] < 0:
            raise ValueError("LOC negativa")

    versoes = sorted(
        dados,
        key=ordenar_versao
    )

    if len(versoes) < 2:
        raise ValueError("Versoes insuficientes")

    primeira = versoes[0]

    servicos = sorted(dados[primeira])

    for versao in versoes:

        if set(dados[versao]) != set(servicos):

            raise ValueError(
                f"Conjunto de servicos diferente: "
                f"{versao}"
            )

    resultados = []
    resumos = []

    for anterior, atual in zip(
        versoes, versoes[1:]
    ):

        for servico in servicos:

            loc_inicial = dados[primeira][servico]

            loc_anterior = dados[anterior][servico]

            loc_atual = dados[atual][servico]

            resultados.append({
                "versao_anterior": anterior,
                "versao": atual,
                "commit_anterior": commits[anterior],
                "commit": commits[atual],
                "servico": servico,
                "loc_inicial": loc_inicial,
                "loc_anterior": loc_anterior,
                "loc_atual": loc_atual,
                "variacao_loc": (
                    loc_atual - loc_anterior
                ),
                "service_growth_rate": crescimento(
                    loc_anterior, loc_atual
                ),
                "crescimento_acumulado": crescimento(
                    loc_inicial, loc_atual
                )
            })

        total_inicial = sum(
            dados[primeira].values()
        )

        total_anterior = sum(
            dados[anterior].values()
        )

        total_atual = sum(
            dados[atual].values()
        )

        resumos.append({
            "versao_anterior": anterior,
            "versao": atual,
            "commit_anterior": commits[anterior],
            "commit": commits[atual],
            "loc_inicial": total_inicial,
            "loc_anterior": total_anterior,
            "loc_atual": total_atual,
            "variacao_loc": (
                total_atual - total_anterior
            ),
            "growth_rate": crescimento(
                total_anterior, total_atual
            ),
            "crescimento_acumulado": crescimento(
                total_inicial, total_atual
            )
        })

        print(
            anterior, "->", atual,
            "| LOC:", total_atual,
            "| Variacao:",
            total_atual - total_anterior,
            "| Crescimento:",
            crescimento(
                total_anterior, total_atual
            )
        )

    salvar_csv(
        "service_growth_rate.csv",
        resultados
    )

    salvar_csv(
        "growth_rate_por_intervalo.csv",
        resumos
    )

    metadados = {
        "projeto": "TeaStore",
        "fonte": str(args.entrada),
        "ferramenta": "Python e resultados do CLOC",
        "versoes": len(versoes),
        "intervalos": len(resumos),
        "servicos": len(servicos),
        "versao_inicial": primeira,
        "commit_inicial": commits[primeira],
        "commit_final": commits[versoes[-1]],
        "unidade": "percentual",
        "formula": "(LOC atual - LOC anterior) / LOC anterior * 100",
        "denominador_zero": "Nao definido",
        "escopo": "LOC Java de producao"
    }

    (
        SAIDA / "metadados_growth_rate.json"
    ).write_text(
        json.dumps(metadados, indent=4),
        encoding="utf-8"
    )

    print("\nProcessamento finalizado.")
    print("Versoes:", len(versoes))
    print("Intervalos:", len(resumos))
    print("Registros por servico:", len(resultados))
    print("Resultados:", SAIDA)


if __name__ == "__main__":
    main()