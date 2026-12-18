from validar_serie import *
OK='Extraída e validada'
WAIT='Extraída, aguardando validação'
PART='Extraída parcialmente'
NA='Não aplicável'
INC='Inconclusiva'
FAIL='Falha de extração'
def status(c):
    history={(r['versao'],r['escopo']):r for r in read(P/'auditoria_git.csv')}
    catalog={m['metrica']:(i,m) for i,m in enumerate(CATALOG,1)}
    details=[]
    for r in read(c/'cobertura.csv'):
        i,m=catalog[r['metrica']]
        sc=r['escopo']
        t=r['versao']
        state=r['situacao']
        why=r['observacao']
        tool=m['ferramenta']
        evidence='metricas_por_servico.csv'
        tried='comparação por escopo e serviço'
        remedy='conferência independente de entradas e fontes'
        if i<=6:
            tool='CK 0.7.0'
            tried='cobertura de arquivos, correspondência com JavaParser, somas e médias por classe e serviço'
            why='sem oráculo independente para todos os valores por classe'
            evidence='metricas_por_classe.csv'
            remedy='recalcular amostra por AST incluindo herança e dependências externas'
        if i in (7,8,9,10,11,12,30,31,32,33,34,37,39,42):
            tool='NetworkX e algoritmos TeaStore'
            tried='graus, distâncias, fecho reflexivo, componentes e correspondência das arestas'
            evidence='centrality.csv e arquitetura_modelos_por_versao.csv'
            remedy='revisar completude por perfil e confrontar com rastreamento distribuído'
            if i==12:
                tried='teste de conexão forte e verificação de aplicabilidade por grafo'
                remedy='preservar grafo original e avaliar somente modelos elegíveis'
            else:why='completude das dependências em execução desconhecida'
        if i==13:
            tool='Tenetan 0.3.0'
            evidence='janelas_ccp.csv'
            tried='série completa e janelas contíguas com repetição quando elegíveis'
            why='população variável na série. Isolados e instabilidade avaliados separadamente por janela'
            remedy='revisar janelas experimentalmente, sem imputar nós ou substituir a série'
            state=INC
        if i in (14,15,16,17,18,19,20):
            tool='cloc 2.12' if i==14 else 'Git e inventário' if i==15 else 'JavaParser e revisão de rotas'
            tried='conferência por serviço, agregação e amostra de fontes'
            why='cobertura semântica requer revisão'
            if i==14:why='agregados conferidos, sem recontagem independente de todos os arquivos'
            if i==15:
                evidence='inventário por versão em arquitetura'
                why='confirmação estática com evidência de implantação, sem comprovação operacional'
            if i==16 and sc!='java':
                why='rotas candidatas em frameworks distintos, sem validação de equivalência'
            if i==17:
                why='proxy REST provisória sem comprovação de uso interserviços'
                state=PART if sc=='java' else INC
                remedy='confrontar endpoints com chamadas e consumidores'
            if i==18:why='faixa inclusiva 5 a 20 conferida, dependente da população JavaParser'
            if i==19:why='classes nomeadas, conferir tipos internos e diferenças em relação ao CK'
            if i==20:why='JPA apenas, documentos MongoDB preservados à parte'
        if i==26:
            tool='git blame'
            tried='idades por linha, média ponderada e amostra com --porcelain'
            why='origens e efeitos de reconstruções sem auditoria linha a linha integral'
            remedy='ampliar amostragem de origens históricas e datas'
        if i in (21,22,23,24,25,27,28,29):
            h=history[t,sc]
            state=OK
            tool='Git e PyDriller 2.12'
            evidence='auditoria_git.csv e metricas_servico_por_intervalo.csv'
            tried='git log --numstat -M, interseção de serviços, conjuntos por commit e recálculo das razões'
            why='validação no recorte documentado'
            remedy='preservar delimitação de produção e revisar movimentos em análise complementar'
            if i==25:why='identidades normalizadas conforme protocolo, sem unificar aliases de uma pessoa'
            if i==23:
                evidence='metricas_por_par_servicos.csv'
                why=h['uniao_vazia']+' uniões vazias em '+h['pares']+' pares. Jaccard sem denominador fica vazio, contagem preservada'
                if int(h['uniao_vazia']):state=PART
            if i in (27,28) and not int(h['commits_servicos']):
                state=NA
                why='nenhum commit elegível, média ou fração indefinida'
            if i==29:
                tried='confronto com LOC de ambas as fotografias e recálculo em percentual'
                if int(r['nao_analisados']):state=PART;why='LOC inicial ausente ou nulo'
            if int(h['commits_servicos'])==1:why+=' | um único commit elegível'
        if i in (35,36):
            tool='Heurísticas TeaStore'
            state=PART
            tried='quartis e sensibilidade CK e JavaParser'
            why='candidatos experimentais, sem confirmação qualitativa integral'
            evidence='granularidade_smells_modelos.csv'
            remedy='revisar responsabilidades, coesão e fronteiras'
        if i in (38,40,41):
            tool='triagem estática de perfis e fontes'
            state=PART if i==40 else INC
            tried='configurações sanitizadas, repositórios, acessos e módulos compartilhados'
            why='propriedade e execução não comprovadas' if i!=40 else 'cobertura restrita aos padrões de ts-common'
            evidence='arquitetura por versão, persistencia.csv'
            remedy='validar esquemas, consultas, bibliotecas e perfis efetivos sem expor segredos'
            if i==40 and not read(R/t/'metricas_por_versao.csv')[0]['dados_shared_persistence']:
                state=INC
                why='sem fontes elegíveis ou evidência suficiente de persistência compartilhada'
        if r['situacao']==FAIL:state=FAIL
        details.append(dict(r,modelo=sc if sc in ("arquitetural","funcional","funcional_normalizado","completo","assincrono","sincrono_assincrono","com_dashboard") else "",id_catalogo=i,situacao=state,motivo=why,tentativa=tried,ferramenta=tool,evidencia=evidence,
            impacto={OK:'restrito à população definida',PART:'interpretação parcial',INC:'sem conclusão',WAIT:'validação pendente',NA:'sem valor aplicável',FAIL:'sem medida confiável'}[state],
            alternativa=remedy,revisao_manual=state not in (OK,NA)))
    full=[]
    for i,m in enumerate(CATALOG,1):
        subset=[r for r in details if r['id_catalogo']==i]
        assert subset
        count=Counter(r['situacao'] for r in subset)
        state=next(iter(count)) if len(count)==1 else FAIL if FAIL in count else PART
        full.append(dict(id_catalogo=i,metrica=m['metrica'],categoria=m['categoria'],situacao=state,
            escopos='|'.join(sorted({r['escopo'] for r in subset})),avaliacoes=len(subset),
            distribuicao=json.dumps(count,ensure_ascii=False),motivos=' | '.join(sorted({r['motivo'] for r in subset})),
            evidencia=subset[0]['evidencia'],detalhes='status_detalhado.csv'))
    save(c/'status_metricas.csv',full,keys=['metrica'])
    save(c/'status_detalhado.csv',details,keys=['versao','metrica','escopo'])
    print(Counter(x['situacao'] for x in full))

