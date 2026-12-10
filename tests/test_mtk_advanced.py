import unittest
from platforms.mediatek.advanced import identify, firmware_report, CATALOG
S='platform: MT6765\n- partition_index: SYS0\n  partition_name: boot\n  partition_size: 0x1000\n'
class AdvancedTests(unittest.TestCase):
    def test_catalog(self): self.assertGreater(len(CATALOG),30)
    def test_match(self): self.assertEqual(identify({'soc':'mt6765'})['codes'],['MT6765'])
    def test_unknown(self): self.assertEqual(identify({'soc':'unknown'})['status'],'unknown')
    def test_ambiguous(self): self.assertEqual(identify({'soc':'MT6765','platform':'MT6789'})['status'],'ambiguous')
    def test_firmware_match(self): self.assertEqual(firmware_report(S,{'soc':'MT6765'})['platform_comparison'],'reported_code_match')
    def test_firmware_mismatch(self): self.assertEqual(firmware_report(S,{'soc':'MT6789'})['platform_comparison'],'reported_code_mismatch')
    def test_no_authorization(self): self.assertFalse(firmware_report(S,{'soc':'MT6765'})['flash_authorized'])
    def test_duplicate(self): self.assertTrue(firmware_report(S+S,{})['warnings'])
