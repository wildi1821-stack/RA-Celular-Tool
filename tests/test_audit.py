import tempfile, unittest
from pathlib import Path
from core.backup import inventory
from core.model_catalog import Catalog
class AuditTests(unittest.TestCase):
    def test_linked_backup_root(self):
        with tempfile.TemporaryDirectory() as tmp:
            root=Path(tmp); (root/'real').mkdir()
            try: (root/'link').symlink_to(root/'real',target_is_directory=True)
            except OSError: self.skipTest('Symlink unavailable')
            with self.assertRaises(ValueError): inventory(root/'link')
    def test_catalog_persistence(self):
        with tempfile.TemporaryDirectory() as tmp:
            path=Path(tmp)/'models.db'; Catalog(path).upsert('Test','Example','CPU')
            self.assertEqual(Catalog(path).match('test','example')['cpu'],'cpu')
