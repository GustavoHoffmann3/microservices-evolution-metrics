import argparse
import csv
import io
import json
import os
import re
import subprocess
import tempfile
import zipfile

from pathlib import Path
from collections import Counter


parser = argparse.ArgumentParser()

parser.add_argument("--repo", required=True)

parser.add_argument(
    "--saida",
    default="resultados/TeaStore/granularidade"
)

parser.add_argument(
    "--versao",
    default=None,
    help="Analisa somente uma versao, se informada"
)

args = parser.parse_args()

REPO = Path(args.repo).resolve()
SAIDA = Path(args.saida).resolve()

FERRAMENTA = Path(__file__).resolve().parent

JAR = (
    Path.home()
    / ".m2/repository/com/github/javaparser"
    / "javaparser-core/3.26.3"
    / "javaparser-core-3.26.3.jar"
)

SAIDA.mkdir(parents=True, exist_ok=True)


def git(*comandos):

    return subprocess.check_output(
        ["git", "-C", str(REPO), *comandos]
    )


def versoes():

    if args.versao:
        return [args.versao]

    tags = git("tag").decode().splitlines()

    tags = [
        t for t in tags
        if re.fullmatch(r"v\d+\.\d+\.\d+", t)
    ]

    tags.sort(
        key=lambda t: tuple(
            map(int, t[1:].split("."))
        )
    )

    return tags + ["HEAD"]


def servicos(commit):

    arquivos = git(
        "ls-tree", "-r", "--name-only", commit
    ).decode().splitlines()

    resultado = {}

    for arquivo in arquivos:

        m = re.fullmatch(
            r"services/tools\.descartes\.teastore\."
            r"([^/]+)/pom\.xml",
            arquivo
        )

        if m:

            nome = m.group(1)

            resultado[arquivo.rsplit("/", 1)[0]] = (
                "WebUI" if nome == "webui"
                else nome.capitalize()
            )

    return resultado


def salvar(nome, registros):

    if not registros:
        raise ValueError(f"Sem registros: {nome}")

    with open(
        SAIDA / nome,
        "w",
        newline="",
        encoding="utf-8-sig"
    ) as arquivo:

        writer = csv.DictWriter(
            arquivo,
            fieldnames=list(registros[0].keys()),
            delimiter=";"
        )

        writer.writeheader()
        writer.writerows(registros)


