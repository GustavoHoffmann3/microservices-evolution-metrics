import argparse
import csv
import hashlib
import json
import re
import subprocess

from collections import defaultdict
from datetime import datetime
from importlib.metadata import version
from itertools import combinations
from pathlib import Path

from pydriller import Repository


parser = argparse.ArgumentParser()

parser.add_argument(
    "--repo",
    default="../TeaStore"
)

parser.add_argument(
    "--saida",
    default="resultados/TeaStore/evolucao"
)

parser.add_argument(
    "--base",
    default=(
        "resultados/TeaStore/centrality/"
        "evolucao_teastore"
    )
)

parser.add_argument(
    "--versao",
    default=None,
    help="Versao final do intervalo a analisar"
)

args = parser.parse_args()

REPO = Path(args.repo).resolve()
SAIDA = Path(args.saida).resolve()
BASE = Path(args.base).resolve()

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
        [
            "git", "-C", str(REPO),
            "--no-pager", *argumentos
        ],
        encoding="utf-8"
    ).strip()


def identificar_servico(caminho):

    if not caminho:
        return None

    caminho = caminho.replace("\\", "/")

    resultado = PADRAO.match(caminho)

    if not resultado:
        return None

    nome = resultado.group(1)

    servico = (
        "WebUI"
        if nome == "webui"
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
            re.fullmatch(
                r"v\d+\.\d+\.\d+", pasta.name
            )
            or pasta.name == "HEAD"
        )
    ]

    versoes.sort(
        key=lambda v: (
            (1, ())
            if v == "HEAD"
            else (
                0,
                tuple(map(int, v[1:].split(".")))
            )
        )
    )

    resultado = []

    for versao in versoes:

        arquivo = (
            BASE / versao / "arquitetura"
            / "metadados_extracao.json"
        )

        metadados = json.loads(
            arquivo.read_text(
                encoding="utf-8-sig"
            )
        )

        commit = metadados["commit"]

        hash_confirmado = git(
            "rev-parse",
            f"{commit}^{{commit}}"
        )

        data = git(
            "show", "-s",
            "--format=%cI",
            hash_confirmado
        )

        resultado.append({
            "versao": versao,
            "commit": hash_confirmado,
            "data": datetime.fromisoformat(data.replace("Z", "+00:00"))
        })

    if len(resultado) < 2:
        raise ValueError(
            "Versoes insuficientes"
        )

    return resultado


def identificar_autor(commit):

    email = (
        commit.author.email or ""
    ).strip().lower()

    nome = (
        commit.author.name or ""
    ).strip().lower()

    if email:
        identidade = email

    elif nome:
        identidade = "nome:" + nome

    else:
        return None, False

    bot = (
        "[bot]" in nome
        or "[bot]" in email
        or nome in {
            "github action",
            "github-actions",
            "dependabot"
        }
        or email == "action@github.com"
    )

    identificador = hashlib.sha256(
        identidade.encode("utf-8")
    ).hexdigest()

    return identificador, bot


