
import argparse
import csv
import json
import re
import xml.etree.ElementTree as ET

from pathlib import Path
from collections import defaultdict
from itertools import combinations

from extrair_independencia_dados_teastore import (
    BASE,
    SERVICOS,
    VERSOES,
    git,
    carregar_commits
)


SAIDA_PADRAO = BASE / "arquitetura"

METRICAS = [
    "shared_database",
    "shared_persistence",
    "cross_service_data_access"
]

PADRAO_DEPENDENCIA = re.compile(
    r"persistence|hibernate|eclipselink|jdbc"
    r"|mysql|mariadb|hsqldb",
    re.IGNORECASE
)


def carregar_csv(caminho):

    with caminho.open(
        encoding="utf-8-sig",
        newline=""
    ) as arquivo:

        return list(csv.DictReader(
            arquivo,
            delimiter=";"
        ))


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


def booleano(valor):

    if valor not in {"True", "False"}:
        raise ValueError(
            f"Booleano invalido: {valor}"
        )

    return valor == "True"


def verificar_maven(versao, commit):

    registros = []

    for modulo, servico in SERVICOS.items():

        caminho = (
            "services/tools.descartes.teastore."
            f"{modulo}/pom.xml"
        )

        raiz = ET.fromstring(
            git("show", f"{commit}:{caminho}")
        )

        for elemento in raiz.iter():
            elemento.tag = elemento.tag.split("}")[-1]

        candidatas = []

        for dep in raiz.findall(
            "./dependencies/dependency"
        ):

            grupo = dep.findtext("groupId", "")
            artefato = dep.findtext("artifactId", "")
            escopo = dep.findtext("scope", "compile")

            if escopo == "test":
                continue

            if servico == "Persistence":
                continue

            if PADRAO_DEPENDENCIA.search(
                grupo + ":" + artefato
            ):

                candidatas.append(
                    grupo + ":" + artefato
                )

        registros.append({
            "versao": versao,
            "commit": commit,
            "servico": servico,
            "arquivo": caminho,
            "pom_analisado": True,
            "quantidade_dependencias_candidatas":
                len(candidatas),
            "dependencias_candidatas":
                "|".join(sorted(candidatas))
        })

    return registros


def detectar_ocorrencias(
    acessos_diretos,
    componentes_compartilhados,
    acessos_indevidos
):

    # Recebe fatos estruturados previamente
    # identificados ou revisados.
    #
    # Nao transforma referencias lexicais
    # automaticamente em violacoes.

    bancos = defaultdict(set)

    for servico, banco in acessos_diretos:

        if banco:
            bancos[banco].add(servico)

    shared_database = []

    for banco, servicos in sorted(bancos.items()):

        if len(servicos) >= 2:

            pares = list(combinations(
                sorted(servicos), 2
            ))

            shared_database.append({
                "banco": banco,
                "servicos": "|".join(
                    sorted(servicos)
                ),
                "quantidade_servicos": len(servicos),
                "quantidade_pares": len(pares)
            })

    componentes = defaultdict(set)

    for servico, componente in (
        componentes_compartilhados
    ):

        componentes[componente].add(servico)

    shared_persistence = []

    for componente, servicos in sorted(
        componentes.items()
    ):

        if len(servicos) >= 2:

            shared_persistence.append({
                "componente": componente,
                "servicos": "|".join(
                    sorted(servicos)
                ),
                "quantidade_servicos": len(servicos)
            })

    cross_service = [
        {
            "origem": origem,
            "proprietario_dados": destino
        }
        for origem, destino in sorted(
            set(acessos_indevidos)
        )
        if origem != destino
    ]

    return {
        "shared_database": shared_database,
        "shared_persistence": shared_persistence,
        "cross_service_data_access": cross_service
    }


def classificar(ocorrencias, pendencias):

    if pendencias:

        return {
            "valor": None,
            "estado": "Inconclusivo",
            "ocorrencias_confirmadas":
                len(ocorrencias)
        }

    return {
        "valor": len(ocorrencias),
        "estado": (
            "Identificado"
            if ocorrencias
            else "Nao identificado"
        ),
        "ocorrencias_confirmadas": len(ocorrencias)
    }


