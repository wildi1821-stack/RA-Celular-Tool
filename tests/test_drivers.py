import unittest,json,tempfile
from pathlib import Path
from unittest.mock import patch
from core import driver_manager as d
class Drivers(unittest.TestCase):
    def test_vendor(self): self.assertEqual(d.parse(json.dumps({'id':'USB\\VID_0E8D'}))[0]['vendor_hint'],'MediaTek')
    def test_missing(self): self.assertEqual(d.parse('[{"id":"x","code":28}]')[0]['diagnosis'],'driver_missing')
    def test_signed(self): self.assertEqual(d.parse('[{"id":"x","signed":true}]')[0]['signature_status'],'reported_signed')
    def test_unknown(self): self.assertEqual(d.parse('[{"id":"x"}]')[0]['signature_status'],'unknown')
    def test_empty(self): self.assertEqual(d.parse(''),[])
    def test_error(self):
        with patch.object(d.subprocess,'run',side_effect=OSError('missing')): self.assertEqual(d.scan()['error'],'missing')
    def test_plan(self):
        with tempfile.TemporaryDirectory() as t:
            p=Path(t)/'test.inf'; p.touch(); self.assertFalse(d.package_plan(p)['executed'])
    def test_invalid(self):
        with tempfile.TemporaryDirectory() as t:
            p=Path(t)/'test.exe'; p.touch()
            with self.assertRaises(ValueError): d.package_plan(p)
