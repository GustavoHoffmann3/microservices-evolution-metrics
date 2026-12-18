import csv
import json
import os
import subprocess as sp
import tempfile
import unittest
from pathlib import Path
from unittest.mock import patch

import networkx as nx
import executar as ex
from base import OUT, VERS, version, git, production, REPO
from arquitetura.evidencias import scan, reviewed, independence
from arquitetura.modelos import classify, smells, architectural
from centrality.grafos import models, centrality
from ck.medir import aggregate, measure
from consolidacao.tabelas import save, consolidate, coverage, CATALOG
from evolucao.historico import age, growth, interval
from granularidade.medir import loc, ned, opn, structure

A,B,C='ts-a-service','ts-b-service','ts-c-service'
PY='ts-avatar-service'
SOURCE="""package a;
interface Base { @GetMapping("/hello") String hello(); }
@RestController public class Item implements Base {
  public String hello(){return "a";}
  @PostMapping("/add") public int add(int x){if(x>0)return x;return 0;}
  public void hidden(){}
  // @GetMapping("/not") public void nope(){}
}
@Entity class Order {}
@Document class Other {}
enum State { YES }
"""
P=A+'/src/main/java/a/Item.java'


def read(path):
    with path.open(encoding='utf-8-sig') as f:
        return list(csv.DictReader(f,delimiter=';'))