def salvar_csv(nome, registros, campos):

    with open(
        SAIDA / nome,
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
        writer.writerows(registros)


def main():

    if git(
        "rev-parse", "--is-shallow-repository"
    ) != "false":

        raise ValueError(
            "Repositorio superficial"
        )

    versoes = identificar_versoes()

    intervalos = list(
        zip(versoes, versoes[1:])
    )

    if args.versao:

        intervalos = [
            (a, b)
            for a, b in intervalos
            if b["versao"] == args.versao
        ]

        if not intervalos:
            raise ValueError(
                "Intervalo nao encontrado"
            )

    # Identifica os commits exatos de cada intervalo.

    mapa_commits = {}
    informacoes = {}

    for anterior, posterior in intervalos:

        inicio = anterior["commit"]
        fim = posterior["commit"]

        subprocess.run(
            [
                "git", "-C", str(REPO),
                "merge-base", "--is-ancestor",
                inicio, fim
            ],
            check=True
        )

        nome = posterior["versao"]

        hashes = git(
            "rev-list",
            "--no-merges",
            f"{inicio}..{fim}"
        ).splitlines()

        dias = (
            posterior["data"]
            - anterior["data"]
        ).total_seconds() / 86400

        informacoes[nome] = {
            "versao_anterior": anterior["versao"],
            "versao": nome,
            "commit_anterior": inicio,
            "commit": fim,
            "data_anterior": anterior["data"].isoformat(),
            "data": posterior["data"].isoformat(),
            "duracao_dias": dias,
            "commits_repositorio": len(hashes)
        }

        for hash_commit in hashes:

            if hash_commit in mapa_commits:
                raise ValueError(
                    "Commit em intervalos diferentes"
                )

            mapa_commits[hash_commit] = nome

    print("PyDriller:", version("pydriller"))
    print("Intervalos:", len(intervalos))
    print("Commits esperados:", len(mapa_commits))

    dados = defaultdict(
        lambda: defaultdict(
            lambda: {
                "commits": set(),
                "commits_conteudo": set(),
                "autores": set(),
                "autores_sem_bots": set(),
                "adicionadas": 0,
                "removidas": 0,
                "arquivos": 0
            }
        )
    )

    resumos = defaultdict(list)

    evidencias = []
    revisao = []
    processados = set()

    repositorio = Repository(
        str(REPO),
        to_commit=versoes[-1]["commit"],
        only_no_merge=True
    )

    for commit in repositorio.traverse_commits():

        intervalo = mapa_commits.get(
            commit.hash
        )

        if intervalo is None:
            continue

        if commit.hash in processados:
            raise ValueError(
                "Commit duplicado"
            )

        processados.add(commit.hash)

        autor, bot = identificar_autor(commit)

        alteracoes = defaultdict(
            lambda: {
                "adicionadas": 0,
                "removidas": 0,
                "arquivos": 0
            }
        )

        total_arquivos = 0

        for arquivo in commit.modified_files:

            origem = identificar_servico(
                arquivo.old_path
            )

            destino = identificar_servico(
                arquivo.new_path
            )

            if not origem and not destino:
                continue

            tipo = arquivo.change_type.name

            adicionadas = arquivo.added_lines
            removidas = arquivo.deleted_lines

            # Movimentos entre servicos ou entre
            # o escopo Java e outros modulos.
            # Nao atribuir churn ambiguo.

            if (
                tipo == "RENAME"
                and origem != destino
            ):

                revisao.append({
                    "versao": intervalo,
                    "commit": commit.hash,
                    "old_path": arquivo.old_path,
                    "new_path": arquivo.new_path,
                    "adicionadas": adicionadas,
                    "removidas": removidas,
                    "motivo": "Renomeacao entre escopos"
                })

                continue

            servico = destino or origem

            registro = alteracoes[servico]

            registro["adicionadas"] += adicionadas
            registro["removidas"] += removidas
            registro["arquivos"] += 1

            total_arquivos += 1

            evidencias.append({
                "versao": intervalo,
                "commit": commit.hash,
                "servico": servico,
                "old_path": arquivo.old_path,
                "new_path": arquivo.new_path,
                "tipo": tipo,
                "adicionadas": adicionadas,
                "removidas": removidas
            })

        if not alteracoes:
            continue

        servicos = sorted(alteracoes)

        servicos_conteudo = []

        total_adicionadas = 0
        total_removidas = 0

        for servico, alteracao in alteracoes.items():

            registro = dados[intervalo][servico]

            registro["commits"].add(commit.hash)

            if autor is not None:

                registro["autores"].add(autor)

                if not bot:
                    registro["autores_sem_bots"].add(
                        autor
                    )

            for campo in (
                "adicionadas",
                "removidas",
                "arquivos"
            ):

                registro[campo] += alteracao[campo]

            total_adicionadas += (
                alteracao["adicionadas"]
            )

            total_removidas += (
                alteracao["removidas"]
            )

            if (
                alteracao["adicionadas"]
                + alteracao["removidas"]
                > 0
            ):

                registro["commits_conteudo"].add(
                    commit.hash
                )

                servicos_conteudo.append(servico)

        resumos[intervalo].append({
            "versao": intervalo,
            "commit": commit.hash,
            "data": commit.committer_date.isoformat(),
            "autor_id": autor,
            "bot_conhecido": bot,
            "servicos": ",".join(servicos),
            "quantidade_servicos": len(servicos),
            "change_set_size": total_arquivos,
            "adicionadas": total_adicionadas,
            "removidas": total_removidas,
            "code_churn": (
                total_adicionadas
                + total_removidas
            ),
            "cross_service": len(servicos) >= 2,
            "cross_service_conteudo": (
                len(servicos_conteudo) >= 2
            )
        })

    if processados != set(mapa_commits):

        faltantes = (
            set(mapa_commits) - processados
        )

        raise ValueError(
            f"Commits nao processados: {len(faltantes)}"
        )

    resultados_servicos = []
    resultados_pares = []
    resultados_intervalos = []
    resultados_commits = []

    for intervalo, info in informacoes.items():

        dias = info["duracao_dias"]
        commits = resumos[intervalo]

        n = len(commits)

        cross = sum(
            c["cross_service"] for c in commits
        )

        cross_conteudo = sum(
            c["cross_service_conteudo"]
            for c in commits
        )

        commits_conteudo = sum(
            c["code_churn"] > 0
            for c in commits
        )

        churn_total = sum(
            c["code_churn"] for c in commits
        )

        resultados_intervalos.append({
            **info,
            "commits_servicos": n,
            "commits_com_conteudo": commits_conteudo,
            "code_churn": churn_total,
            "cross_service_commits": cross,
            "cross_service_changes": (
                cross / n if n else None
            ),
            "cross_service_changes_conteudo": (
                cross_conteudo / commits_conteudo
                if commits_conteudo else None
            ),
            "change_set_size_medio": (
                sum(
                    c["change_set_size"]
                    for c in commits
                ) / n
                if n else None
            )
        })

        resultados_commits.extend(commits)

        for servico in SERVICOS:

            d = dados[intervalo][servico]

            quantidade = len(d["commits"])

            resultados_servicos.append({
                **info,
                "servico": servico,
                "number_of_commits": quantidade,
                "commits_com_conteudo": len(
                    d["commits_conteudo"]
                ),
                "number_of_contributors": len(
                    d["autores"]
                ),
                "contributors_sem_bots": len(
                    d["autores_sem_bots"]
                ),
                "adicionadas": d["adicionadas"],
                "removidas": d["removidas"],
                "code_churn": (
                    d["adicionadas"]
                    + d["removidas"]
                ),
                "change_frequency": (
                    quantidade / dias
                    if dias > 0 else None
                ),
                "arquivos_alterados_acumulados": (
                    d["arquivos"]
                )
            })

        for a, b in combinations(SERVICOS, 2):

            ca = dados[intervalo][a]["commits"]
            cb = dados[intervalo][b]["commits"]

            intersecao = ca & cb
            uniao = ca | cb

            resultados_pares.append({
                **info,
                "servico_a": a,
                "servico_b": b,
                "commits_a": len(ca),
                "commits_b": len(cb),
                "change_coupling": len(intersecao),
                "change_coupling_jaccard": (
                    len(intersecao) / len(uniao)
                    if uniao else None
                )
            })

        # Validacao do churn consolidado.

        soma_churn = sum(
            dados[intervalo][s]["adicionadas"]
            + dados[intervalo][s]["removidas"]
            for s in SERVICOS
        )

        if soma_churn != churn_total:
            raise ValueError(
                "Divergencia no Code Churn"
            )

        print(
            f"{info['versao_anterior']} -> "
            f"{intervalo}: "
            f"commits={n}, "
            f"churn={churn_total}, "
            f"cross-service={cross}"
        )

    salvar_csv(
        "historico_por_servico.csv",
        resultados_servicos,
        list(resultados_servicos[0])
    )

    salvar_csv(
        "historico_por_intervalo.csv",
        resultados_intervalos,
        list(resultados_intervalos[0])
    )

    salvar_csv(
        "change_coupling_teastore.csv",
        resultados_pares,
        list(resultados_pares[0])
    )

    salvar_csv(
        "historico_por_commit.csv",
        resultados_commits,
        [
            "versao", "commit", "data",
            "autor_id", "bot_conhecido",
            "servicos", "quantidade_servicos",
            "change_set_size", "adicionadas",
            "removidas", "code_churn",
            "cross_service",
            "cross_service_conteudo"
        ]
    )

    salvar_csv(
        "evidencias_historico.csv",
        evidencias,
        [
            "versao", "commit", "servico",
            "old_path", "new_path", "tipo",
            "adicionadas", "removidas"
        ]
    )

    salvar_csv(
        "revisao_historico.csv",
        revisao,
        [
            "versao", "commit",
            "old_path", "new_path",
            "adicionadas", "removidas",
            "motivo"
        ]
    )

    metadados = {
        "projeto": "TeaStore",
        "ferramenta": "PyDriller",
        "versao_pydriller": version("pydriller"),
        "escopo": "Java de producao dos servicos",
        "intervalos": len(intervalos),
        "commits_git_processados": len(processados),
        "commits_com_alteracoes_no_escopo": len(
            resultados_commits
        ),
        "renomeacoes_para_revisao": len(revisao),
        "merge_commits": "Excluidos",
        "primeira_versao": versoes[0]["versao"],
        "commit_final": versoes[-1]["commit"],
        "data_utilizada": "committer_date",
        "autores": "Identidades por email com SHA-256",
        "change_frequency": "Commits por dia",
        "churn": "Linhas fisicas adicionadas e removidas",
        "change_coupling": "Coalteracao e Jaccard",
        "renomeacoes_sem_churn": "Incluidas nas contagens",
        "movimentos_entre_escopos": "Revisao separada",
        "bots": "Identificacao por heuristica",
        "modulos_compartilhados": "Excluidos"
    }

    (SAIDA / "metadados_historico.json").write_text(
        json.dumps(
            metadados,
            indent=4,
            ensure_ascii=False
        ),
        encoding="utf-8"
    )

    print("\nProcessamento finalizado.")
    print("Intervalos:", len(intervalos))
    print("Commits processados:", len(processados))
    print("Registros por servico:", len(resultados_servicos))
    print("Registros de pares:", len(resultados_pares))
    print("Commits no escopo:", len(resultados_commits))
    print("Evidencias:", len(evidencias))
    print("Itens para revisao:", len(revisao))
    print("Resultados:", SAIDA)


if __name__ == "__main__":
    main()