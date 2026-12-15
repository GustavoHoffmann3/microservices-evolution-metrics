
import argparse
import csv
import json
import re
import subprocess
import sys
import xml.etree.ElementTree as ET

from pathlib import Path

RAIZ = Path(__file__).resolve().parents[3]
REPO = RAIZ.parent / "TeaStore"
BASE = RAIZ / "resultados/TeaStore"

SAIDA_PADRAO = BASE / "arquitetura"

SERVICOS = {
    "auth": "Auth",
    "image": "Image",
    "persistence": "Persistence",
    "recommender": "Recommender",
    "registry": "Registry",
    "webui": "WebUI"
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

PADRAO_JPA_JDBC = re.compile(
    r"import (?:javax|jakarta)\.persistence"
    r"|import java\.sql"
    r"|import javax\.sql"
    r"|DriverManager|getConnection\("
    r"|EntityManager|JdbcTemplate"
)

PADRAO_OPERACAO_DIRETA = re.compile(
    r"\b(?:createEntityManagerFactory"
    r"|createEntityManager"
    r"|createQuery|createNativeQuery"
    r"|getEM|getConnection"
    r"|prepareStatement|createStatement"
    r"|executeQuery|executeUpdate)\s*\("
)

PADRAO_ENTIDADE = re.compile(
    r"@(?:(?:javax|jakarta)\.persistence\.)?"
    r"Entity\b"
)

PADRAO_IMPORT_PERSISTENCE = re.compile(
    r"^\s*import\s+(?:static\s+)?"
    r"tools\.descartes\.teastore\.persistence\."
)

PADRAO_REST = re.compile(
    r"(?:LoadBalancedCRUDOperations"
    r"|NonBalancedCRUDOperations"
    r"|ServiceLoadBalancer)"
    r"\s*\.\s*"
    r"([A-Za-z_]\w*)"
    r"\s*\(\s*Service\.PERSISTENCE\b"
)

PADRAO_COMPARTILHADO = re.compile(
    r"(?:javax|jakarta)\.persistence"
    r"|@Entity\b|@Table\b"
    r"|@MappedSuperclass\b"
    r"|EntityManager|java\.sql|javax\.sql"
)


def git(*args):

    resultado = subprocess.run(
        ["git", "-C", str(REPO), *args],
        stdout=subprocess.PIPE,
        stderr=subprocess.PIPE,
        check=True
    )

    return resultado.stdout.decode("utf-8")


def ler_arquivo(commit, caminho):

    return git("show", f"{commit}:{caminho}")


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


def remover_comentarios(texto):

    # Preserva a quantidade de linhas.
    # Heuristica lexical, nao um parser Java.

    padrao = (
        r'"(?:\\.|[^"\\])*"'
        r"|'(?:\\.|[^'\\])*'"
        r"|/\*[\s\S]*?\*/"
        r"|//[^\n]*"
    )

    def substituir(m):

        valor = m.group(0)

        if valor.startswith(("//", "/*")):

            return re.sub(
                r"[^\n]", " ", valor
            )

        return valor

    return re.sub(padrao, substituir, texto)


def identificar_servico(caminho):

    m = re.match(
        r"services/tools\.descartes"
        r"\.teastore\.([^/]+)/",
        caminho
    )

    if m:

        return SERVICOS.get(m.group(1))

    return None


def identificar_escopo(caminho):

    if "/src/test/" in caminho:
        return "teste"

    if "/src/dev/" in caminho:
        return "desenvolvimento"

    if "/src/main/" in caminho:
        return "principal"

    return "outro"


def carregar_commits():

    commits = {}

    for versao in VERSOES:

        caminho = (
            BASE / "centrality/evolucao_teastore"
            / versao / "arquitetura"
            / "metadados_extracao.json"
        )

        meta = json.loads(
            caminho.read_text(
                encoding="utf-8-sig"
            )
        )

        commit = meta["commit"]

        obtido = git(
            "rev-parse", f"{commit}^{{commit}}"
        ).strip()

        if obtido != commit:

            raise ValueError(
                f"Commit inconsistente: {versao}"
            )

        commits[versao] = commit

    return commits


def ler_configuracao(texto):

    raiz = ET.fromstring(texto)

    for elemento in raiz.iter():

        elemento.tag = elemento.tag.split("}")[-1]

    registros = []

    for unidade in raiz.findall("persistence-unit"):

        classes = [
            c.text.strip()
            for c in unidade.findall("class")
            if c.text
        ]

        # Nao armazenar propriedades com credenciais.

        propriedades = [
            p.attrib.get("name", "")
            for p in unidade.findall(
                "./properties/property"
            )
        ]

        registros.append({
            "unidade": unidade.attrib.get("name", ""),
            "classes_configuradas": "|".join(classes),
            "quantidade_classes_configuradas":
                len(classes),
            "propriedades_de_conexao": "|".join(
                p for p in propriedades
                if "jdbc" in p.lower()
                and "password" not in p.lower()
                and "user" not in p.lower()
            )
        })

    return registros


def testar_algoritmos():

    exemplo = """
    import jakarta.persistence.EntityManager;

    // EntityManager falso

    /* @Entity */

    @Entity
    class Produto {
        void executar() {
            emf.createEntityManager();
        }
    }
    """

    limpo = remover_comentarios(exemplo)

    assert len(limpo.splitlines()) == len(
        exemplo.splitlines()
    )

    assert len(PADRAO_ENTIDADE.findall(limpo)) == 1

    assert PADRAO_OPERACAO_DIRETA.search(limpo)

    assert not PADRAO_OPERACAO_DIRETA.search(
        "import java.sql.Date;"
    )

    chamada = """
    LoadBalancedCRUDOperations
        .getEntity(
            Service.PERSISTENCE,
            "products",
            Product.class, 1
        );
    """

    assert PADRAO_REST.search(chamada)

    assert not PADRAO_REST.search(
        "ServiceLoadBalancer."
        "preInitializeServiceLoadBalancers("
        "Service.PERSISTENCE);"
    ) is None

    assert identificar_servico(
        "services/tools.descartes.teastore.auth"
        "/src/main/java/Auth.java"
    ) == "Auth"

    assert identificar_escopo(
        "servico/src/dev/resources/persistence.xml"
    ) == "desenvolvimento"

    assert PADRAO_IMPORT_PERSISTENCE.search(
        "import tools.descartes.teastore."
        "persistence.domain.UserRepository;"
    )

    print("Testes controlados: OK")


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
        "--testes", action="store_true"
    )

    args = parser.parse_args()

    testar_algoritmos()

    if args.testes:
        return

    commits = carregar_commits()

    versoes = (
        [args.versao]
        if args.versao else VERSOES
    )

    resumos = []
    por_servico = []
    evidencias = []
    configuracoes = []
    acessos_rest = []
    revisoes = []
    validacoes = []

    for versao in versoes:

        commit = commits[versao]

        prefixo = {
            "versao": versao,
            "commit": commit
        }

        caminhos = git(
            "ls-tree", "-r", "--name-only", commit
        ).splitlines()

        dados = {
            s: {
                "arquivos_java": 0,
                "arquivos_jpa_jdbc": 0,
                "arquivos_operacoes_diretas": 0,
                "entidades_jpa": 0,
                "configuracoes_persistence": 0,
                "importacoes_persistence_externo": 0,
                "chamadas_rest_persistence": 0
            }
            for s in SERVICOS.values()
        }

        arquivos_compartilhados = set()

        print(f"\n=== {versao}: {commit} ===")

        for caminho in caminhos:

            servico = identificar_servico(caminho)

            if caminho.endswith("/persistence.xml"):

                escopo = identificar_escopo(caminho)

                texto = ler_arquivo(commit, caminho)

                unidades = ler_configuracao(texto)

                for unidade in unidades:

                    configuracoes.append({
                        **prefixo,
                        "servico": servico or "",
                        "arquivo": caminho,
                        "escopo": escopo,
                        **unidade
                    })

                if servico:

                    dados[servico][
                        "configuracoes_persistence"
                    ] += 1

                if not servico or servico != "Persistence":

                    revisoes.append({
                        **prefixo,
                        "servico": servico or "",
                        "arquivo": caminho,
                        "motivo":
                            "Configuracao fora do Persistence"
                    })

                continue

            if (
                "/src/main/java/" not in caminho
                or not caminho.endswith(".java")
            ):
                continue

            compartilhado = caminho.startswith(
                ("interfaces/", "utilities/")
            )

            if not servico and not compartilhado:
                continue

            texto = remover_comentarios(
                ler_arquivo(commit, caminho)
            )

            if compartilhado:

                if PADRAO_COMPARTILHADO.search(texto):

                    arquivos_compartilhados.add(
                        caminho
                    )

                    revisoes.append({
                        **prefixo,
                        "servico": "",
                        "arquivo": caminho,
                        "motivo":
                            "Referencia em modulo compartilhado"
                    })

                continue

            d = dados[servico]

            d["arquivos_java"] += 1

            referencias = bool(
                PADRAO_JPA_JDBC.search(texto)
            )

            operacoes = bool(
                PADRAO_OPERACAO_DIRETA.search(texto)
            )

            d["arquivos_jpa_jdbc"] += referencias

            d[
                "arquivos_operacoes_diretas"
            ] += operacoes

            d["entidades_jpa"] += len(
                PADRAO_ENTIDADE.findall(texto)
            )

            padroes = [
                ("referencia_jpa_jdbc", PADRAO_JPA_JDBC),
                ("operacao_direta_candidata",
                 PADRAO_OPERACAO_DIRETA),
                ("entidade_jpa", PADRAO_ENTIDADE)
            ]

            for numero, linha in enumerate(
                texto.splitlines(), 1
            ):

                for tipo, padrao in padroes:

                    if padrao.search(linha):

                        evidencias.append({
                            **prefixo,
                            "servico": servico,
                            "arquivo": caminho,
                            "linha": numero,
                            "tipo": tipo
                        })

                if (
                    servico != "Persistence"
                    and PADRAO_IMPORT_PERSISTENCE.search(
                        linha
                    )
                ):

                    d[
                        "importacoes_persistence_externo"
                    ] += 1

                    revisoes.append({
                        **prefixo,
                        "servico": servico,
                        "arquivo": caminho,
                        "motivo":
                            "Importacao de implementacao interna"
                    })

            if servico != "Persistence":

                if referencias or operacoes:

                    revisoes.append({
                        **prefixo,
                        "servico": servico,
                        "arquivo": caminho,
                        "motivo":
                            "Possivel acesso direto fora do Persistence"
                    })

                for m in PADRAO_REST.finditer(texto):

                    metodo = m.group(1)

                    if metodo == (
                        "preInitializeServiceLoadBalancers"
                    ):
                        continue

                    if not (
                        metodo == "loadBalanceRESTOperation"
                        or metodo.startswith(
                            ("get", "send", "update", "delete")
                        )
                    ):
                        continue

                    numero = texto.count(
                        "\n", 0, m.start()
                    ) + 1

                    d[
                        "chamadas_rest_persistence"
                    ] += 1

                    acessos_rest.append({
                        **prefixo,
                        "origem": servico,
                        "destino": "Persistence",
                        "arquivo": caminho,
                        "linha": numero,
                        "metodo": metodo
                    })

        if any(
            d["arquivos_java"] == 0
            for d in dados.values()
        ):

            raise ValueError(
                f"Servico sem arquivos Java: {versao}"
            )

        diretos = [
            s for s, d in dados.items()
            if d["arquivos_operacoes_diretas"] > 0
            and (
                d["arquivos_jpa_jdbc"] > 0
                or d["configuracoes_persistence"] > 0
            )
        ]

        consumidores = [
            s for s, d in dados.items()
            if d["chamadas_rest_persistence"] > 0
        ]

        referencias = [
            s for s, d in dados.items()
            if d["arquivos_jpa_jdbc"] > 0
        ]

        for servico, d in dados.items():

            por_servico.append({
                **prefixo,
                "servico": servico,
                **d,
                "candidato_acesso_direto":
                    servico in diretos,
                "consumidor_rest_identificado":
                    servico in consumidores
            })

        quantidade_revisoes = sum(
            r["versao"] == versao
            for r in revisoes
        )

        resumo = {
            **prefixo,
            "microsservicos": len(dados),
            "servicos_referencias_jpa_jdbc":
                len(referencias),
            "nomes_servicos_referencias":
                "|".join(referencias),
            "servicos_acesso_direto_candidatos":
                len(diretos),
            "nomes_servicos_acesso_direto":
                "|".join(diretos),
            "consumidores_rest":
                len(consumidores),
            "nomes_consumidores_rest":
                "|".join(consumidores),
            "arquivos_jpa_jdbc": sum(
                d["arquivos_jpa_jdbc"]
                for d in dados.values()
            ),
            "entidades_jpa": sum(
                d["entidades_jpa"]
                for d in dados.values()
            ),
            "configuracoes_persistence": sum(
                d["configuracoes_persistence"]
                for d in dados.values()
            ),
            "arquivos_compartilhados_suspeitos":
                len(arquivos_compartilhados),
            "registros_para_revisao":
                quantidade_revisoes
        }

        resumos.append(resumo)

        validacoes.append({
            **prefixo,
            "commit_verificado": True,
            "cobertura_servicos": len(dados),
            "coleta_concluida": True,
            "classificacao_final_validada": False
        })

        print("Servicos JPA/JDBC:", referencias)
        print("Candidatos acesso direto:", diretos)
        print("Consumidores REST:", consumidores)
        print(
            "Configuracoes:",
            resumo["configuracoes_persistence"]
        )
        print("Entidades:", resumo["entidades_jpa"])
        print("Revisoes:", quantidade_revisoes)

    assert len(por_servico) == len(versoes) * 6

    saida = args.saida.resolve()

    saida.mkdir(parents=True, exist_ok=True)

    campos = ["versao", "commit"]

    arquivos = [
        (
            "independencia_dados_por_versao.csv",
            resumos,
            list(resumos[0])
        ),
        (
            "independencia_dados_por_servico.csv",
            por_servico,
            list(por_servico[0])
        ),
        (
            "evidencias_independencia_dados.csv",
            evidencias,
            campos + [
                "servico", "arquivo", "linha", "tipo"
            ]
        ),
        (
            "configuracoes_persistence.csv",
            configuracoes,
            campos + [
                "servico", "arquivo", "escopo",
                "unidade", "classes_configuradas",
                "quantidade_classes_configuradas",
                "propriedades_de_conexao"
            ]
        ),
        (
            "acessos_rest_persistence.csv",
            acessos_rest,
            campos + [
                "origem", "destino", "arquivo",
                "linha", "metodo"
            ]
        ),
        (
            "revisao_independencia_dados.csv",
            revisoes,
            campos + [
                "servico", "arquivo", "motivo"
            ]
        ),
        (
            "validacao_independencia_dados.csv",
            validacoes,
            list(validacoes[0])
        )
    ]

    for nome, linhas, colunas in arquivos:

        salvar_csv(saida / nome, linhas, colunas)

    metadados = {
        "python": sys.version.split()[0],
        "git": git("--version").strip(),
        "metodo": "Extracao estatica de evidencias",
        "classificacao_final": False,
        "credenciais_exportadas": False,
        "versoes": [
            {"versao": v, "commit": commits[v]}
            for v in versoes
        ],
        "limitacoes": [
            "Expressoes regulares nao substituem AST",
            "Chamadas REST indiretas podem ser omitidas",
            "Referencias JDBC nao provam acesso direto",
            "Configuracoes alternativas nao sao bancos simultaneos",
            "Dependencias transitivas nao resolvidas",
            "Resultados exigem revisao qualitativa"
        ]
    }

    (
        saida / "metadados_independencia_dados.json"
    ).write_text(
        json.dumps(
            metadados,
            indent=2,
            ensure_ascii=False
        ),
        encoding="utf-8"
    )

    print("\nColeta concluida.")
    print("Versoes:", len(versoes))
    print("Registros por servico:", len(por_servico))
    print("Evidencias:", len(evidencias))
    print("Chamadas REST:", len(acessos_rest))
    print("Registros para revisao:", len(revisoes))
    print("Resultados:", saida)


if __name__ == "__main__":
    main()
