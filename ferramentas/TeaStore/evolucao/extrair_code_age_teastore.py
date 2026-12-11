import argparse
import csv
import json
import re
import statistics
import subprocess

from collections import defaultdict
from pathlib import Path


parser = argparse.ArgumentParser()

parser.add_argument(
    "--repo", default="../TeaStore"
)

parser.add_argument(
    "--base",
    default="resultados/TeaStore/centrality/evolucao_teastore"
)

parser.add_argument(
    "--saida",
    default="resultados/TeaStore/evolucao"
)

parser.add_argument(
    "--versao", default=None
)

args = parser.parse_args()

REPO = Path(args.repo).resolve()
BASE = Path(args.base).resolve()
SAIDA = Path(args.saida).resolve()

SAIDA.mkdir(parents=True, exist_ok=True)

SERVICOS = [
    "Auth",
    "Image",
    "Persistence",
    "Recommender",
    "Registry",
    "WebUI"
]

PADRAO = re.compile(
    r"^services/tools\.descartes\.teastore\."
    r"([^/]+)/src/main/java/.+\.java$"
)


def git(*argumentos):

    return subprocess.check_output(
        ["git", "-C", str(REPO),
         "--no-pager", *argumentos]
    ).decode("utf-8", errors="replace")


def identificar_servico(caminho):

    resultado = PADRAO.match(caminho)

    if not resultado:
        return None

    nome = resultado.group(1)

    servico = (
        "WebUI" if nome == "webui"
        else nome.capitalize()
    )

    if servico not in SERVICOS:
        raise ValueError(
            f"Servico desconhecido: {servico}"
        )

    return servico


def identificar_versoes():

    versoes = [
        pasta.name
        for pasta in BASE.iterdir()
        if pasta.is_dir()
        and (
            pasta.name == "HEAD"
            or re.fullmatch(
                r"v\d+\.\d+\.\d+", pasta.name
            )
        )
    ]

    versoes.sort(
        key=lambda v: (
            (1, ()) if v == "HEAD"
            else (
                0,
                tuple(map(int, v[1:].split(".")))
            )
        )
    )

    if args.versao:

        versoes = [
            v for v in versoes
            if v == args.versao
        ]

    if not versoes:
        raise ValueError("Nenhuma versao encontrada")

    return versoes


def calcular_idades(commit, caminho, data_versao):

    resultado = git(
        "blame",
        "--line-porcelain",
        commit,
        "--",
        caminho
    )

    idades = []
    timestamp = None

    for linha in resultado.split("\n"):

        if linha.startswith("committer-time "):

            timestamp = int(
                linha.split(" ", 1)[1]
            )

        elif linha.startswith("\t"):

            if timestamp is None:
                raise ValueError(
                    f"Timestamp ausente: {caminho}"
                )

            idade = (
                data_versao - timestamp
            ) / 86400

            idades.append(idade)

            timestamp = None

    return idades


def resumir(idades):

    if not idades:

        return {
            "linhas_analisadas": 0,
            "code_age_medio": None,
            "code_age_mediano": None,
            "code_age_minimo": None,
            "code_age_maximo": None,
            "desvio_padrao": None,
            "idades_negativas": 0
        }

    return {
        "linhas_analisadas": len(idades),
        "code_age_medio": statistics.mean(idades),
        "code_age_mediano": statistics.median(idades),
        "code_age_minimo": min(idades),
        "code_age_maximo": max(idades),
        "desvio_padrao": statistics.pstdev(idades),
        "idades_negativas": sum(
            idade < 0 for idade in idades
        )
    }


def salvar_csv(nome, registros):

    if not registros:
        raise ValueError(f"Sem registros: {nome}")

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

    if git(
        "rev-parse", "--is-shallow-repository"
    ).strip() != "false":

        raise ValueError("Repositorio superficial")

    versoes = identificar_versoes()

    resultados_servicos = []
    resultados_arquivos = []

    for versao in versoes:

        metadados = json.loads(
            (
                BASE / versao / "arquitetura"
                / "metadados_extracao.json"
            ).read_text(encoding="utf-8-sig")
        )

        commit = metadados["commit"]

        data_versao = int(
            git(
                "show", "-s",
                "--format=%ct",
                commit
            ).strip()
        )

        caminhos = git(
            "ls-tree", "-r", "-z",
            "--name-only", commit
        ).split("\0")

        idades_servicos = defaultdict(list)
        arquivos_servicos = defaultdict(int)

        print(f"\n=== {versao} ===")
        print("Commit:", commit)

        for caminho in caminhos:

            servico = identificar_servico(
                caminho
            )

            if servico is None:
                continue

            idades = calcular_idades(
                commit,
                caminho,
                data_versao
            )

            idades_servicos[servico].extend(
                idades
            )

            arquivos_servicos[servico] += 1

            resultados_arquivos.append({
                "versao": versao,
                "commit": commit,
                "servico": servico,
                "arquivo": caminho,
                **resumir(idades)
            })

        for servico in SERVICOS:

            if arquivos_servicos[servico] == 0:
                raise ValueError(
                    f"Servico sem arquivos: {servico}"
                )

            resumo = resumir(
                idades_servicos[servico]
            )

            resultados_servicos.append({
                "versao": versao,
                "commit": commit,
                "servico": servico,
                "arquivos_java": (
                    arquivos_servicos[servico]
                ),
                **resumo
            })

            print(
                servico,
                "| Arquivos:",
                arquivos_servicos[servico],
                "| Linhas:",
                resumo["linhas_analisadas"],
                "| Code Age:",
                resumo["code_age_medio"]
            )

    salvar_csv(
        "code_age_por_servico.csv",
        resultados_servicos
    )

    salvar_csv(
        "code_age_por_arquivo.csv",
        resultados_arquivos
    )

    metadados = {
        "projeto": "TeaStore",
        "ferramenta": git("--version").strip(),
        "metodo": "git blame --line-porcelain",
        "versoes": len(versoes),
        "escopo": "Java de producao dos servicos",
        "unidade": "dias",
        "data_referencia": "committer timestamp",
        "data_linha": "committer-time",
        "linhas": "Linhas fisicas, incluindo comentarios",
        "agregacao": "Media de todas as linhas do servico",
        "idades_negativas": sum(
            r["idades_negativas"]
            for r in resultados_servicos
        ),
        "historico_anterior_primeira_release": True
    }

    (
        SAIDA / "metadados_code_age.json"
    ).write_text(
        json.dumps(metadados, indent=4),
        encoding="utf-8"
    )

    print("\nProcessamento finalizado.")
    print("Versoes:", len(versoes))
    print("Registros por servico:",
          len(resultados_servicos))
    print("Registros por arquivo:",
          len(resultados_arquivos))
    print("Idades negativas:",
          metadados["idades_negativas"])
    print("Resultados:", SAIDA)


if __name__ == "__main__":
    main()