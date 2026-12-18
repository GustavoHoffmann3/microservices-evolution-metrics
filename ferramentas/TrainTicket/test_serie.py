"""Regressão nos dados produzidos, após preparar a entrega."""
from publicar_serie import *
import unittest
if not (WORK/"consolidado/sha256.json").exists():
    WORK=FINAL
class Serie(unittest.TestCase):
    def test_hashes(self):
        self.assertEqual(manifest(WORK),json.loads((WORK/'consolidado/sha256.json').read_text()))
    def test_estados(self):
        rows=read(WORK/'consolidado/versoes.csv')
        self.assertEqual([r['commit'] for r in rows],[version(t)['commit'] for t in tags])
    def test_historia(self):
        rows=read(WORK/'consolidado/auditoria_git.csv')
        self.assertEqual({(r['versao_anterior'],r['versao'],r['escopo']) for r in rows},{(a,b,s) for a,b in zip(tags,tags[1:]) for s in SCOPES})
        self.assertTrue(all(int(r['divergencias'])==0 for r in rows))
    def test_catalogo(self):
        self.assertEqual({r['metrica'] for r in read(WORK/'consolidado/status_metricas.csv')},{r['metrica'] for r in CATALOG})
    def test_limites(self):
        rows=read(WORK/'consolidado/metricas_por_par_servicos.csv')
        for r in rows:
            if not (int(r['commits_a']) or int(r['commits_b'])):self.assertFalse(r['change_coupling_jaccard'])
            else:self.assertTrue(0<=float(r['change_coupling_jaccard'])<=1)
    def test_arquitetura(self):
        for r in read(WORK/'consolidado/centrality.csv'):
            if r['eigenvector_status']!='calculada':self.assertFalse(r['eigenvector'])
    def test_populacao(self):
        for r in read(WORK/'consolidado/metricas_servico_por_intervalo.csv'):
            if r['estado']!='presente nas duas pontas':
                self.assertFalse(any(r[k] for k in ('number_of_contributors','service_growth_rate','code_churn')))
    def test_reconciliacao(self):
        rows=read(WORK/'consolidado/reconciliacao_pilotos.csv')
        self.assertEqual(len(rows),3*len(TABLES))
        self.assertFalse([r for r in rows if r['tabela']!='cobertura' and int(r['diferencas_campos'])])
if __name__=='__main__':unittest.main()
