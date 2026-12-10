import tempfile
import unittest
from pathlib import Path
from core.firmware_manager import inspect

class ManifestAuditTests(unittest.TestCase):
    def run_file(self, name, content):
        with tempfile.TemporaryDirectory() as d:
            p = Path(d)/name
            p.write_text(content, encoding='utf-8')
            return inspect(p)
    def test_scatter(self):
        r = self.run_file('MT6765_scatter.txt', 'platform: MT6765\n- partition_index: SYS0\n  partition_name: boot\n  partition_size: 0x1000\n')
        self.assertEqual(r['image_metadata']['manifest']['partitions'][0]['partition_size'],4096)
        self.assertFalse(r['flash_authorized'])
    def test_rawprogram(self):
        r = self.run_file('rawprogram.xml','<data><program label="boot" filename="boot.img"/></data>')
        self.assertEqual(r['image_metadata']['manifest']['count'],1)
    def test_patch(self):
        r = self.run_file('patch.xml','<data><patch filename="DISK"/></data>')
        self.assertEqual(r['image_metadata']['manifest']['kind'],'patch')
    def test_dtd(self):
        r = self.run_file('rawprogram.xml','<!DOCTYPE data><data/>')
        self.assertTrue(any('Manifiesto inválido' in w for w in r['warnings']))
    def test_invalid_xml(self):
        r = self.run_file('rawprogram.xml','<data>')
        self.assertTrue(any('Manifiesto inválido' in w for w in r['warnings']))
    def test_invalid_scatter(self):
        r = self.run_file('scatter.txt','bad')
        self.assertTrue(any('Manifiesto inválido' in w for w in r['warnings']))
