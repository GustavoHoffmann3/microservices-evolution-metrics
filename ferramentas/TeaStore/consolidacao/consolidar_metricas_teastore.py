"""Consolida resultados existentes; nao executa extratores nem modifica fontes."""
import argparse
import csv
import hashlib
import json
from itertools import combinations
from pathlib import Path

VERSOES = ["v1.0.0", "v1.0.1", "v1.0.2", "v1.1.0", "v1.2.0", "v1.2.1",
           *[f"v1.3.{i}" for i in range(10)], "v1.4.0", "v1.4.1", "v1.4.2", "HEAD"]
SERVICOS = ["Auth", "Image", "Persistence", "Recommender", "Registry", "WebUI"]
HEAD = "34b37f7e7be433ce72d5f9455e66922a13116749"


def exigir(condicao, mensagem):
    if not condicao:
        raise ValueError(mensagem)


def gravar(path, rows, campos=None):
    if campos is None:
        campos = list(dict.fromkeys(k for r in rows for k in r))
    with path.open("w", encoding="utf-8-sig", newline="") as f:
        w = csv.DictWriter(f, fieldnames=campos, delimiter=";")
        w.writeheader()
        w.writerows(rows)


class Consolidador:
    def __init__(self, base):
        self.base = base
        self.fontes = {}
        self.validacoes = []
        self.colunas = []
        self.commits = {}

    def ler(self, nome):
        path = self.base / nome
        raw = path.read_bytes()
        self.fontes[nome] = hashlib.sha256(raw).hexdigest()
        with path.open(encoding="utf-8-sig", newline="") as f:
            rd = csv.DictReader(f, delimiter=";")
            exigir(rd.fieldnames and len(rd.fieldnames) == len(set(rd.fieldnames)),
                   f"Cabecalho invalido: {nome}")
            rows = list(rd)
        exigir(all(None not in r and all(v is not None for v in r.values()) for r in rows),
               f"Registro malformado: {nome}")
        return rows

    def ok(self, teste, fonte, n):
        self.validacoes.append(dict(teste=teste, fonte=fonte, registros=n, estado="OK"))

    def indice(self, rows, keys, esperado, nome):
        idx = {}
        for r in rows:
            k = tuple(r[c] for c in keys)
            exigir(k not in idx, f"Chave duplicada {nome}: {k}")
            idx[k] = r
        exigir(set(idx) == set(esperado),
               f"Cobertura divergente {nome}: faltam {set(esperado)-set(idx)}, extras {set(idx)-set(esperado)}")
        self.ok("chaves_e_cobertura", nome, len(idx))
        return idx

    def conferir_commit(self, r, nome):
        exigir(r["versao"] in self.commits and r["commit"] == self.commits[r["versao"]],
               f"Commit divergente em {nome}: {r}")
        if "versao_anterior" in r:
            exigir(r["commit_anterior"] == self.commits[r["versao_anterior"]],
                   f"Commit anterior divergente: {nome}")

    def juntar(self, destino, nome, keys, prefixo="", filtro=None, excluir=()):
        rows = self.ler(nome)
        if filtro:
            rows = [r for r in rows if all(r[k] == v for k,v in filtro.items())]
        for r in rows:
            self.conferir_commit(r, nome)
        esperado = set(destino)
        idx = self.indice(rows, keys, esperado, nome + str(filtro or ""))
        self.anexar(destino, idx, nome, keys, prefixo, excluir, filtro)

    def anexar(self, destino, idx, nome, keys, prefixo, excluir=(), filtro=None):
        campos = list(next(iter(idx.values())))
        ignorar = set(keys) | {"versao", "commit", "versao_anterior", "commit_anterior", "modelo"} | set(excluir)
        campos = [c for c in campos if c not in ignorar]
        for c in campos:
            nova = prefixo + c
            exigir(all(nova not in r for r in destino.values()), f"Coluna duplicada: {nova}")
            self.colunas.append(dict(tabela=self.tabela, coluna=nova, arquivo_origem=nome,
                                     coluna_origem=c, filtro=json.dumps(filtro or {}, ensure_ascii=False)))
            for k, r in destino.items():
                r[nova] = idx[k][c] if k in idx else ""

    def executar(self):
        base_rows = self.ler("granularidade/resumo_tamanho_teastore.csv")
        vi = self.indice(base_rows, ["versao"], [(v,) for v in VERSOES], "resumo_tamanho")
        self.commits = {v: vi[(v,)]["commit"] for v in VERSOES}
        exigir(self.commits["HEAD"] == HEAD, "HEAD diferente do estudo")
        exigir(len(set(self.commits.values())) == 20, "Commits repetidos")
        for v,h in self.commits.items():
            p = f"centrality/evolucao_teastore/{v}/arquitetura/metadados_extracao.json"
            raw = (self.base / p).read_bytes()
            self.fontes[p] = hashlib.sha256(raw).hexdigest()
            exigir(json.loads(raw.decode("utf-8-sig"))["commit"] == h, f"Metadados divergentes: {v}")
        versao = {(v,): dict(projeto="TeaStore", ordem_versao=i, versao=v, commit=self.commits[v])
                  for i,v in enumerate(VERSOES,1)}
        servico = {(v,s): dict(**versao[(v,)], servico=s) for v in VERSOES for s in SERVICOS}
        intervalo = {(a,b): dict(projeto="TeaStore", ordem_intervalo=i, versao_anterior=a, versao=b,
                                  commit_anterior=self.commits[a], commit=self.commits[b])
                     for i,(a,b) in enumerate(zip(VERSOES,VERSOES[1:]),1)}
        serv_intervalo = {(*k,s): dict(**r, servico=s) for k,r in intervalo.items() for s in SERVICOS}
        self.tabela = "metricas_por_versao.csv"
        self.anexar(versao, vi, "granularidade/resumo_tamanho_teastore.csv", ["versao"], "")
        for nome,pre,fil in [
            ("ck/ck_por_versao.csv","ck_",None),
            ("granularidade/ned_evolucao_teastore.csv","ned_",{"modelo":"com_registry"}),
            ("granularidade/ned_evolucao_teastore.csv","ned_sem_registry_",{"modelo":"sem_registry"}),
            ("granularidade/opn_evolucao_teastore.csv","",None),
            ("arquitetura/arquitetura_por_versao.csv","arq_",{"modelo":"arquitetural"}),
            ("arquitetura/resumo_granularidade_smells.csv","smell_",{"modelo":"todos_servicos"}),
            ("arquitetura/resumo_granularidade_smells.csv","smell_sem_registry_",{"modelo":"sem_registry"}),
            ("arquitetura/classificacao_independencia_dados.csv","dados_",None),
        ]:
            self.juntar(versao,nome,["versao"],pre,fil)
        self.tabela = "metricas_por_servico.csv"
        for nome,pre,fil,exc in [
            ("granularidade/loc_evolucao_teastore.csv","",None,()),
            ("granularidade/classes_evolucao_teastore.csv","",None,()),
            ("granularidade/entities_evolucao_teastore.csv","",None,()),
            ("granularidade/wsic_evolucao_teastore.csv","",None,()),
            ("ck/ck_por_servico.csv","ck_",None,()),
            ("evolucao/code_age_por_servico.csv","idade_",None,()),
            ("arquitetura/arquitetura_por_servico.csv","arq_",{"modelo":"arquitetural"},()),
            ("arquitetura/candidatos_granularidade.csv","smell_",{"modelo":"todos_servicos"},()),
            ("arquitetura/independencia_dados_por_servico.csv","dados_",None,()),
        ]:
            self.juntar(servico,nome,["versao","servico"],pre,fil,exc)
        # Modelos de centralidade originais: hash esta na coluna versao.
        for modelo in ["completo","funcional"]:
            todos = {}
            for v in VERSOES:
                nome = f"centrality/evolucao_teastore/{v}/centrality/centrality_{modelo}.csv"
                rows = self.ler(nome)
                ss = SERVICOS if modelo == "completo" else [s for s in SERVICOS if s != "Registry"]
                for r in rows:
                    exigir(r["versao"] == self.commits[v], f"Hash de centralidade divergente: {nome}")
                    exigir(r["eigenvector"] == "", f"Eigenvector inesperada: {nome}")
                idx = self.indice(rows, ["servico"], [(s,) for s in ss], nome)
                todos.update({(v,s):r for (s,),r in idx.items()})
            self.anexar(servico,todos,f"centrality/evolucao_teastore/<versao>/centrality/centrality_{modelo}.csv",
                         ["servico"],f"centralidade_{modelo}_",filtro={"modelo":modelo})
        self.tabela = "metricas_por_intervalo.csv"
        for nome,pre in [("evolucao/historico_por_intervalo.csv",""),("evolucao/growth_rate_por_intervalo.csv","crescimento_")]:
            self.juntar(intervalo,nome,["versao_anterior","versao"],pre)
        self.tabela = "metricas_servico_por_intervalo.csv"
        for nome,pre in [("evolucao/historico_por_servico.csv",""),("evolucao/service_growth_rate.csv","crescimento_")]:
            self.juntar(serv_intervalo,nome,["versao_anterior","versao","servico"],pre)

        # Datas do snapshot derivadas das fronteiras dos intervalos.
        # Code Age global: media ponderada pelo numero de linhas fisicas.
        for (a,b),r in intervalo.items():
            for v,col in [(a,"data_anterior"),(b,"data")]:
                destino=versao[(v,)]
                exigir("data_snapshot" not in destino or destino["data_snapshot"]==r[col],
                       f"Data de snapshot divergente: {v}")
                destino["data_snapshot"]=r[col]
        for v in VERSOES:
            ss=[servico[(v,s)] for s in SERVICOS]
            n=sum(int(x["idade_linhas_analisadas"]) for x in ss)
            exigir(n>0, f"Sem linhas analisadas: {v}")
            versao[(v,)]["idade_linhas_analisadas_total"]=n
            versao[(v,)]["idade_code_age_medio_ponderado"]=sum(
                int(x["idade_linhas_analisadas"])*float(x["idade_code_age_medio"]) for x in ss)/n
        for col,fonte,origem in [
            ("data_snapshot","evolucao/historico_por_intervalo.csv","data / data_anterior"),
            ("idade_linhas_analisadas_total","evolucao/code_age_por_servico.csv","soma de linhas_analisadas"),
            ("idade_code_age_medio_ponderado","evolucao/code_age_por_servico.csv","sum(linhas_analisadas * code_age_medio) / sum(linhas_analisadas)")
        ]:
            self.colunas.append(dict(tabela="metricas_por_versao.csv",coluna=col,arquivo_origem=fonte,
                                      coluna_origem=origem,filtro="{}"))
        self.ok("datas_e_code_age_ponderado","historico_por_intervalo.csv; code_age_por_servico.csv",20)

        # As contagens por classe e tamanho devem concordar com as fontes.
        for v in VERSOES:
            r = versao[(v,)]
            ss = [servico[(v,s)] for s in SERVICOS]
            exigir(int(r["nms_total"]) == len(ss), f"NMS divergente: {v}")
            exigir(sum(int(x["loc"]) for x in ss) == int(r["loc_total"]), f"LOC divergente: {v}")
            exigir(sum(int(x["number_of_classes"]) for x in ss) == int(r["ck_classes"]), f"Classes divergentes: {v}")
            exigir(sum(int(x["wsic_rest"]) for x in ss) == int(r["total_rest"]), f"WSIC divergente: {v}")
            exigir(sum(int(x["number_of_entities"]) for x in ss) == int(r["dados_entidades_jpa"]), f"Entidades divergentes: {v}")
            for x in ss:
                exigir(int(x["ck_classes"]) == int(x["number_of_classes"]), f"Classes CK divergentes: {v} {x['servico']}")
                exigir(int(x["rest_declaradas"])+int(x["rest_herdadas"]) == int(x["wsic_rest"]), f"WSIC divergente: {v}")
            for tipo in ["god","nano"]:
                exigir(sum(x[f"smell_candidato_{tipo}_service"]=="True" for x in ss)
                       == int(r[f"smell_quantidade_candidatos_{tipo}"]), f"Candidatos {tipo}: {v}")
            self.ok("totais_loc_classes_wsic_entidades_candidatos", v, len(ss))
        for (a,b,s),r in serv_intervalo.items():
            exigir(int(r["crescimento_loc_anterior"]) == int(servico[(a,s)]["loc"]), f"LOC anterior: {a} {s}")
            exigir(int(r["crescimento_loc_atual"]) == int(servico[(b,s)]["loc"]), f"LOC atual: {b} {s}")
        self.ok("crescimento_vs_loc", "service_growth_rate.csv", len(serv_intervalo))

        pares = self.ler("evolucao/change_coupling_teastore.csv")
        for r in pares:
            self.conferir_commit(r,"change_coupling")
        self.indice(pares,["versao_anterior","versao","servico_a","servico_b"],
                    [(a,b,x,y) for a,b in intervalo for x,y in combinations(SERVICOS,2)],"change_coupling")
        commits = self.ler("evolucao/historico_por_commit.csv")
        vistos=set()
        for r in commits:
            exigir(r["versao"] in VERSOES[1:] and r["commit"] not in vistos,"Commit historico duplicado/invalido")
            vistos.add(r["commit"])
            # Aqui commit e o commit historico, nao o hash da release.
            r["commit_release"] = self.commits[r["versao"]]
            r["versao_anterior"] = VERSOES[VERSOES.index(r["versao"])-1]
        exigir(len(commits)==sum(int(r["commits_servicos"]) for r in intervalo.values()),"Total de commits divergente")
        self.ok("commits_historicos", "historico_por_commit.csv", len(commits))
        classes = self.ler("ck/ck_por_classe.csv")
        cont = {}
        chaves=set()
        for r in classes:
            self.conferir_commit(r,"ck_por_classe")
            k=(r["versao"],r["servico"],r["classe"],r["tipo"])
            exigir(k not in chaves, f"Classe/tipo duplicado: {k}")
            chaves.add(k)
            exigir((r["versao"],r["servico"]) in servico,"Servico CK desconhecido")
            if r["tipo"]=="class":
                k2=k[:2]
                cont[k2]=cont.get(k2,0)+1
        exigir(all(cont.get(k,0)==int(r["ck_classes"]) for k,r in servico.items()),"Contagem de classes CK divergente")
        self.ok("tipos_ck_e_classes", "ck_por_classe.csv",len(classes))
        tabelas = {
            "metricas_por_versao.csv":list(versao.values()),
            "metricas_por_servico.csv":list(servico.values()),
            "metricas_por_intervalo.csv":list(intervalo.values()),
            "metricas_servico_por_intervalo.csv":list(serv_intervalo.values()),
            "metricas_por_par_servicos.csv":[dict(projeto="TeaStore",**r) for r in pares],
            "metricas_por_commit.csv":[dict(projeto="TeaStore",**r) for r in commits],
            "metricas_por_classe.csv":[dict(projeto="TeaStore",**r) for r in classes],
        }
        # Modelos alternativos: preservar linhas em vez de misturar modelos.
        for nome,saida in [
            ("arquitetura/arquitetura_por_versao.csv","arquitetura_modelos_por_versao.csv"),
            ("arquitetura/arquitetura_por_servico.csv","arquitetura_modelos_por_servico.csv"),
            ("arquitetura/candidatos_granularidade.csv","granularidade_smells_modelos.csv"),
            ("arquitetura/evidencias_granularidade_smells.csv","evidencias_qualitativas_smells.csv"),
        ]:
            rows=self.ler(nome)
            for r in rows:
                self.conferir_commit(r,nome)
            if saida=="arquitetura_modelos_por_versao.csv":
                self.indice(rows,["versao","modelo"],
                    [(v,m) for v in VERSOES for m in ["funcional","funcional_normalizado","arquitetural","completo"]],nome)
            elif saida=="arquitetura_modelos_por_servico.csv":
                self.indice(rows,["versao","modelo","servico"],
                    [(v,m,s) for v in VERSOES for m in ["funcional","funcional_normalizado","arquitetural","completo"]
                     for s in SERVICOS if m!="funcional" or s!="Registry"],nome)
            elif saida=="granularidade_smells_modelos.csv":
                self.indice(rows,["versao","modelo","servico"],
                    [(v,m,s) for v in VERSOES for m in ["todos_servicos","sem_registry"]
                     for s in SERVICOS if m!="sem_registry" or s!="Registry"],nome)
            tabelas[saida]=[dict(projeto="TeaStore",**r) for r in rows]
        diretas = {
            "metricas_por_par_servicos.csv":"evolucao/change_coupling_teastore.csv",
            "metricas_por_commit.csv":"evolucao/historico_por_commit.csv",
            "metricas_por_classe.csv":"ck/ck_por_classe.csv",
            "arquitetura_modelos_por_versao.csv":"arquitetura/arquitetura_por_versao.csv",
            "arquitetura_modelos_por_servico.csv":"arquitetura/arquitetura_por_servico.csv",
            "granularidade_smells_modelos.csv":"arquitetura/candidatos_granularidade.csv",
            "evidencias_qualitativas_smells.csv":"arquitetura/evidencias_granularidade_smells.csv"
        }
        for tabela,fonte in diretas.items():
            for col in dict.fromkeys(k for r in tabelas[tabela] for k in r):
                if col=="projeto":
                    continue
                origem=col
                f=fonte
                if tabela=="metricas_por_commit.csv" and col in {"commit_release","versao_anterior"}:
                    f="granularidade/resumo_tamanho_teastore.csv"
                    origem="commit da versao" if col=="commit_release" else "versao precedente"
                self.colunas.append(dict(tabela=tabela,coluna=col,arquivo_origem=f,
                                          coluna_origem=origem,filtro="{}"))
        return tabelas


