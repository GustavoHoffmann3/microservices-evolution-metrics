import sys,unittest,tempfile
from unittest.mock import patch
with patch.object(sys,'argv',['fluxo','teste','v0.1.0']):
    from fluxo import empty,read,category,models,reviewed,Path

class Integracao(unittest.TestCase):
    def test_sem_eventos(self):
        with tempfile.TemporaryDirectory() as tmp:
            empty(Path(tmp))
            p=Path(tmp)/'metricas_por_commit.csv'
            self.assertEqual(read(p),[])
            self.assertIn('change_set_size',p.read_text('utf-8-sig'))
    def test_implantacao(self):
        self.assertEqual(category('docker-compose.yml'),'implantação')
        self.assertEqual(category('ts-common/src/main/java/X.java'),'biblioteca compartilhada')
    def test_fontes_iguais_config_distinta(self):
        pop={'a','b'}
        row=dict(origem='a',destino='b',tipo='funcional',estado='estatica')
        fix=reviewed([dict(origem='b',destino='a',tipo='inicializacao',commit='abc',evidencia='config:12')],pop,'abc')
        before=models(pop,[row])
        after=models(pop,[row]+fix)
        self.assertEqual(before['funcional'].edges,after['funcional'].edges)
        self.assertNotEqual(before['arquitetural'].edges,after['arquitetural'].edges)
if __name__=='__main__':unittest.main()
