"""Configuração fixa, materialização somente de fontes e evidência de serviços."""
import json
import re
import subprocess as sp
import sys
from pathlib import Path

HERE = Path(__file__).resolve().parent
ROOT = HERE.parents[1]
sys.path.insert(0, str(HERE.parent))
CFG = json.loads((ROOT/'configuracoes/TrainTicket.json').read_text('utf-8-sig'))
import os
REPO = (ROOT / os.getenv('TT_REPO',CFG['caminho_repositorio_local'])).resolve()
VERS = {v['id']: v for v in CFG['versoes']}
OUT = ROOT/'execucoes/TrainTicket'
JAVA = Path('C:/Program Files/Java/jdk-21/bin')
CK = ROOT.parent/'ck/target/ck-0.7.0-jar-with-dependencies.jar'
JP = Path.home()/'.m2/repository/com/github/javaparser/javaparser-core/3.26.3/javaparser-core-3.26.3.jar'
GRAPH = ROOT.parent/'TeaStore/.venv-ccp/Scripts/python.exe'
JAVA = Path(os.getenv('TT_JAVA_BIN',JAVA))
CK = Path(os.getenv('TT_CK',CK))
JP = Path(os.getenv('TT_JAVAPARSER',JP))
GRAPH = Path(os.getenv('TT_GRAPH_PYTHON',GRAPH))
SCOPES = ('java','multilingue')


def git(*args, repo=REPO):
    return sp.check_output(['git','-C',str(repo),*args]).decode('utf8').rstrip('\n')


def version(tag):
    v = VERS[tag]
    if git('remote','get-url','origin').removesuffix('.git') != 'https://github.com/FudanSELab/train-ticket':
        raise ValueError('Origem divergente')
    if git('rev-parse',(v['commit'] if tag=='HEAD' else tag)+'^{commit}') != v['commit']:
        raise ValueError('Referência alterada')
    return v


def production(path, scope='java'):
    if not path:
        return None
    service, _, rel = path.replace('\\','/').partition('/')
    if not re.fullmatch('ts-[a-z0-9-]+-service|ts-common',service):
        return None
    # Entradas Node próprias comprovadas por app.js e package.json.
    if scope=='multilingue' and service=='ts-ticket-office-service' and rel in ('bin/router.js','bin/db.js','bin/www'):
        return service
    if re.search(r'(?i)(^|/)(tests?|target|build|out|node_modules|vendor|bin|dist|generated[^/]*|static|resources|fixtures|mocks?|__pycache__)(/|$)',rel):
        return None
    if rel.startswith('src/main/java/') and rel.endswith('.java'):
        return service
    if scope != 'multilingue' or re.search(r'(?i)(^|/)(test_|setup\.py|.*(_test|\.spec|\.test|\.min)\.)',rel):
        return None
    ext = {'ts-news-service':'.go','ts-avatar-service':'.py',
           'ts-voucher-service':'.py','ts-ticket-office-service':'.js'}
    if service in ext and rel.endswith(ext[service]):
        return service


def read_tree(sha, paths):
    """Batch binário sem checkout. Não gravar configurações brutas nos relatórios."""
    if not paths:
        return {}
    data = ''.join(f'{sha}:{p}\n' for p in paths).encode()
    buf = sp.check_output(['git','-C',str(REPO),'cat-file','--batch'],input=data)
    pos, result = 0, {}
    for p in paths:
        end = buf.index(b'\n',pos)
        size = int(buf[pos:end].split()[2])
        result[p] = buf[end+1:end+1+size]
        pos = end+size+2
    return result


def inventory(v, subset=None):
    sha = v['commit']
    files = set(git('ls-tree','-r','--name-only',sha).splitlines())
    found = {p.split('/')[0] for p in files if re.match('ts-[a-z0-9-]+-service/',p)}
    if found != set(v['microsservicos_candidatos']):
        raise ValueError('Revisar divergência de inventário')
    targets = sorted(subset or found)
    docs = ['pom.xml','README.md','CHANGELOG-1.0.md','docker-compose.yml',
            'deployment/docker-compose-manifests/quickstart-docker-compose.yml',
            'deployment/kubernetes-manifests/quickstart-k8s/yamls/deploy.yaml.sample',
            'deployment/kubernetes-manifests/quickstart-k8s/yamls/svc.yaml']
    entries = {s:s+'/'+v['evidencias'][s]['fonte'] for s in targets}
    paths = [p for p in docs+list(entries.values()) if p in files]
    texts = {p:b.decode('utf8','replace') for p,b in read_tree(sha,paths).items()}
    result = []
    for s,entry in entries.items():
        src = texts.get(entry,'')
        java = entry.endswith('.java')
        start = bool(re.search(r'\bstatic\s+void\s+main\s*\(',src) if java else
                     re.search(r'Flask\(|tornado\.|func main\(|express\(',src))
        docker = s+'/Dockerfile' in files
        pom = s+'/pom.xml' in files
        evidence = []
        for p in docs:
            for i,line in enumerate(texts.get(p,'').splitlines(),1):
                if not line.lstrip().startswith(('#','<!--')) and re.search(r'(?<![\w-])'+s+r'(?![\w-])',line):
                    evidence.append(f'{p}:{i}')
                    break
        compose = bool(re.search(r'(?m)^\s*'+s+r'\s*:',texts.get('docker-compose.yml','')))
        sample = bool(re.search(r'(?m)^\s*name:\s*'+s+r'\s*$',texts.get(docs[-2],'')))
        ok = start and (not java or pom) and (docker or compose or sample)
        result.append(dict(servico=s,fonte=entry,entrada=start,pom=pom,docker=docker,
                           compose=compose,amostra_k8s=sample,referencias='|'.join(evidence),
                           estado='confirmado estaticamente' if ok else 'inconclusivo'))
    return result

