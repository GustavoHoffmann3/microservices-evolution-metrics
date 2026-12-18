import os
import re
import subprocess as sp
from pathlib import Path
from base import CK, JAVA
from TeaStore.ck.extrair_ck_teastore import agregar, sha256, HASH_JAR, ler_csv, METRICAS, TIPOS


def aggregate(rows):
    classes = [r for r in rows if r['type']=='class']
    return agregar(classes) if classes else {}


def measure(root, service, dest):
    if sha256(CK)!=HASH_JAR:
        raise ValueError('CK divergente')
    dest.mkdir(parents=True)
    log = sp.run([JAVA/('java.exe' if os.name=='nt' else 'java'),'-jar',CK,root,'false','0','false',str(dest)+'/'],
                 stdout=sp.PIPE,stderr=sp.STDOUT)
    (dest/'ck.log').write_bytes(log.stdout)
    log.check_returncode()
    message=log.stdout.decode('utf8','replace')
    if 'Metrics extracted!!!' not in message or re.search(r'(?im)^\s*(?:Error in |Exception in thread|Caused by:)|\bERROR\b',message):
        raise ValueError('Falha no log CK')
    fields,rows = ler_csv(dest/'class.csv',',')
    if not {'file','class','type','lcom*',*METRICAS}<=set(fields):
        raise ValueError('Cabeçalho CK')
    result = []
    for row in rows:
        rel = Path(row['file']).resolve().relative_to(root.resolve())
        if rel.parts[0]==service:
            result.append(dict(row,file=rel.as_posix(),servico=service))
    represented={r['file'] for r in result}
    if represented!={f.relative_to(root).as_posix() for f in (root/service).rglob('*.java')}:
        raise ValueError('Cobertura CK incompleta')
    if any(r['type'] not in (*TIPOS, "innerclass") or any(int(r[k])<0 for k in METRICAS) for r in result):
        raise ValueError('Tipo ou métrica CK')
    if not result:
        raise ValueError('CK sem tipos')
    return result