def main():

    if not JAR.is_file():
        raise FileNotFoundError(JAR)

    lista_versoes = versoes()

    classes = []
    entidades = []
    wsic = []
    opn = []
    evidencias = []

    print("JavaParser: 3.26.3")
    print("Versoes:", len(lista_versoes))

    with tempfile.TemporaryDirectory() as build:

        subprocess.run(
            [
                "javac",
                "-encoding", "UTF-8",
                "-cp", str(JAR),
                "-d", build,
                str(
                    FERRAMENTA
                    / "ExtratorEstruturaJava.java"
                )
            ],
            check=True
        )

        classpath = os.pathsep.join(
            [build, str(JAR)]
        )

        for versao in lista_versoes:

            commit = git(
                "rev-parse",
                f"{versao}^{{commit}}"
            ).decode().strip()

            print(f"\n=== {versao} ===")
            print("Commit:", commit)

            modulos = servicos(commit)

            if not modulos:
                raise ValueError("Nenhum servico encontrado")

            conteudo = git(
                "archive",
                "--format=zip",
                commit,
                "services",
                "interfaces",
                "utilities"
            )

            with tempfile.TemporaryDirectory() as tmp:

                with zipfile.ZipFile(
                    io.BytesIO(conteudo)
                ) as arquivo:

                    arquivo.extractall(tmp)

                processo = subprocess.run(
                    [
                        "java",
                        "-Dfile.encoding=UTF-8",
                        "-cp", classpath,
                        "ExtratorEstruturaJava",
                        tmp
                    ],
                    capture_output=True,
                    encoding="utf-8",
                    check=True
                )

                if processo.stderr:
                    print(processo.stderr)

                registros = list(
                    csv.DictReader(
                        io.StringIO(processo.stdout),
                        delimiter=";"
                    )
                )

            for registro in registros:

                evidencias.append({
                    "versao": versao,
                    "commit": commit,
                    **registro
                })

            total_rest = 0
            total_rest_sem_registry = 0

            for modulo, nome in modulos.items():

                dados = [
                    r for r in registros
                    if r["modulo"] == modulo
                ]

                contagem = Counter(
                    r["tipo"] for r in dados
                )

                operacoes = [
                    r for r in dados
                    if r["tipo"] == "rest"
                ]

                # Conta cada combinacao de verbo HTTP
                # e rota uma unica vez por servico.
                endpoints = {}

                for r in operacoes:

                    chave = (
                        r["http"],
                        r["rota"]
                    )

                    if chave not in endpoints:
                        endpoints[chave] = r

                    elif (
                        endpoints[chave]["origem"]
                        != r["origem"]
                    ):
                        print(
                            "REVISAR ROTA DUPLICADA:",
                            nome, chave
                        )

                operacoes = list(endpoints.values())

                declaradas = sum(
                    r["origem"] == "declarada"
                    for r in operacoes
                )

                herdadas = sum(
                    r["origem"] == "herdada"
                    for r in operacoes
                )

                quantidade = len(operacoes)

                base = {
                    "versao": versao,
                    "commit": commit,
                    "servico": nome
                }

                classes.append({
                    **base,
                    "number_of_classes": contagem["classe"],
                    "interfaces": contagem["interface"],
                    "enums": contagem["enum"],
                    "servlets": contagem["servlet"]
                })

                entidades.append({
                    **base,
                    "number_of_entities": contagem["entity"]
                })

                wsic.append({
                    **base,
                    "rest_declaradas": declaradas,
                    "rest_herdadas": herdadas,
                    "wsic_rest": quantidade
                })

                total_rest += quantidade

                if nome != "Registry":
                    total_rest_sem_registry += quantidade

                print(
                    f"{nome}: "
                    f"classes={contagem['classe']}, "
                    f"entities={contagem['entity']}, "
                    f"REST={quantidade} "
                    f"(herdadas={herdadas})"
                )

            nms = len(modulos)

            nms_sem_registry = sum(
                s != "Registry"
                for s in modulos.values()
            )

            opn.append({
                "versao": versao,
                "commit": commit,
                "total_rest": total_rest,
                "total_rest_sem_registry": (
                    total_rest_sem_registry
                ),
                "opn_rest_provisorio": total_rest / nms,
                "opn_rest_sem_registry_provisorio": (
                    total_rest_sem_registry
                    / nms_sem_registry
                    if nms_sem_registry else None
                )
            })

    salvar(
        "classes_evolucao_teastore.csv",
        classes
    )

    salvar(
        "entities_evolucao_teastore.csv",
        entidades
    )

    salvar(
        "wsic_evolucao_teastore.csv",
        wsic
    )

    salvar(
        "opn_evolucao_teastore.csv",
        opn
    )

    salvar(
        "evidencias_estrutura.csv",
        evidencias
    )

    metadados = {
        "projeto": "TeaStore",
        "ferramenta": "JavaParser",
        "versao_javaparser": "3.26.3",
        "versoes_analisadas": lista_versoes,
        "escopo": "Java de producao",
        "classes": "Classes nomeadas, sem interfaces e enums",
        "entities": "Classes anotadas com Entity",
        "wsic": "Operacoes REST, peso unitario",
        "opn": "Media REST provisoria, escopo a validar",
        "inclui_servlets_na_wsic": False,
        "inclui_operacoes_herdadas": True,
        "inclui_testes": False,
        "status": "Extracao experimental"
    }

    with open(
        SAIDA / "metadados_estrutura.json",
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
    print("Resultados:", SAIDA)


if __name__ == "__main__":
    main()