import unittest
from core.mtp_detector import parse
from core.processor_detector import identify
class PortableTests(unittest.TestCase):
    def test_empty(self): self.assertEqual(parse(''),[])
    def test_single(self): self.assertEqual(parse('{"InstanceId":"abc","FriendlyName":"MTP Device"}')[0]['transport_hint'],'MTP possible')
    def test_wpd(self): self.assertIn('not confirmed',parse('[{"InstanceId":"abc"}]')[0]['transport_hint'])
    def test_soc(self): self.assertEqual(identify({'soc':'mt6765'})['family'],'MediaTek')
    def test_unknown(self): self.assertIsNone(identify({'soc':'unknown'})['family'])
    def test_conflict(self): self.assertEqual(identify({'soc':'MT6765','platform':'SM8550'})['status'],'conflict')