def testar_algoritmos():

    # 1. Bancos independentes.

    r = detectar_ocorrencias(
        [("A", "db_a"), ("B", "db_b")],
        [],
        []
    )

    assert all(not v for v in r.values())

    # 2. Banco compartilhado diretamente.

    r = detectar_ocorrencias(
        [("A", "db"), ("B", "db")],
        [],
        []
    )

    assert len(r["shared_database"]) == 1

    assert (
        r["shared_database"][0]
        ["quantidade_pares"] == 1
    )

    # 3. Repositorio compartilhado.

    r = detectar_ocorrencias(
        [("A", "db_a"), ("B", "db_b")],
        [
            ("A", "SharedRepository"),
            ("B", "SharedRepository")
        ],
        []
    )

    assert len(r["shared_persistence"]) == 1

    assert not r["shared_database"]

    # 4. Acesso aos dados de outro servico.

    r = detectar_ocorrencias(
        [("A", "db_b"), ("B", "db_b")],
        [],
        [("A", "B")]
    )

    assert len(r["shared_database"]) == 1

    assert len(
        r["cross_service_data_access"]
    ) == 1

    # 5. REST e DTOs nao sao inseridos
    # como acessos diretos ou componentes ORM.

    r = detectar_ocorrencias(
        [("B", "db_b")],
        [],
        []
    )

    assert all(not v for v in r.values())

    # 6. Evidencia inconclusiva.

    r = classificar([], ["Banco nao resolvido"])

    assert r["valor"] is None

    assert r["estado"] == "Inconclusivo"

    # 7. Ausencia de ocorrencias no escopo.

    r = classificar([], [])

    assert r["valor"] == 0

    assert r["estado"] == "Nao identificado"

    # 8. Ocorrencia positiva.

    r = classificar([{"banco": "db"}], [])

    assert r["valor"] == 1

    assert r["estado"] == "Identificado"

    # 9. Registros duplicados nao inflam a metrica.

    r = detectar_ocorrencias(
        [
            ("A", "db"),
            ("A", "db"),
            ("B", "db")
        ],
        [],
        [("A", "B"), ("A", "B")]
    )

    assert len(r["shared_database"]) == 1

    assert len(
        r["cross_service_data_access"]
    ) == 1

    print("Nove testes de classificacao: OK")


def selecionar(linhas, versao, commit):

    registros = [
        r for r in linhas
        if r["versao"] == versao
    ]

    if any(
        r["commit"] != commit
        for r in registros
    ):

        raise ValueError(
            f"Commit divergente: {versao}"
        )

    return registros


