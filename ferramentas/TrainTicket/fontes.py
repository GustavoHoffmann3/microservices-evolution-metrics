"""Leitura comum dos extratores, sem importar executores de pilotos."""
import csv
from base import git,production,read_tree

def read(p):
    with p.open(encoding='utf-8-sig') as f:
        return list(csv.DictReader(f,delimiter=';'))


def extract(v):
    paths=git('ls-tree','-r','--name-only',v['commit']).splitlines()
    selected=[p for p in paths if production(p,'multilingue') or
              p.startswith('ts-') and ('/src/main/resources/application' in p and p.endswith(('.yml','.yaml','.properties')) or p.endswith(('/pom.xml','/nginx.conf')))]
    return {p:b.decode('utf8','replace') for p,b in read_tree(v['commit'],selected).items()}