class Controls(unittest.TestCase):
    def test_catalogo(self):
        self.assertEqual(len({r['metrica'] for r in CATALOG}),42)

    def test_tags(self):
        self.assertEqual(list(VERS),git('tag').splitlines()+['HEAD'])
        for r in VERS:
            self.assertEqual(version(r)['commit'],git('rev-parse',r+'^{commit}'))
        self.assertNotEqual(VERS['0.1.0']['commit'],VERS['v0.1.0']['commit'])

    def test_ancestrais(self):
        for a,b in zip(VERS,list(VERS)[1:]):
            self.assertEqual(git('merge-base',a,b),VERS[a]['commit'])

    def test_inventario(self):
        for tag in ['HEAD','v1.0.0']:
            subset=[s for s in VERS[tag]['microsservicos_candidatos'] if 'C' not in VERS[tag]['evidencias'][s]['sinais']]
            self.assertEqual(len(subset),6)
            rows=ex.inventory(VERS[tag],subset)
            self.assertTrue(all(r['entrada'] and r['pom'] and r['amostra_k8s'] and not r['compose'] for r in rows))
            self.assertTrue(any(r['servico']=='ts-gateway-service' for r in rows))

    def test_fonte(self):
        self.assertEqual(production(P),A)
        self.assertIsNone(production(P.replace('main','test')))
        self.assertIsNone(production(P.replace('/a/','/generated/')))
        self.assertIsNone(production('ts-ui-dashboard/static/app.js','multilingue'))

    def test_bin_node(self):
        for name in ('bin/router.js','bin/db.js','bin/www'):
            path='ts-ticket-office-service/'+name
            self.assertEqual(production(path,'multilingue'),'ts-ticket-office-service')
            self.assertIsNone(production(path,'java'))
        self.assertIsNone(production('ts-ticket-office-service/bin/generated.js','multilingue'))
        self.assertFalse(ex.other_routes('app.js',"req.app.get('env')"))
        with tempfile.TemporaryDirectory(dir=OUT) as d:
            folder=Path(d)
            (folder/'bin').mkdir()
            (folder/'bin/www').write_text('#!/usr/bin/env node\nconsole.log(1);\n')
            self.assertGreater(loc(folder,'multilingue'),0)
            self.assertTrue((folder/'bin/www').exists())

    def test_poliglota(self):
        for p in [PY+'/app.py','ts-news-service/src/main/main.go','ts-ticket-office-service/app.js']:
            self.assertIsNone(production(p))
            self.assertEqual(production(p,'multilingue'),p.split('/')[0])
        for p in [PY+'/test_main.py','ts-ticket-office-service/node_modules/a.js','ts-news-service/main_test.go']:
            self.assertIsNone(production(p,'multilingue'))

    def test_ned(self):
        self.assertEqual(ned([4,5,20,21]),.5)
        self.assertIsNone(ned([0]))
        self.assertIsNone(ned([1,None]))

    def test_opn(self):
        self.assertEqual(opn([0,4]),2)
        self.assertIsNone(opn([None,4]))

    def test_crescimento(self):
        self.assertEqual(growth(10,5),-50)
        self.assertEqual(growth(10,0),-100)
        self.assertIsNone(growth(0,10))
        self.assertIsNone(growth(5,None))

    def test_agregacao(self):
        rows=[dict(type=t,**{k:n for k in ex.CK_NAMES}) for t,n in [('class',2),('class',4),('interface',60)]]
        r=aggregate(rows)
        for k in ex.CK_NAMES:
            self.assertEqual([r[k+'_'+suffix] for suffix in ('soma','media','mediana','min','max','desvio_padrao')],[6,3,3,2,4,1])
        self.assertFalse(aggregate([]))

    def test_heranca(self):
        with tempfile.TemporaryDirectory(dir=OUT) as d:
            w=Path(d)
            (w/P).parent.mkdir(parents=True)
            (w/P).write_text(SOURCE)
            data,_=structure(w,A,w)
            self.assertEqual(data,dict(number_of_classes=3,wsic_rest=2,number_of_entities=1,documentos_mongo_complementar=1))
            (w/P).write_text(SOURCE.replace('implements Base','implements Missing'))
            self.assertIsNone(structure(w,A,w)[0]['wsic_rest'])

    def test_comentarios(self):
        for src in ['// restTemplate.exchange("http://ts-b-service");','/* restTemplate.exchange("http://ts-b-service"); */']:
            self.assertEqual(scan(A,P,src,{A,B}),[])
        self.assertFalse(scan(A,'src/test/java/T.java','restTemplate.exchange("http://ts-b-service");',{A,B}))

    def test_revisao_frameworks(self):
        self.assertEqual(len(ex.other_routes('app.py','@app.route("/")\ndef home(): pass')),1)
        self.assertEqual(len(ex.other_routes('main.go','//web.Get("x")\nweb.Get("/", run)')),1)
        self.assertEqual(len(ex.other_routes('app.js','app.post("/",cb)')),1)
        self.assertFalse(scan(PY,'app.py','"""requests.get("http://ts-b-service")"""',{PY,B}))

    def test_tipos_incertos(self):
        self.assertEqual(scan(A,P,'String x="http://ts-b-service";',{A,B})[0]['estado'],'revisar')
        self.assertEqual(scan(A,'application.yml','redis:\n  host: localhost',{A})[0]['tipo'],'infraestrutura')
        self.assertEqual(independence([dict(tipo='banco',servico=A,direto=True,validado=True,evidencia='p')],True)['shared_database'],None)

    def test_rest(self):
        r=scan(A,P,'String url=getServiceUrl("ts-b-service"); restTemplate.exchange(url+"/x",method);',{A,B})
        self.assertEqual(r[0]['estado'],'estatica')
        self.assertEqual(r[0]['destino'],B)

    def test_python(self):
        r=scan(PY,'app.py','requests.get("http://ts-b-service")',{PY,B})
        self.assertEqual(r[0]['estado'],'estatica')

    def test_inicio(self):
        r=scan(A,P,'@PostConstruct void init(){restTemplate.getForObject("http://ts-b-service");}',{A,B})
        self.assertEqual(r[0]['tipo'],'inicializacao')

    def test_rota(self):
        r=scan(A,'application.yml','uri: lb://ts-b-service\n# uri: lb://ts-c-service',{A,B,C})
        self.assertEqual(len(r),1)
        self.assertEqual(r[0]['estado'],'revisar')
        self.assertFalse(models({A,B},r)['funcional'].edges)

    def test_fila(self):
        r=scan(A,P,'rabbitTemplate.convertAndSend(Queues.queueName,x);',{A,B})
        self.assertFalse(models({A,B},r)['assincrono'].edges)
        item=dict(commit='x',tipo='assincrona',origem=B,destino=A,evidencia='arquivo:1')
        with self.assertRaises(ValueError):
            reviewed([item],{A,B},'x')
        item.update(produtor=A,consumidor=B,binding='fila1',justificativa_direcao='B requer evento de A')
        g=models({A,B},reviewed([item],{A,B},'x'))
        self.assertEqual(set(g['assincrono'].edges),{(B,A)})
        self.assertFalse(g['arquitetural'].edges)

    def test_modelos(self):
        r=[dict(origem=A,destino=B,tipo='inicializacao',estado='estatica'),
           dict(origem=B,destino=C,tipo='infraestrutura',estado='revisada')]
        g=models({A,B,C},r,True)
        self.assertEqual([g[k].number_of_edges() for k in ('funcional','arquitetural','completo')],[0,1,2])
        self.assertIn('ts-ui-dashboard',g['com_dashboard'])
        self.assertNotIn('ts-ui-dashboard',g['completo'])

    def test_centralidade(self):
        g=nx.DiGraph([(A,B),(B,C)])
        r={x['servico']:x for x in centrality(g)}
        self.assertEqual(r[B]['betweenness'],.5)
        self.assertEqual(r[B]['degree'],1)
        self.assertEqual(r[B]['in_degree'],.5)
        self.assertEqual(r[B]['out_degree'],.5)
        self.assertEqual(r[A]['closeness_saida'],r[C]['closeness_entrada'])
        self.assertIsNone(r[A]['eigenvector'])
        g.add_edge(C,A)
        self.assertAlmostEqual(centrality(g)[0]['eigenvector'],3**-.5)

    def test_isolado(self):
        g=nx.DiGraph([(A,B)])
        g.add_node(C)
        result=architectural({'teste':g})['teste']
        self.assertAlmostEqual(result['resumo']['propagation_cost'],400/9)
        self.assertIsNone(result['servicos'][-1]['instabilidade'])
        self.assertEqual(centrality(g)[-1]['degree'],0)
        self.assertFalse(centrality(nx.empty_graph(1,create_using=nx.DiGraph)))

    def test_quartis(self):
        smells.testar_algoritmos()
        rows=[dict(servico=str(i),**{k:i for k in smells.METRICAS}) for i in range(5)]
        _,candidates=classify(rows)
        self.assertTrue(candidates[0]['candidato_nano_service'])
        self.assertTrue(candidates[-1]['candidato_god_service'])
        self.assertFalse(candidates[3]['candidato_god_service'])
        rows[0]['loc']=None
        self.assertIsNone(classify(rows))

    def test_dados(self):
        items=[dict(tipo=t,servico=s,id='x',validado=True,evidencia='r',direto=True,proprietario=A)
               for t in ('banco','componente') for s in (A,B)]
        r=independence(items,True)
        for k in ('shared_database','shared_persistence','cross_service_data_access'):
            self.assertEqual(r[k],1)
            self.assertIsNone(independence([],False)[k])
            self.assertEqual(independence([],True)[k],0)
        items[1]['direto']=False
        self.assertEqual(independence(items,True)['cross_service_data_access'],0)

    def test_cobertura(self):
        r=coverage(1,{A,B},{A},'java')
        self.assertEqual((r['elegiveis'],r['analisados'],r['nao_analisados']),(2,1,1))
        with self.assertRaises(ValueError):
            coverage(1,{A},{C},'java')

    def test_csv(self):
        with tempfile.TemporaryDirectory(dir=OUT) as tmp:
            p=Path(tmp)
            for s in (A,B):
                save(p/s,[dict(servico=s,loc=None,media=2.5)],dict(escopo='java'))
            consolidate([p/A,p/B],p/'total',('servico',))
            self.assertTrue((p/'total').read_bytes().startswith(b'\xef\xbb\xbf'))
            self.assertEqual(read(p/'total')[0]['loc'],'')
            self.assertEqual(read(p/'total')[1]['media'],'2.5')
            with self.assertRaises(ValueError):
                consolidate([p/A,p/A],p/'duplo',('servico',))

    def test_cloc(self):
        with tempfile.TemporaryDirectory(dir=OUT) as tmp:
            folder=Path(tmp)
            (folder/'Item.java').write_text('// comment\n\nclass Item {}\n')
            (folder/'main.py').write_text('# comment\nprint(1)\n')
            self.assertEqual(loc(folder,'java'),1)
            self.assertEqual(loc(folder,'multilingue'),2)

    def test_integracao_sintetica(self):
        with tempfile.TemporaryDirectory(dir=OUT) as tmp:
            dest=Path(tmp)
            v=dict(id='controle',commit='a'*40)
            data={P:SOURCE.encode(),PY+'/app.py':b'print(1)\n'}
            inv=[dict(servico=s,entrada=True,estado='confirmado estaticamente') for s in (A,PY)]
            v['evidencias']={A:dict(linguagem='Java'),PY:dict(linguagem='Python')}
            with patch.object(ex,'inventory',return_value=inv),patch.object(ex,'git',return_value='\n'.join(data)),\
                 patch.object(ex,'read_tree',return_value=data),patch.object(ex,'age',return_value=dict(linhas_analisadas=2,code_age_medio=1)):
                ex.snapshot(v,dest,{})
            self.assertFalse((dest/'falhas.csv').exists(),(dest/'falhas.csv').read_text('utf-8-sig') if (dest/'falhas.csv').exists() else '')
            self.assertEqual(len(read(dest/'multilingue/metricas_por_servico.csv')),2)
            j=read(dest/'java/metricas_por_servico.csv')[0]
            self.assertEqual(j['ck_classes'],'3')
            self.assertEqual(j['wsic_rest'],'2')
            self.assertEqual(read(dest/'metricas_por_versao.csv')[0]['dados_shared_database'],'')
            self.assertFalse((dest/'java/candidatos_granularidade.csv').exists())
            from consolidacao.tabelas import package
            (dest/'metadados.json').write_text(json.dumps(v | {'versao':'controle'}))
            with patch('base.version',return_value=v):
                package([dest],dest/'resumo')
            self.assertEqual(len(read(dest/'resumo/metricas_por_servico.csv')),5)


