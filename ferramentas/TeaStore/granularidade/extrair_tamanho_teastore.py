import argparse
import csv
import io
import json
import re
import subprocess
import tempfile
import zipfile

from pathlib import Path


parser = argparse.ArgumentParser()

parser.add_argument(
    "--repo",
    required=True,
    help="Caminho do repositorio TeaStore"
)

parser.add_argument(
    "--saida",
    default="resultados/TeaStore/granularidade"
)

args = parser.parse_args()

REPO = Path(args.repo).resolve()
SAIDA = Path(args.saida).resolve()

SAIDA.mkdir(parents=True, exist_ok=True)


def git(*comandos):

    return subprocess.check_output(
        ["git", "-C", str(REPO), *comandos]
    )


def identificar_versoes():

    tags = git("tag").decode().splitlines()

    versoes = [
        tag for tag in tags
        if re.fullmatch(r"v\d+\.\d+\.\d+", tag)
    ]

    versoes.sort(
        key=lambda v: tuple(
            map(int, v[1:].split("."))
        )
    )

    versoes.append("HEAD")

    return versoes


def identificar_servicos(commit):

    arquivos = git(
        "ls-tree", "-r", "--name-only", commit
    ).decode().splitlines()

    servicos = []

    for arquivo in arquivos:

        resultado = re.fullmatch(
            r"services/tools\.descartes\.teastore\."
            r"([^/]+)/pom\.xml",
            arquivo
        )

        if resultado:

            nome = resultado.group(1)

            servicos.append({
                "nome": (
                    "WebUI" if nome == "webui"
                    else nome.capitalize()
                ),
                "modulo": arquivo.rsplit("/", 1)[0]
            })

    return servicos


def calcular_loc(pasta):

    if not pasta.exists():
        raise FileNotFoundError(pasta)

    if not any(pasta.rglob("*.java")):

        return {
            "nFiles": 0,
            "blank": 0,
            "comment": 0,
            "code": 0
        }

    resultado = subprocess.run(
        [
            "cloc",
            str(pasta),
            "--include-lang=Java",
            "--json",
            "--quiet"
        ],
        capture_output=True,
        text=True,
        check=True
    )

    dados = json.loads(resultado.stdout)

    return dados["Java"]


def salvar_csv(nome, dados):

    if not dados:
        raise ValueError(f"Sem dados: {nome}")

    with open(
        SAIDA / nome,
        "w",
        newline="",
        encoding="utf-8-sig"
    ) as arquivo:

        writer = csv.DictWriter(
            arquivo,
            fieldnames=list(dados[0].keys()),
            delimiter=";"
        )

        writer.writeheader()
        writer.writerows(dados)


def main():

    versoes = identificar_versoes()

    resultados_loc = []
    resultados_nms = []
    resultados_resumo = []

    cloc_versao = subprocess.check_output(
        ["cloc", "--version"],
        text=True
    ).strip()

    print("CLOC:", cloc_versao)
    print("Versoes encontradas:", len(versoes))

    for versao in versoes:

        commit = git(
            "rev-parse",
            f"{versao}^{{commit}}"
        ).decode().strip()

        print(f"\n=== {versao} ===")
        print("Commit:", commit)

        servicos = identificar_servicos(commit)

        if not servicos:
            raise ValueError(
                f"Nenhum servico em {versao}"
            )

        nms_total = len(servicos)

        nms_sem_registry = sum(
            s["nome"] != "Registry"
            for s in servicos
        )

        loc_total = 0
        loc_sem_registry = 0

        # Exporta o codigo versionado para uma pasta
        # temporaria, sem alterar o repositorio.

        conteudo = git(
            "archive",
            "--format=zip",
            commit,
            "services"
        )

        with tempfile.TemporaryDirectory() as tmp:

            pasta_tmp = Path(tmp)

            with zipfile.ZipFile(
                io.BytesIO(conteudo)
            ) as zip_git:

                zip_git.extractall(pasta_tmp)

            for servico in servicos:

                codigo = (
                    pasta_tmp
                    / servico["modulo"]
                    / "src/main/java"
                )

                dados = calcular_loc(codigo)

                loc = dados["code"]

                loc_total += loc

                if servico["nome"] != "Registry":
                    loc_sem_registry += loc

                resultados_loc.append({
                    "versao": versao,
                    "commit": commit,
                    "servico": servico["nome"],
                    "arquivos_java": dados["nFiles"],
                    "linhas_vazias": dados["blank"],
                    "linhas_comentario": dados["comment"],
                    "loc": loc
                })

                print(
                    f"{servico['nome']}: "
                    f"{loc} LOC"
                )

        resultados_nms.append({
            "versao": versao,
            "commit": commit,
            "nms_total": nms_total,
            "nms_sem_registry": nms_sem_registry
        })

        resultados_resumo.append({
            "versao": versao,
            "commit": commit,
            "nms_total": nms_total,
            "nms_sem_registry": nms_sem_registry,
            "loc_total": loc_total,
            "loc_sem_registry": loc_sem_registry,
            "loc_media": loc_total / nms_total,
            "loc_media_sem_registry": (
                loc_sem_registry / nms_sem_registry
                if nms_sem_registry else None
            )
        })

        print("NMS:", nms_total)
        print("LOC total:", loc_total)

    salvar_csv(
        "loc_evolucao_teastore.csv",
        resultados_loc
    )

    salvar_csv(
        "nms_evolucao_teastore.csv",
        resultados_nms
    )

    salvar_csv(
        "resumo_tamanho_teastore.csv",
        resultados_resumo
    )

    metadados = {
        "projeto": "TeaStore",
        "ferramenta_loc": "CLOC",
        "versao_cloc": cloc_versao,
        "quantidade_versoes": len(versoes),
        "versoes": versoes,
        "escopo": "Java de producao em src/main/java",
        "inclui_testes": False,
        "inclui_modulos_compartilhados": False
    }

    with open(
        SAIDA / "metadados_tamanho.json",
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