import os
import json
import subprocess as sp
from pathlib import Path
from base import JAVA, JP


def loc(directory, scope):
    langs = 'Java' if scope=='java' else 'Java,Python,Go,JavaScript'
    # Alias de entrada sem extensão apenas na cópia temporária para cloc.
    import tempfile, shutil
    entry=directory/'bin/www'
    if scope=='multilingue' and entry.exists():
        if not entry.read_bytes().startswith(b'#!/usr/bin/env node'):
            raise ValueError('Verificar linguagem do entrypoint')
        with tempfile.TemporaryDirectory(dir=directory.parent) as tmp:
            copy=Path(tmp)/'fontes'
            shutil.copytree(directory,copy)
            (copy/'bin/www').rename(copy/'bin/www.js')
            return loc(copy,scope)
    raw = sp.check_output(['cloc',str(directory),'--include-lang='+langs,'--json','--quiet'],env=dict(os.environ,LC_ALL='C',LANG='C',LC_CTYPE='C'))
    if not raw.strip():
        return None
    result = json.loads(raw)
    return result.get('SUM',{}).get('code')


def structure(root, service, work):
    target = work/'Estrutura.class'
    source = Path(__file__).with_name('Estrutura.java')
    if not target.exists() or source.stat().st_mtime > target.stat().st_mtime:
        sp.run([JAVA/('javac.exe' if os.name=='nt' else 'javac'),'-encoding','UTF-8','-cp',JP,'-d',work,source],check=True)
    output = sp.check_output([JAVA/('java.exe' if os.name=='nt' else 'java'),'-cp',os.pathsep.join(map(str,(JP,work))),'Estrutura',root,service])
    rows = [l.split('\t') for l in output.decode().splitlines()]
    kinds = [r[0] for r in rows]
    return dict(number_of_classes=kinds.count('class'),number_of_entities=kinds.count('Entity'),
                documentos_mongo_complementar=kinds.count('Document'),
                wsic_rest=None if 'revisar' in kinds else kinds.count('rest')),rows


def ned(counts):
    if not counts or None in counts or not sum(counts):
        return None
    return sum(n for n in counts if 5<=n<=20)/sum(counts)


def opn(values):
    return sum(values)/len(values) if values and None not in values else None


def other_routes(path,text):
    """Pontos de revisão. Não presumir que todo método de handler seja endpoint."""
    import ast
    import re
    from arquitetura.evidencias import clean
    if path.endswith('.py'):
        result=[]
        for n in ast.walk(ast.parse(text)):
            if not isinstance(n,ast.FunctionDef):
                continue
            for dec in n.decorator_list:
                if isinstance(dec,ast.Call) and getattr(dec.func,'attr','') in ('route','get','post','put','delete','patch'):
                    result.append((dec.lineno,'Flask'))
            if n.name in ('get','post','put','delete','patch','options','head'):
                result.append((n.lineno,'Tornado a conferir'))
        return sorted(result)
    pattern=r'(?<![\w.])(app|router|web)\.(get|post|put|delete|patch|Get|Post|Put|Delete)\s*\('
    return [(i,'Express/Go') for i,line in enumerate(clean(path,text).splitlines(),1)
            if re.search(pattern,line)]

