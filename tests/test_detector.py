import unittest
from core.detector import classify
class DetectorTests(unittest.TestCase):
    def test_mtk(self): self.assertEqual(classify(r'USB\VID_0E8D&PID_0003')['mode_hint'],'Posible BROM')
    def test_qcom(self): self.assertEqual(classify(r'USB\VID_05C6&PID_9008')['mode_hint'],'Posible EDL 9008')
    def test_unknown(self): self.assertEqual(classify(r'USB\VID_1234&PID_5678')['vendor_hint'],'Desconocido')
    def test_non_usb(self): self.assertIsNone(classify('PCI'))
    def test_samsung(self): self.assertEqual(classify(r'USB\VID_04E8&PID_1234')['vendor_hint'],'Samsung')
