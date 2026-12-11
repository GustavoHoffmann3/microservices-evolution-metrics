"""Extracao de metricas CK 0.7.0 para as 20 versoes fixas do TeaStore."""
import argparse
import csv
import hashlib
import json
import re
import statistics
import subprocess
import tempfile
import zipfile
from collections import Counter
from pathlib import Path, PurePosixPath

SERVICOS = ("Auth", "Image", "Persistence", "Recommender", "Registry", "WebUI")
MODULOS = {"tools.descartes.teastore." + s.lower(): s for s in SERVICOS}
METRICAS = ("wmc", "dit", "noc", "cbo", "rfc", "lcom")
TIPOS = ("class", "interface", "enum", "anonymous")
HASH_JAR = "5f23150aab146f6a4ae9f67f7c7afecb4816c2943c3571cc1a0e7b37663bddd2"
HEAD_FIXO = "34b37f7e7be433ce72d5f9455e66922a13116749"


def ler_csv(path, delimitador=";"):
    with path.open(encoding="utf-8-sig", newline="") as f:
        reader = csv.DictReader(f, delimiter=delimitador)
        campos = reader.fieldnames
        if not campos or len(campos) != len(set(campos)):
            raise ValueError(f"Cabecalho invalido: {path}")
        rows = list(reader)
        if any(None in r or None in r.values() for r in rows):
            raise ValueError(f"CSV malformado: {path}")
        return campos, rows


def salvar_csv(path, rows, campos=None, delimitador=";"):
    path.parent.mkdir(parents=True, exist_ok=True)
    if campos is None:
        campos = list(rows[0])
    with path.open("w", encoding="utf-8-sig", newline="") as f:
        writer = csv.DictWriter(f, fieldnames=campos, delimiter=delimitador)
        writer.writeheader()
        writer.writerows(rows)


def ordenar(versao):
    if versao == "HEAD":
        return (1, ())
    if not re.fullmatch(r"v\d+\.\d+\.\d+", versao):
        raise ValueError(f"Versao inesperada: {versao}")
    return (0, tuple(map(int, versao[1:].split("."))))


def indexar(rows):
    dados = {}
    for r in rows:
        chave = (r["versao"], r["servico"])
        if chave in dados:
            raise ValueError(f"Referencia duplicada: {chave}")
        dados[chave] = r
    return dados


def identificar_servico(path):
    partes = PurePosixPath(path).parts
    if partes[0] != "services":
        return None
    if partes[1] not in MODULOS:
        raise ValueError(f"Modulo de servico inesperado: {path}")
    return MODULOS[partes[1]]


def sha256(path):
    return hashlib.sha256(path.read_bytes()).hexdigest()


def git(repo, *args):
    return subprocess.check_output(
        ["git", "-C", str(repo), *args], text=True
    ).strip()


def preparar(repo, commit, work):
    archive = work / "codigo.zip"
    subprocess.run(
        ["git", "-C", str(repo), "archive", "--format=zip",
         f"--output={archive}", commit, "services", "interfaces", "utilities"],
        check=True,
    )
    root = work / "codigo"
    root.mkdir()
    with zipfile.ZipFile(archive) as z:
        for entry in z.infolist():
            p = PurePosixPath(entry.filename)
            if entry.is_dir() or p.suffix != ".java":
                continue
            if p.parts[0] not in ("services", "interfaces", "utilities"):
                continue
            if "/src/main/java/" not in "/" + p.as_posix():
                continue
            if p.is_absolute() or ".." in p.parts:
                raise ValueError(f"Caminho invalido: {p}")
            dest = root.joinpath(*p.parts)
            dest.parent.mkdir(parents=True, exist_ok=True)
            dest.write_bytes(z.read(entry))
    return root


def normalizar(rows, root, files):
    for r in rows:
        path = Path(r["file"])
        if not path.is_absolute():
            path = root / path
        r["file"] = path.resolve().relative_to(root.resolve()).as_posix()
        if r["file"] not in files:
            raise ValueError(f"Arquivo inesperado: {r['file']}")


def agregar(rows):
    if not rows:
        raise ValueError("Agregacao sem classes")
    result = {"classes": len(rows)}
    for m in METRICAS:
        v = [int(r[m]) for r in rows]
        for nome, valor in (
            ("soma", sum(v)), ("media", statistics.mean(v)),
            ("mediana", statistics.median(v)), ("min", min(v)),
            ("max", max(v)), ("desvio_padrao", statistics.pstdev(v)),
        ):
            result[f"{m}_{nome}"] = valor
    return result


