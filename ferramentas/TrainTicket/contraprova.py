"""Conferência de classes e anotações por fonte, sem substituir a análise sintática."""
from validar_serie import *
from arquitetura.evidencias import clean
def inspect(t):
    v=version(t)
    items=[r for r in read(P/'amostras.csv') if r['versao']==t]
    raw=read_tree(v['commit'],[r['arquivo'] for r in items])
    types=read(P/t/'java/metricas_por_classe.csv')
    for r in items:
        p=r['arquivo']
        rows=read(P/t/'estrutura'/(r['servico']+'.csv'))
        src=clean(p,raw[p].decode('utf-8-sig'))
        parsed=[z['elemento'] for z in rows if z['tipo']=='class' and z['origem'].replace('\\','/')==p]
        ck=[z['class'].split('.')[-1] for z in types if z['file']==p and z['type']=='class']
        r.update(ck='|'.join(ck),parser='|'.join(parsed),mesmas_classes=sorted(ck)==sorted(parsed)==sorted(r['classes'].split('|')))
        if p.endswith('/OrderController.java'):
            methods=[i for i,l in enumerate(src.splitlines(),1) if re.search(r'@(Get|Post|Put|Delete|Patch)Mapping\b|@RequestMapping\(.*method\s*=',l)]
            ast=[int(z['elemento'].split(':')[-1]) for z in rows if z['tipo']=='rest' and z['origem'].endswith('.OrderController')]
            r.update(anotacoes_metodo='|'.join(map(str,methods)),ast_operacoes='|'.join(map(str,sorted(ast))),mesmas_operacoes=sorted(ast)==methods)
    return items
if __name__=='__main__':
    rows=[x for t in tags if (P/(t+'.ok')).exists() for x in inspect(t)]
    save(P/'amostras_conferidas.csv',rows)
    print(Counter((r['mesmas_classes'],r.get('mesmas_operacoes')) for r in rows))

