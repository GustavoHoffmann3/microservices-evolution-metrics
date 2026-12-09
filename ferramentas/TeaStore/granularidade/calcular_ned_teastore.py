import argparse
import csv
import json

from pathlib import Path
from collections import defaultdict


parser = argparse.ArgumentParser()

parser.add_argument(
    "--entrada",
    default=(
        "resultados/TeaStore/granularidade/"
        "classes_evolucao_teastore.csv"
    )
)

parser.add_argument(
    "--saida",
    default="resultados/TeaStore/granularidade"
)

parser.add_argument("--minimo", type=int, default=5)
parser.add_argument("--maximo", type=int, default=20)

args = parser.parse_args()

ENTRADA = Path(args.entrada)
SAIDA = Path(args.saida)

SAIDA.mkdir(parents=True, exist_ok=True)

if args.minimo < 1 or args.maximo < args.minimo:
    parser.error("Intervalo de classes invalido")


def carregar_dados():

    versoes = defaultdict(list)
    chaves = set()

    with open(
        ENTRADA,
        encoding="utf-8-sig",
        newline=""
    ) as arquivo:

        leitor = csv.DictReader(
            arquivo,
            delimiter=";"
        )

        for linha in leitor:

            chave = (
                linha["versao"],
                linha["commit"],
                linha["servico"]
            )

            if chave in chaves:
                raise ValueError(
                    f"Registro duplicado: {chave}"
                )

            chaves.add(chave)

            linha["number_of_classes"] = int(
                linha["number_of_classes"]
            )

            if linha["number_of_classes"] < 0:
                raise ValueError("Quantidade invalida")

            versoes[
                (linha["versao"], linha["commit"])
            ].append(linha)

    return versoes


def calcular_ned(servicos):

    total_classes = sum(
        s["number_of_classes"]
        for s in servicos
    )

    nao_extremos = [
        s for s in servicos
        if args.minimo <= s["number_of_classes"]
        <= args.maximo
    ]

    classes_nao_extremas = sum(
        s["number_of_classes"]
        for s in nao_extremos
    )

    ned = (
        classes_nao_extremas / total_classes
        if total_classes > 0 else None
    )

    return {
        "total_servicos": len(servicos),
        "total_classes": total_classes,
        "servicos_nao_extremos": len(nao_extremos),
        "servicos_extremos": (
            len(servicos) - len(nao_extremos)
        ),
        "classes_nao_extremas": classes_nao_extremas,
        "classes_extremas": (
            total_classes - classes_nao_extremas
        ),
        "ned": ned
    }


def salvar_csv(nome, dados):

    if not dados:
        raise ValueError("Nenhum resultado encontrado")

    with open(
        SAIDA / nome,
        "w",
        encoding="utf-8-sig",
        newline=""
    ) as arquivo:

        escritor = csv.DictWriter(
            arquivo,
            fieldnames=list(dados[0].keys()),
            delimiter=";"
        )

        escritor.writeheader()
        escritor.writerows(dados)


def main():

    versoes = carregar_dados()

    resultados = []
    evidencias = []

    for (versao, commit), servicos in versoes.items():

        print(f"\n=== {versao} ===")

        modelos = {
            "com_registry": servicos,
            "sem_registry": [
                s for s in servicos
                if s["servico"] != "Registry"
            ]
        }

        for modelo, dados in modelos.items():

            resultado = calcular_ned(dados)

            resultados.append({
                "versao": versao,
                "commit": commit,
                "modelo": modelo,
                "limite_minimo": args.minimo,
                "limite_maximo": args.maximo,
                **resultado
            })

            for servico in dados:

                classes = servico["number_of_classes"]

                if classes < args.minimo:
                    classificacao = "abaixo"

                elif classes > args.maximo:
                    classificacao = "acima"

                else:
                    classificacao = "nao_extremo"

                evidencias.append({
                    "versao": versao,
                    "commit": commit,
                    "modelo": modelo,
                    "servico": servico["servico"],
                    "classes": classes,
                    "classificacao": classificacao
                })

            valor = resultado["ned"]

            print(
                f"{modelo}: NED="
                + (
                    f"{valor:.6f}"
                    if valor is not None
                    else "indefinido"
                )
            )

    salvar_csv(
        "ned_evolucao_teastore.csv",
        resultados
    )

    salvar_csv(
        "evidencias_ned_teastore.csv",
        evidencias
    )

    metadados = {
        "projeto": "TeaStore",
        "metrica": "Non-Extreme Distribution",
        "ferramenta": "Python",
        "entrada": str(ENTRADA),
        "unidade": "Classes Java nomeadas",
        "limite_minimo_inclusivo": args.minimo,
        "limite_maximo_inclusivo": args.maximo,
        "formula": (
            "classes_em_servicos_nao_extremos"
            " / total_classes"
        ),
        "versoes_analisadas": len(versoes),
        "modelos": [
            "com_registry",
            "sem_registry"
        ],
        "referencia": (
            "https://cdn.aaai.org/ojs/16079/"
            "16079-13-19573-1-2-20210518.pdf"
        )
    }

    with open(
        SAIDA / "metadados_ned.json",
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
    print("Registros NED:", len(resultados))
    print("Evidencias:", len(evidencias))


if __name__ == "__main__":
    main()