def main():
    parser = argparse.ArgumentParser()
    parser.add_argument("--repo", type=Path, default=Path("../TeaStore"))
    parser.add_argument("--jar", type=Path, default=Path(
        "../ck/target/ck-0.7.0-jar-with-dependencies.jar"))
    parser.add_argument("--granularidade", type=Path,
                        default=Path("resultados/TeaStore/granularidade"))
    parser.add_argument("--saida", type=Path,
                        default=Path("resultados/TeaStore/ck"))
    parser.add_argument("--versao")
    args = parser.parse_args()
    repo, jar, out = (x.resolve() for x in (args.repo, args.jar, args.saida))
    if sha256(jar) != HASH_JAR:
        raise ValueError("SHA256 do JAR diferente do artefato validado no piloto")
    loc = indexar(ler_csv(args.granularidade / "loc_evolucao_teastore.csv")[1])
    ref = indexar(ler_csv(args.granularidade / "classes_evolucao_teastore.csv")[1])
    versoes = sorted({v for v, s in loc}, key=ordenar)
    expected = {(v, s) for v in versoes for s in SERVICOS}
    if len(versoes) != 20 or "HEAD" not in versoes or set(loc) != expected or set(ref) != expected:
        raise ValueError("Referencias devem conter 20 versoes e seis servicos")
    if args.versao:
        if args.versao not in versoes:
            raise ValueError("Versao nao encontrada")
        versoes = [args.versao]

    out.mkdir(parents=True, exist_ok=True)
    if any(out.iterdir()):
        raise ValueError(f"Use uma pasta de saida vazia: {out}")

    classes_all, services_all, versions_all, types_all, checks_all = [], [], [], [], []
    status = []
    for versao in versoes:
        hashes = {r[(versao, s)]["commit"] for r in (loc, ref) for s in SERVICOS}
        if len(hashes) != 1:
            raise ValueError(f"Commits divergentes: {versao}")
        commit = hashes.pop()
        if not re.fullmatch(r"[0-9a-f]{40}", commit) or git(
            repo, "rev-parse", f"{commit}^{{commit}}"
        ) != commit:
            raise ValueError(f"Hash invalido: {commit}")
        if versao == "HEAD" and commit != HEAD_FIXO:
            raise ValueError("HEAD diferente da referencia fixa")

        print(f"\n=== {versao}: {commit} ===", flush=True)
        dest = out / "evolucao_teastore" / versao
        dest.mkdir(parents=True)
        with tempfile.TemporaryDirectory(prefix="ck-teastore-") as temp:
            work = Path(temp).resolve()
            root = preparar(repo, commit, work)
            files = {f.relative_to(root).as_posix() for f in root.rglob("*.java")}
            raw = work / "resultados"
            raw.mkdir()
            run = subprocess.run(
                ["java", "-Dfile.encoding=UTF-8", "-jar", str(jar),
                 str(root), "false", "0", "false", str(raw) + "/"],
                stdout=subprocess.PIPE, stderr=subprocess.STDOUT,
                encoding="utf-8", errors="replace",
            )
            log = run.stdout.replace(str(work), "<TEMP>").replace(work.as_posix(), "<TEMP>")
            (dest / "execucao.txt").write_text(log, encoding="utf-8")
            if (run.returncode or "Metrics extracted!!!" not in log
                or re.search(r"(?im)^\s*(?:Error in |Exception in thread|Caused by:)|\bERROR\b", log)):
                raise RuntimeError(f"Erro do CK; consulte {dest / 'execucao.txt'}")
            headers, rows = ler_csv(raw / "class.csv", ",")
            mh, methods = ler_csv(raw / "method.csv", ",")
            if not {"file", "class", "type", "lcom*", *METRICAS} <= set(headers):
                raise ValueError("Cabecalho de class.csv inesperado")
            if not {"file", "class", "method"} <= set(mh):
                raise ValueError("Cabecalho de method.csv inesperado")
            normalizar(rows, root, files)
            normalizar(methods, root, files)
            rows.sort(key=lambda r: (r["file"], r["class"]))
            methods.sort(key=lambda r: (r["file"], r["class"], r["method"], r.get("line", "")))
            salvar_csv(dest / "class.csv", rows, headers, ",")
            salvar_csv(dest / "method.csv", methods, mh, ",")
            names = Counter(r["class"] for r in rows)
            keys = {(r["file"], r["class"]) for r in rows}
            if any(n != 1 for n in names.values()) or any(
                (r["file"], r["class"]) not in keys for r in methods
            ):
                raise ValueError(f"Classes duplicadas ou metodos sem classe: {versao}")
            represented = {r["file"] for r in rows}
            if files != represented:
                missing = sorted(files - represented)
                (dest / "arquivos_sem_registro.txt").write_text(
                    "\n".join(missing), encoding="utf-8")
                raise ValueError(f"Arquivos sem representacao em {versao}: {len(missing)}")
            for r in rows:
                if r["type"] not in TIPOS or any(int(r[m]) < 0 for m in METRICAS):
                    raise ValueError(f"Tipo ou metrica invalida: {r['class']}")

            info = {"versao": versao, "commit": commit}
            scoped = [r for r in rows if identificar_servico(r["file"]) is not None]
            for r in scoped:
                classes_all.append({
                    **info, "servico": identificar_servico(r["file"]),
                    "arquivo": r["file"], "classe": r["class"], "tipo": r["type"],
                    **{m: r[m] for m in METRICAS}, "lcom_normalizado": r["lcom*"],
                })
            for s in SERVICOS:
                sr = [r for r in scoped if identificar_servico(r["file"]) == s]
                counts = Counter(r["type"] for r in sr)
                only = [r for r in sr if r["type"] == "class"]
                num_files = sum(identificar_servico(f) == s for f in files)
                a, b = loc[(versao, s)], ref[(versao, s)]
                expected_counts = {
                    "class": int(b["number_of_classes"]),
                    "interface": int(b["interfaces"]),
                    "enum": int(b["enums"]),
                }
                valid = num_files == int(a["arquivos_java"]) and all(
                    counts[t] == n for t, n in expected_counts.items())
                checks_all.append({
                    **info, "servico": s,
                    "arquivos_ck": num_files, "arquivos_cloc": int(a["arquivos_java"]),
                    "classes_ck": counts["class"], "classes_javaparser": expected_counts["class"],
                    "interfaces_ck": counts["interface"], "interfaces_javaparser": expected_counts["interface"],
                    "enums_ck": counts["enum"], "enums_javaparser": expected_counts["enum"],
                    "valido": valid,
                })
                types_all.append({**info, "servico": s, **{t: counts[t] for t in TIPOS},
                                  "total": len(sr)})
                if not valid:
                    salvar_csv(out / "validacao_ck.csv", checks_all)
                    raise ValueError(f"Divergencia: {versao}/{s}. Consulte validacao_ck.csv")
                services_all.append({**info, "servico": s, **agregar(only)})
            main_classes = [r for r in scoped if r["type"] == "class"]
            versions_all.append({**info, **agregar(main_classes)})
            status.append({
                **info, "arquivos_java": len(files), "registros_ck": len(rows),
                "metodos_ck": len(methods), "tipos_servicos": len(scoped),
                "classes_servicos": len(main_classes),
            })
            print(f"Arquivos={len(files)} | Tipos={len(rows)} | "
                  f"Classes dos servicos={len(main_classes)} | Metodos={len(methods)}",
                  flush=True)

    for name, data in (
        ("ck_por_classe.csv", classes_all),
        ("ck_por_servico.csv", services_all),
        ("ck_por_versao.csv", versions_all),
        ("ck_tipos_por_servico.csv", types_all),
        ("validacao_ck.csv", checks_all),
    ):
        salvar_csv(out / name, data)

    metadata = {
        "ferramenta": "CK 0.7.0",
        "commit_ck": "54c21707a7a27a9511dba9a97d19c3554a5a44ac",
        "sha256_jar": sha256(jar),
        "java": subprocess.check_output(["java", "-version"], stderr=subprocess.STDOUT, text=True).strip(),
        "parametros_ck": ["false", "0", "false"],
        "escopo": "Java de producao em services, interfaces e utilities",
        "agregacao": "Apenas type=class dos seis servicos; por versao ponderada por classe",
        "desvio_padrao": "populacional",
        "lcom_normalizado": "Preservado sem agregacao",
        "versoes": status,
        "registros_por_servico": len(services_all),
        "registros_por_versao": len(versions_all),
        "registros_individuais": len(classes_all),
        "divergencias": 0,
    }
    (out / "metadados_ck.json").write_text(
        json.dumps(metadata, indent=2, ensure_ascii=False), encoding="utf-8")
    print("\nProcessamento finalizado.")
    print("Versoes:", len(versions_all))
    print("Registros por servico:", len(services_all))
    print("Registros individuais (todos os tipos dos servicos):", len(classes_all))
    print("Divergencias:", 0)
    print("Resultados:", out)


if __name__ == "__main__":
    main()