def main():

    parser = argparse.ArgumentParser()

    parser.add_argument(
        "--versao",
        choices=VERSOES
    )

    parser.add_argument(
        "--entrada",
        type=Path,
        default=SAIDA_PADRAO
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

    commits = carregar_commits()

    versoes = (
        [args.versao]
        if args.versao
        else VERSOES
    )

    entrada = args.entrada.resolve()

    arquivos = {
        "resumo":
            "independencia_dados_por_versao.csv",
        "servicos":
            "independencia_dados_por_servico.csv",
        "configuracoes":
            "configuracoes_persistence.csv",
        "evidencias":
            "evidencias_independencia_dados.csv",
        "rest":
            "acessos_rest_persistence.csv",
        "revisoes":
            "revisao_independencia_dados.csv",
        "validacoes":
            "validacao_independencia_dados.csv"
    }

    fontes = {
        nome: carregar_csv(entrada / caminho)
        for nome, caminho in arquivos.items()
    }

    resultados = []
    maven = []
    validacoes = []
    pendencias = []
    ocorrencias_totais = {
        m: [] for m in METRICAS
    }

    for versao in versoes:

        commit = commits[versao]

        prefixo = {
            "versao": versao,
            "commit": commit
        }

        dados = {
            nome: selecionar(
                linhas, versao, commit
            )
            for nome, linhas in fontes.items()
        }

        if len(dados["resumo"]) != 1:
            raise ValueError(
                f"Resumo invalido: {versao}"
            )

        if len(dados["servicos"]) != 6:
            raise ValueError(
                f"Cobertura invalida: {versao}"
            )

        if {
            r["servico"]
            for r in dados["servicos"]
        } != set(SERVICOS.values()):

            raise ValueError(
                f"Servicos invalidos: {versao}"
            )

        if len(dados["validacoes"]) != 1:
            raise ValueError(
                f"Validacao ausente: {versao}"
            )

        validacao = dados["validacoes"][0]

        if not (
            booleano(validacao["commit_verificado"])
            and booleano(
                validacao["coleta_concluida"]
            )
            and int(
                validacao["cobertura_servicos"]
            ) == 6
        ):

            raise ValueError(
                f"Coleta invalida: {versao}"
            )

        resumo = dados["resumo"][0]

        diretos = {
            r["servico"]
            for r in dados["servicos"]
            if booleano(
                r["candidato_acesso_direto"]
            )
        }

        consumidores = {
            r["servico"]
            for r in dados["servicos"]
            if booleano(
                r["consumidor_rest_identificado"]
            )
        }

        if len(diretos) != int(
            resumo["servicos_acesso_direto_candidatos"]
        ):

            raise ValueError(
                f"Acessos inconsistentes: {versao}"
            )

        if len(consumidores) != int(
            resumo["consumidores_rest"]
        ):

            raise ValueError(
                f"Consumidores inconsistentes: {versao}"
            )

        if consumidores != {
            r["origem"]
            for r in dados["rest"]
        }:

            raise ValueError(
                f"Evidencias REST divergentes: {versao}"
            )

        if len(dados["rest"]) != sum(
            int(r["chamadas_rest_persistence"])
            for r in dados["servicos"]
        ):

            raise ValueError(
                f"Chamadas REST divergentes: {versao}"
            )

        if len({
            r["arquivo"]
            for r in dados["configuracoes"]
        }) != int(
            resumo["configuracoes_persistence"]
        ):

            raise ValueError(
                f"Configuracoes divergentes: {versao}"
            )

        if len(dados["revisoes"]) != int(
            resumo["registros_para_revisao"]
        ):

            raise ValueError(
                f"Revisoes divergentes: {versao}"
            )

        entidades = sum(
            int(r["entidades_jpa"])
            for r in dados["servicos"]
        )

        if entidades != int(
            resumo["entidades_jpa"]
        ):

            raise ValueError(
                f"Entidades divergentes: {versao}"
            )

        if entidades != sum(
            r["tipo"] == "entidade_jpa"
            for r in dados["evidencias"]
        ):

            raise ValueError(
                f"Evidencias ORM divergentes: {versao}"
            )

        poms = verificar_maven(
            versao, commit
        )

        maven.extend(poms)

        dependencias_candidatas = sum(
            r["quantidade_dependencias_candidatas"]
            for r in poms
        )

        motivos = []

        # Regra conservadora especifica ao TeaStore.
        # Qualquer mudanca no perfil conhecido exige
        # investigacao em vez de assumir valor zero.

        if diretos != {"Persistence"}:

            motivos.append(
                "Perfil de acesso direto diferente"
            )

        if consumidores != {
            "Auth", "Image",
            "Recommender", "WebUI"
        }:

            motivos.append(
                "Perfil de consumidores REST diferente"
            )

        if not dados["configuracoes"]:

            motivos.append(
                "Configuracao de persistencia ausente"
            )

        if any(
            r["servico"] != "Persistence"
            for r in dados["configuracoes"]
        ):

            motivos.append(
                "Configuracao externa ao Persistence"
            )

        if int(
            resumo["arquivos_compartilhados_suspeitos"]
        ) > 0:

            motivos.append(
                "Modulo compartilhado suspeito"
            )

        if dados["revisoes"]:

            motivos.append(
                "Ocorrencias pendentes de revisao"
            )

        if dependencias_candidatas > 0:

            motivos.append(
                "Dependencias Maven candidatas"
            )

        if any(
            r["servico"] != "Persistence"
            and (
                int(r["arquivos_jpa_jdbc"]) > 0
                or int(
                    r["arquivos_operacoes_diretas"]
                ) > 0
                or int(
                    r["importacoes_persistence_externo"]
                ) > 0
                or int(r["entidades_jpa"]) > 0
            )
            for r in dados["servicos"]
        ):

            motivos.append(
                "Evidencia externa ao Persistence"
            )

        if entidades != 6:

            motivos.append(
                "Quantidade de entidades diferente"
            )

        # No perfil conhecido do TeaStore,
        # a revisao anterior identificou somente
        # o Persistence como responsavel pelo
        # acesso relacional.
        #
        # Nenhum componente ORM compartilhado
        # ou acesso indevido foi confirmado.
        #
        # A ausencia de evidencias e limitada
        # ao escopo da analise estatica.

        acessos_identificados = (
            [("Persistence", "teadb")]
            if not motivos
            else []
        )

        ocorrencias = detectar_ocorrencias(
            acessos_identificados,
            [],
            []
        )

        linha = {
            **prefixo,
            "microsservicos": 6,
            "servicos_acesso_direto":
                len(diretos),
            "consumidores_rest":
                len(consumidores),
            "pontos_chamada_rest":
                len(dados["rest"]),
            "entidades_jpa": entidades,
            "configuracoes_persistence":
                resumo["configuracoes_persistence"],
            "poms_analisados": len(poms),
            "dependencias_maven_candidatas":
                dependencias_candidatas,
            "persistencia_centralizada": (
                diretos == {"Persistence"}
                if not motivos
                else None
            )
        }

        for metrica in METRICAS:

            classificacao = classificar(
                ocorrencias[metrica],
                motivos
            )

            linha[metrica] = (
                classificacao["valor"]
            )

            linha[metrica + "_estado"] = (
                classificacao["estado"]
            )

            for ocorrencia in ocorrencias[metrica]:

                ocorrencias_totais[metrica].append({
                    **prefixo,
                    **ocorrencia
                })

        resultados.append(linha)

        for motivo in motivos:

            pendencias.append({
                **prefixo,
                "motivo": motivo
            })

        validacoes.append({
            **prefixo,
            "fontes_consistentes": True,
            "poms_analisados": len(poms),
            "perfil_conhecido": not motivos,
            "classificacao_concluida": not motivos,
            "pendencias": len(motivos)
        })

        print(
            versao,
            "| Shared Database:",
            linha["shared_database"],
            "| Shared Persistence:",
            linha["shared_persistence"],
            "| Cross-Service Data Access:",
            linha["cross_service_data_access"],
            "| Pendencias:", len(motivos)
        )

    assert len(resultados) == len(versoes)

    assert len(maven) == len(versoes) * 6

    assert len(validacoes) == len(versoes)

    saida = args.saida.resolve()

    saida.mkdir(
        parents=True,
        exist_ok=True
    )

    campos = ["versao", "commit"]

    saidas = [
        (
            "classificacao_independencia_dados.csv",
            resultados,
            list(resultados[0])
        ),
        (
            "validacao_classificacao_dados.csv",
            validacoes,
            list(validacoes[0])
        ),
        (
            "dependencias_maven_dados.csv",
            maven,
            list(maven[0])
        ),
        (
            "pendencias_classificacao_dados.csv",
            pendencias,
            campos + ["motivo"]
        ),
        (
            "shared_database.csv",
            ocorrencias_totais["shared_database"],
            campos + [
                "banco",
                "servicos",
                "quantidade_servicos",
                "quantidade_pares"
            ]
        ),
        (
            "shared_persistence.csv",
            ocorrencias_totais["shared_persistence"],
            campos + [
                "componente",
                "servicos",
                "quantidade_servicos"
            ]
        ),
        (
            "cross_service_data_access.csv",
            ocorrencias_totais[
                "cross_service_data_access"
            ],
            campos + [
                "origem",
                "proprietario_dados"
            ]
        )
    ]

    for nome, linhas, colunas in saidas:

        salvar_csv(
            saida / nome,
            linhas,
            colunas
        )

    metadados = {
        "metodo": (
            "Classificacao conservadora baseada "
            "em evidencias estaticas e perfil "
            "revisado do TeaStore"
        ),
        "testes_controlados": 9,
        "escopo": (
            "Codigo Java de producao, configuracoes "
            "de persistencia, modulos compartilhados "
            "pesquisados e dependencias Maven diretas"
        ),
        "versoes": [
            {
                "versao": v,
                "commit": commits[v]
            }
            for v in versoes
        ],
        "metricas": {
            "shared_database": (
                "Bancos ou esquemas compartilhados "
                "diretamente"
            ),
            "shared_persistence": (
                "Componentes internos de persistencia "
                "compartilhados"
            ),
            "cross_service_data_access": (
                "Pares direcionados com acesso "
                "direto indevido"
            )
        },
        "estados": [
            "Identificado",
            "Nao identificado",
            "Inconclusivo"
        ],
        "classificacao_concluida_no_escopo":
            not pendencias,
        "limitacoes": [
            "Nao comprova ausencia absoluta de smells",
            "Nao realiza analise dinamica",
            "Nao resolve dependencias transitivas",
            "Nao resolve automaticamente propriedade de dados",
            "Perfil especifico ao TeaStore",
            "Testes de classificacao usam fatos estruturados",
            "Novos perfis exigem revisao qualitativa"
        ],
        "poms_analisados": len(maven),
        "versoes_classificadas": sum(
            r["classificacao_concluida"]
            for r in validacoes
        ),
        "pendencias": len(pendencias)
    }

    (
        saida /
        "metadados_classificacao_dados.json"
    ).write_text(
        json.dumps(
            metadados,
            indent=2,
            ensure_ascii=False
        ),
        encoding="utf-8"
    )

    print("\nClassificacao concluida.")
    print("Versoes:", len(resultados))
    print("POMs analisados:", len(maven))
    print("Pendencias:", len(pendencias))

    for metrica in METRICAS:

        print(
            metrica,
            "| Ocorrencias:",
            len(ocorrencias_totais[metrica])
        )

    print("Resultados:", saida)


if __name__ == "__main__":
    main()