def main():
    raiz=Path(__file__).resolve().parents[3]
    p=argparse.ArgumentParser()
    p.add_argument("--base",type=Path,default=raiz/"resultados/TeaStore")
    p.add_argument("--saida",type=Path,default=raiz/"resultados/TeaStore/consolidado")
    p.add_argument("--catalogo",type=Path,default=Path(__file__).with_name("dicionario_metricas.csv"))
    a=p.parse_args()
    c=Consolidador(a.base.resolve())
    tabelas=c.executar()
    with a.catalogo.open(encoding="utf-8-sig",newline="") as f:
        catalogo=list(csv.DictReader(f,delimiter=";"))
    exigir(len(catalogo)==42 and len({r["metrica"] for r in catalogo})==42,"Catalogo diferente das 42 metricas")
    tabelas["dicionario_metricas.csv"]=catalogo
    tabelas["dicionario_colunas.csv"]=c.colunas
    tabelas["validacao_consolidacao.csv"]=c.validacoes
    # Nunca escrever sobre os CSVs de origem.
    destino=a.saida.resolve()
    exigir(destino != c.base and destino.name not in {"ck","centrality","granularidade","evolucao","arquitetura"},
           "Escolha uma pasta exclusiva de consolidacao")
    for nome in [*tabelas,"metadados_consolidacao.json"]:
        exigir(not (destino/nome).exists(), f"Saida existente: {destino/nome}. Use nova pasta.")
    destino.mkdir(parents=True,exist_ok=True)
    for nome,rows in tabelas.items():
        gravar(destino/nome,rows)
        print(f"{nome}: {len(rows)}")
    meta=dict(projeto="TeaStore",versoes=c.commits, fontes_sha256=c.fontes,
              catalogo_sha256=hashlib.sha256(a.catalogo.read_bytes()).hexdigest(),
              registros={n:len(r) for n,r in tabelas.items()},
              modelo_arquitetura="arquitetural",modelo_smells="todos_servicos",
              centralidade=["completo","funcional (historico original)"],
              limitacoes=["CCP nao validada: sem valor consolidado",
                          "OPN provisorio; nao confundir com medida validada",
                          "Eigenvector nao aplicavel: celulas vazias",
                          "God/Nano sao candidatos",
                          "Zero de independência de dados significa nao identificado no escopo",
                          "Vazios preservados; nao equivalem a zero",
                          "Registry ausente no modelo funcional original"],
              validacao="Consistencia interna, nao validacao externa das metricas")
    (destino/"metadados_consolidacao.json").write_text(json.dumps(meta,ensure_ascii=False,indent=2),encoding="utf-8")
    print("Consolidacao concluida:",destino)

if __name__=="__main__":
    main()
