"""Extrator heuristico de dependencias TeaStore, a partir de um commit Git.
Nao executa nem modifica o projeto. Evidencias devem ser revisadas.
"""
import argparse
import csv
import json
import re
import subprocess
from pathlib import Path


def git(*args):
    return subprocess.check_output(['git', '-C', str(repo), *args]).decode('utf-8', errors='replace')


def clean(text):
    # Preserve offsets and lines, hiding comments and string/char literals.
    return re.sub(r'//[^\n]*|/\*[\s\S]*?\*/|"(?:\\.|[^"\\])*"|\'(?:\\.|[^\'\\])*\'',
                  lambda m: re.sub(r'[^\n]', ' ', m.group()), text)


def write_csv(path, fields, rows):
    with path.open('w', encoding='utf-8-sig', newline='') as f:
        w = csv.DictWriter(f, fieldnames=fields)
        w.writeheader()
        w.writerows(rows)


parser = argparse.ArgumentParser(description=__doc__)
parser.add_argument('--repo', default='.')
parser.add_argument('--versao', default='HEAD')
parser.add_argument('--saida', default='arquitetura_extraida')
args = parser.parse_args()
repo = Path(args.repo).resolve()
commit = git('rev-parse', '--verify', args.versao + '^{commit}').strip()
paths = git('ls-tree', '-r', '--name-only', commit).splitlines()
modules = {}
for p in paths:
    m = re.fullmatch(r'services/tools\.descartes\.teastore\.([^/]+)/pom\.xml', p)
    if m:
        suffix = m.group(1)
        modules[suffix] = {'webui': 'WebUI'}.get(suffix, suffix.capitalize())
if not modules:
    parser.error('Nenhum modulo de servico identificado; revise a estrutura desta versao.')
services = {s.upper(): v for s, v in modules.items()}
java = {}
for p in paths:
    if p.endswith('.java') and '/src/main/java/' in p and (p.startswith('services/') or 'registryclient/' in p):
        raw = git('show', commit + ':' + p)
        java[p] = (raw, clean(raw))

# Explicit destination must be first argument of a recognized communication API.
explicit = re.compile(r'\b(?:LoadBalancedCRUDOperations|ServiceLoadBalancer)\s*\.\s*(\w+)\s*\(\s*Service\s*\.\s*(\w+)')
wrappers = {}
for p, (raw, code) in java.items():
    if p.startswith('services/') or not re.search(r'/LoadBalanced(?:Store|Image|Recommender)Operations\.java$', p):
        continue
    targets = {m[2] for m in explicit.finditer(code) if m[1] in ('loadBalanceRESTOperation', 'multicastRESTOperation')}
    if len(targets) == 1:
        wrappers[Path(p).stem] = (next(iter(targets)), p)

rows, review = [], []
for p, (raw, code) in java.items():
    m = re.match(r'services/tools\.descartes\.teastore\.([^/]+)/', p)
    if not m or m[1] not in modules:
        continue
    source = modules[m[1]]
    def record(match, target, kind, rule, helper=''):
        line = raw.count('\n', 0, match.start()) + 1
        dest = services.get(target)
        row = dict(origem=source, destino=dest or target, tipo=kind, arquivo=p, linha=line,
                   regra=rule, trecho=' '.join(raw[match.start():match.end()].split()), biblioteca=helper)
        if not dest or dest == source:
            row['motivo'] = 'destino desconhecido' if not dest else 'mesmo servico (excluido)'
            review.append(row)
        else:
            rows.append(row)
    for match in explicit.finditer(code):
        method, target = match.groups()
        if method == 'preInitializeServiceLoadBalancers':
            continue  # handled below, including multiple arguments
        record(match, target, 'funcional', 'destino_explicito')
    for match in re.finditer(r'\bServiceLoadBalancer\s*\.\s*preInitializeServiceLoadBalancers\s*\(([^()]*)\)', code):
        for target in re.findall(r'\bService\s*\.\s*(\w+)', match[1]):
            record(match, target, 'inicializacao', 'preInicializacao')
    for match in re.finditer(r'\bRegistryClient\s*\.\s*getClient\s*\(\s*\)\s*\.\s*(register|unregister|getServersForService|runAfterServiceIsAvailable)\s*\(', code):
        record(match, 'REGISTRY', 'infraestrutura', 'registry_' + match[1])
        if match[1] == 'runAfterServiceIsAvailable':
            target = re.match(r'\s*Service\s*\.\s*(\w+)', code[match.end():])
            if target:
                record(match, target[1], 'inicializacao', 'aguarda_servico')
    for match in re.finditer(r'\b(LoadBalanced(?:Store|Image|Recommender)Operations)\s*\.\s*(\w+)\s*\(', code):
        if match[1] in wrappers:
            target, helper = wrappers[match[1]]
            record(match, target, 'funcional', 'wrapper_destino_unico', helper)
        else:
            review.append(dict(origem=source, destino='', tipo='', arquivo=p, linha=raw.count('\n',0,match.start())+1, regra='wrapper', trecho=match[0], biblioteca='', motivo='wrapper sem destino unico resolvido'))
    for match in re.finditer(r'\bServiceLoadBalancer\s*\.\s*multicastRESTToOtherServiceInstances\s*\(', code):
        review.append(dict(origem=source, destino='', tipo='', arquivo=p, linha=raw.count('\n',0,match.start())+1, regra='multicast', trecho=match[0], biblioteca='', motivo='verificar destino na implementacao'))

out = Path(args.saida)
out.mkdir(parents=True, exist_ok=True)
fields = ['origem','destino','tipo','arquivo','linha','regra','trecho','biblioteca']
# One edge per pair; functional evidence takes precedence over startup.
priority = {'infraestrutura':0,'inicializacao':1,'funcional':2}
edges = {}
for r in rows:
    key = (r['origem'], r['destino'])
    if key not in edges or priority[r['tipo']] > priority[edges[key]['tipo']]:
        edges[key] = {k:r[k] for k in fields[:3]}
(out/'servicos.txt').write_text('\n'.join(sorted(modules.values()))+'\n', encoding='utf-8')
write_csv(out/'dependencias.csv', fields[:3], [edges[k] for k in sorted(edges)])
write_csv(out/'evidencias.csv', fields, rows)
write_csv(out/'revisao.csv', fields+['motivo'], review)
(out/'metadados_extracao.json').write_text(json.dumps({'commit':commit,'versao_solicitada':args.versao,'arquivos_java':len(java),'servicos':sorted(modules.values()),'arestas':len(edges),'wrappers':wrappers,'metodo':'heuristica estatica especifica TeaStore; requer validacao'},indent=2),encoding='utf-8')
print('Commit:',commit)
print('Servicos:',len(modules),'Dependencias:',len(edges),'Evidencias:',len(rows),'Itens para revisao:',len(review))
for k in sorted(edges):
    print(k[0], '->', k[1], '('+edges[k]['tipo']+')')
if not edges:
    print('ATENCAO: nenhuma dependencia detectada; nao interprete como ausencia de comunicacao.')
