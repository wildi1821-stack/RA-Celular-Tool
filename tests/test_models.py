import tempfile, unittest
from pathlib import Path
from core.model_catalog import Catalog
class ModelsTests(unittest.TestCase):
    def setUp(self):
        self.tmp=tempfile.TemporaryDirectory(); self.addCleanup(self.tmp.cleanup); self.path=Path(self.tmp.name)/'models.db'; self.c=Catalog(self.path)
    def test_seed(self): self.assertEqual(len(self.c.search()),23)
    def test_search(self): self.assertEqual(len(self.c.search('TECNO')),3)
    def test_exact(self): self.assertIsNotNone(self.c.match(' Samsung ','Galaxy A54 5G'))
    def test_unknown(self): self.assertIsNone(self.c.match('TCL','unknown'))
    def test_update(self):
        self.c.upsert('TCL','5087Z','test'); self.assertEqual(Catalog(self.path).match('TCL','5087Z')['cpu'],'test')
    def test_literal(self): self.assertEqual(self.c.search("' OR 1=1 --"),[])
