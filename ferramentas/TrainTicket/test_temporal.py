import unittest
import networkx as nx
from centrality.ccp import temporal
import base
from TeaStore.arquitetura.extrair_arquitetura_grafos_teastore import testar_algoritmos


class Temporal(unittest.TestCase):
    def test_referencia_grafos(self):
        testar_algoritmos()

    def test_variacao(self):
        with self.assertRaises(ValueError):
            temporal([nx.cycle_graph(n,create_using=nx.DiGraph) for n in (4,5)])

    def test_isolado(self):
        with self.assertRaises(ValueError):
            temporal([nx.empty_graph(4,create_using=nx.DiGraph)]*2)

    def test_taylor(self):
        g=nx.DiGraph([('a','b'),('b','c'),('c','a'),('a','d'),('d','b'),('b','a')])
        h=g.copy()
        h.add_edge('c','d')
        rows=temporal([g,h])
        self.assertEqual(len(rows),8)
        self.assertTrue(all(r['estado']=='experimental' for r in rows))
        self.assertEqual({r['servico'] for r in rows},set(g))


if __name__=='__main__':
    unittest.main(verbosity=2)