class Evolution(unittest.TestCase):
    @classmethod
    def setUpClass(cls):
        cls.tmp=tempfile.TemporaryDirectory(dir=OUT)
        repo=cls.repo=Path(cls.tmp.name)
        def run(*args,day=1):
            date=f'2020-01-{day:02d}T00:00:00Z'
            return sp.check_output(['git','-C',str(repo),'-c','user.name=Controle','-c','user.email=teste@example.invalid',
                '-c','commit.gpgsign=false','-c','core.autocrlf=false',*args],
                env=dict(os.environ,GIT_AUTHOR_DATE=date,GIT_COMMITTER_DATE=date)).decode().strip()
        def change(path,text):
            f=repo/path
            f.parent.mkdir(parents=True,exist_ok=True)
            f.write_text(text)
        run('init','-q','-b','main')
        change(P,'class Item {}\n')
        change(B+'/src/main/java/X.java','class X {}\n')
        change(PY+'/app.py','print(1)\n')
        run('add','.')
        run('commit','-qm','inicio')
        cls.first=run('rev-parse','HEAD')
        run('switch','-q','-c','feature')
        change(P,'class Item { int i; }\n')
        change(B+'/src/main/java/X.java','class X { int j; }\n')
        change(PY+'/app.py','print(2)\n')
        run('commit','-qam','dois',day=2)
        run('switch','-q','main')
        change('README.md','teste')
        run('add','.')
        run('commit','-qm','docs',day=2)
        run('merge','--no-ff','-qm','merge','feature',day=3)
        cls.last=run('rev-parse','HEAD')
        run('mv',P,B+'/src/main/java/Item.java')
        run('commit','-qm','rename',day=4)
        cls.moved=run('rev-parse','HEAD')
        change('docker-compose.yml','services: {}')
        run('add','docker-compose.yml')
        run('commit','-qm','deploy',day=5)
        cls.deploy=run('rev-parse','HEAD')
        cls.config=(repo/'.git/config').read_bytes()
        cls.result=interval(repo,cls.first,cls.last,{A,B},{A,B},'java')

    @classmethod
    def tearDownClass(cls):
        # GitPython pode manter handles do cat-file no Windows.
        import gc
        gc.collect()
        cls.tmp.cleanup()

    def test_apenas_implantacao(self):
        r=interval(self.repo,self.moved,self.deploy,{A,B},{A,B},'java',{A:3,B:1},{A:3,B:1})
        m=r['metricas_por_intervalo'][0]
        self.assertEqual((m['commits_servicos'],m['number_of_contributors'],m['code_churn']),(0,0,0))
        self.assertIsNone(m['change_set_size_medio'])
        self.assertIsNone(m['cross_service_changes'])
        self.assertIsNone(r['metricas_por_par_servicos'][0]['change_coupling_jaccard'])
        for x in r['metricas_servico_por_intervalo']:
            self.assertEqual((x['service_growth_rate'],x['change_frequency']),(0,0))

    def test_config_preservada(self):
        self.assertEqual(self.config,(self.repo/'.git/config').read_bytes())

    def test_intervalo_integrado(self):
        def fake(h):
            return dict(id=h,commit=h,data='controle',microsservicos_candidatos=[A,B,PY],
                        evidencias={s:dict(linguagem='Java' if s!=PY else 'Python') for s in (A,B,PY)})
        inv=[dict(servico=s,estado='confirmado estaticamente') for s in (A,B,PY)]
        def tree(h,files):
            return {p:git('show',h+':'+p,repo=self.repo).encode() for p in files}
        with tempfile.TemporaryDirectory(dir=OUT) as work, patch.object(ex,'REPO',self.repo), \
                patch.object(ex,'inventory',return_value=inv),patch.object(ex,'read_tree',side_effect=tree), \
                patch.object(ex,'git',side_effect=lambda *args:git(*args,repo=self.repo)):
            ex.run_interval(fake(self.first),fake(self.last),Path(work))
            for sc,n in [('java',2),('multilingue',3)]:
                folder=Path(work)/sc
                self.assertEqual(len(read(folder/'metricas_servico_por_intervalo.csv')),n)
                self.assertEqual(len(read(folder/'cobertura.csv')),8)
                self.assertEqual(read(folder/'metricas_por_intervalo.csv')[0]['duracao_dias'],'2.0')

    def test_rename(self):
        data=interval(self.repo,self.last,self.moved,{A,B},{A,B},'java')
        self.assertEqual(len(data['renomeacoes_para_revisao']),1)
        self.assertFalse(data['metricas_por_commit'])

    def test_merge(self):
        r=self.result['metricas_por_intervalo'][0]
        self.assertEqual((r['commits_repositorio'],r['commits_servicos'],r['code_churn']),(2,1,4))
        self.assertEqual(r['cross_service_changes'],1)
        self.assertEqual(r['change_set_size_medio'],2)
        self.assertEqual(r['number_of_contributors'],1)

    def test_pares(self):
        p=self.result['metricas_por_par_servicos'][0]
        self.assertEqual((p['change_coupling'],p['change_coupling_jaccard']),(1,1))
        self.assertEqual(self.result['metricas_servico_por_intervalo'][0]['change_frequency'],.5)

    def test_idade(self):
        self.assertEqual(age(self.repo,self.last,[P])['code_age_medio'],1)

    def test_multilingue(self):
        pop={A,B,PY}
        result=interval(self.repo,self.first,self.last,pop,pop,'multilingue')
        self.assertEqual(result['metricas_por_intervalo'][0]['code_churn'],6)
        self.assertEqual(result['metricas_por_commit'][0]['change_set_size'],3)

    def test_ausentes(self):
        rows=interval(self.repo,self.first,self.last,{A,C},{A,B},'java')['metricas_servico_por_intervalo']
        self.assertEqual([r['estado'] for r in rows[1:]],['adicionado','removido'])
        self.assertTrue(all(r.get('number_of_commits') is None for r in rows[1:]))

    def test_vazio(self):
        result=interval(self.repo,self.first,self.first,{A,B},{A,B},'java')
        self.assertIsNone(result['metricas_por_par_servicos'][0]['change_coupling_jaccard'])
        self.assertIsNone(result['metricas_por_intervalo'][0]['cross_service_changes'])
        self.assertIsNone(result['metricas_servico_por_intervalo'][0]['change_frequency'])


if __name__=='__main__':
    OUT.mkdir(exist_ok=True,parents=True)
    unittest.main(verbosity=2)

