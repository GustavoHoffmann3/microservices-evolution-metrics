"""Contraprova por Git nativo, independente de PyDriller. Não exporta identidades."""
from serie_git import *
from collections import defaultdict,Counter
from datetime import datetime
from itertools import combinations
import math
def native(a,b):
    result={}
    for part in git('log','--format=%x1e%H%x00%ae%x00%an%x00','--no-merges','--numstat','-M','-z',a+'..'+b).split('\x1e')[1:]:
        h,email,author,body=part.split('\0',3)
        who=email.strip().lower() or 'nome:'+author.strip().lower()
        entries=[]
        fields=iter(body.strip('\n\0').split('\0'))
        for field in fields:
            if not field:continue
            x,y,p=field.split('\t',2)
            old,new=(p,p) if p else (next(fields),next(fields))
            entries.append((old,new,x,y))
        result[h]=who,entries
    return result
def verify(a,b,scope,ref):
    p=P/'intervalos'/b/scope
    total=read(p/'metricas_por_intervalo.csv')[0]
    changes=read(p/'metricas_por_commit.csv')
    files=read(p/'evidencias_historico.csv')
    rows=read(p/'metricas_servico_por_intervalo.csv')
    pairs=read(p/'metricas_por_par_servicos.csv')
    all_services={r['servico'] for r in rows}
    common={r['servico'] for r in rows if r['estado']=='presente nas duas pontas'}
    days=(datetime.fromisoformat(total['data_final'])-datetime.fromisoformat(total['data_anterior'])).total_seconds()/86400
    assert int(total['commits_repositorio'])==len(ref) and math.isclose(float(total['duracao_dias']),days)
    expected=Counter()
    for h,(who,items) in ref.items():
        for old,new,x,y in items:
            s,t=production(old,scope),production(new,scope)
            if t in all_services and s==t:expected[h,new,t,x,y]+=1
    actual=Counter((r['commit'],(r['new_path'] or r['old_path']).replace('\\','/'),r['servico'],r['adicionadas'],r['removidas']) for r in files)
    issues=[dict(commit=h,arquivo=p,servico=s,adicionadas=x,removidas=y,origem=source) for source,diff in [('git',expected-actual),('PyDriller',actual-expected)] for h,p,s,x,y in diff]
    save(p/'divergencias.csv',issues)
    touched=defaultdict(set)
    by_commit=defaultdict(list)
    for r in files:
        touched[r['servico']].add(r['commit'])
        by_commit[r['commit']].append(r)
    def churn(rs):return sum(int(r['adicionadas'])+int(r['removidas']) for r in rs)
    def authors(hs):return len({ref[h][0] for h in hs})
    n=len(changes)
    assert set(by_commit)=={r['commit'] for r in changes} and n==int(total['commits_servicos'])
    assert authors(by_commit)==int(total['number_of_contributors'])
    cross=0
    for r in changes:
        group=by_commit[r['commit']]
        ss={x['servico'] for x in group}
        assert set(r['servicos'].split('|'))==ss and len(group)==int(r['change_set_size']) and churn(group)==int(r['code_churn'])
        cross+=len(ss)>1
    assert churn(files)==int(total['code_churn']) and cross==int(total['cross_service_commits'])
    def equal(value,target):
        assert (value=='' if target is None else math.isclose(float(value),target)),(value,target)
    equal(total['change_set_size_medio'],len(files)/n if n else None)
    equal(total['cross_service_changes'],cross/n if n else None)
    for r in rows:
        s=r['servico']
        if s not in common:
            assert not any(r.get(k) for k in ('number_of_commits','number_of_contributors','code_churn','change_frequency','service_growth_rate'))
            continue
        assert authors(touched[s])==int(r['number_of_contributors']) and len(touched[s])==int(r['number_of_commits'])
        assert churn(x for x in files if x['servico']==s)==int(r['code_churn'])
        equal(r['change_frequency'],len(touched[s])/days if days>0 else None)
    assert {(x['servico_a'],x['servico_b']) for x in pairs}==set(combinations(sorted(common),2))
    for r in pairs:
        x,y=touched[r['servico_a']],touched[r['servico_b']]
        assert int(r['change_coupling'])==len(x&y)
        equal(r['change_coupling_jaccard'],len(x&y)/len(x|y) if x|y else None)
    return dict(**total,arquivos=len(files),divergencias=len(issues),pares=len(pairs),uniao_vazia=sum(not r['change_coupling_jaccard'] for r in pairs),
        persistentes=len(common),adicionados='|'.join(r['servico'] for r in rows if r['estado']=='adicionado'),
        removidos='|'.join(r['servico'] for r in rows if r['estado']=='removido'))
if __name__=='__main__':
    audit=[]
    for a,b in zip(tags,tags[1:]):
        ref=native(version(a)['commit'],version(b)['commit'])
        for sc in SCOPES:
            if not (P/'intervalos'/b/sc/'ok.json').exists():continue
            row=verify(a,b,sc,ref)
            print(b,sc,row['arquivos'],row['divergencias'],flush=True)
            audit.append(row)
    save(P/'auditoria_git.csv',audit)

