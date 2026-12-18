import hashlib
import statistics as st
from collections import defaultdict
from itertools import combinations
from pydriller import Git
from git import Repo
from contextlib import closing
from base import git, production


class ReadOnlyGit(Git):
    """PyDriller 2.12 escreve no .git/config e usa cat-file persistente por padrão."""
    def _open_repository(self):
        self._repo=Repo(str(self.path))
        self._discover_main_branch(self._repo)

    def close(self):
        self.repo.close()


def identity(author):
    email=(author.email or '').strip().lower()
    name=(author.name or '').strip().lower()
    key=email or ('nome:'+name if name else '')
    bot=('[bot]' in email or '[bot]' in name or email=='action@github.com'
         or name in ('github action','github-actions','dependabot'))
    return (hashlib.sha256(key.encode()).hexdigest() if key else None),bot


def growth(first,last):
    return (last-first)/first*100 if first and last is not None else None


def age(repo,sha,paths):
    now=int(git('show','-s','--format=%ct',sha,repo=repo))
    values=[]
    for path in paths:
        stamp=None
        for line in git('blame','--line-porcelain',sha,'--',path,repo=repo).split('\n'):
            if line.startswith('committer-time '):
                stamp=int(line.split()[1])
            elif line.startswith('\t'):
                values.append((now-stamp)/86400)
                stamp=None
    if not values:
        return {'linhas_analisadas':0,'code_age_medio':None}
    return dict(linhas_analisadas=len(values),code_age_medio=st.mean(values),
                code_age_mediano=st.median(values),code_age_minimo=min(values),
                code_age_maximo=max(values),desvio_padrao=st.pstdev(values),
                idades_negativas=sum(x<0 for x in values))


def interval(repo,first,last,before,after,scope,initial=None,final=None):
    def seconds(h):
        return int(git('show','-s','--format=%ct',h,repo=repo))
    days=(seconds(last)-seconds(first))/86400
    if git('merge-base',first,last,repo=repo)!=first:
        raise ValueError('Ancestralidade inválida')
    hashes=git('rev-list','--no-merges','--reverse',first+'..'+last,repo=repo).splitlines()
    commits,files,review=[],[],[]
    touched=defaultdict(set)
    eligible=set(before)&set(after)
    authors={}
    with closing(ReadOnlyGit(str(repo))) as db:
        for h in hashes:
            c=db.get_commit(h)
            who,bot=identity(c.author)
            changed=set()
            start=len(files)
            for f in c.modified_files:
                a,b=(production(p,scope) for p in (f.old_path,f.new_path))
                s=b or a
                if not s or s=='ts-common' and a in (None,'ts-common'):
                    continue
                event=dict(commit=h,old_path=f.old_path,new_path=f.new_path,tipo=f.change_type.name,
                           adicionadas=f.added_lines,removidas=f.deleted_lines)
                if (f.change_type.name=='RENAME' and a!=b) or s not in (set(before)|set(after)):
                    if s!='ts-common' or a in before or a in after:
                        review.append(event)
                    continue
                files.append(dict(event,servico=s))
                changed.add(s)
                touched[s].add(h)
            if changed:
                authors[h]=(who,bot)
                commits.append(dict(commit=h,data=c.committer_date.isoformat(),autor_id=who,bot=bot,
                                    servicos='|'.join(sorted(changed)),cross_service=len(changed)>=2,
                                    change_set_size=len(files)-start,
                                    code_churn=sum(f['adicionadas']+f['removidas'] for f in files[start:])))
    services=[]
    for s in sorted(set(before)|set(after)):
        if s not in eligible:
            services.append(dict(servico=s,estado='adicionado' if s in after else 'removido'))
            continue
        changes=[f for f in files if f['servico']==s]
        n=len(touched[s])
        plus=sum(f['adicionadas'] for f in changes)
        minus=sum(f['removidas'] for f in changes)
        services.append(dict(servico=s,estado='presente nas duas pontas',number_of_commits=n,
            number_of_contributors=len({authors[h][0] for h in touched[s] if authors[h][0]}),
            contributors_sem_bots=len({authors[h][0] for h in touched[s] if authors[h][0] and not authors[h][1]}),
            adicionadas=plus,removidas=minus,code_churn=plus+minus,change_frequency=n/days if days>0 else None,
            service_growth_rate=growth((initial or {}).get(s),(final or {}).get(s))))
    pairs=[]
    for a,b in combinations(sorted(eligible),2):
        x,y=touched[a],touched[b]
        pairs.append(dict(servico_a=a,servico_b=b,commits_a=len(x),commits_b=len(y),
                          change_coupling=len(x&y),change_coupling_jaccard=len(x&y)/len(x|y) if x|y else None))
    n=len(commits)
    cross=sum(c['cross_service'] for c in commits)
    summary=dict(duracao_dias=days,commits_repositorio=len(hashes),commits_servicos=n,
                 cross_service_commits=cross,cross_service_changes=cross/n if n else None,
                 change_set_size_medio=len(files)/n if n else None,
                 code_churn=sum(c['code_churn'] for c in commits),
                 number_of_contributors=len({w for w,_ in authors.values() if w}),
                 revisoes_pendentes=len(review))
    return dict(metricas_por_intervalo=[summary],metricas_por_commit=commits,
                metricas_servico_por_intervalo=services,metricas_por_par_servicos=pairs,
                evidencias_historico=files,renomeacoes_para_revisao=review)

