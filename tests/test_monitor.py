import unittest
from core.monitor import Monitor
class MonitorTests(unittest.TestCase):
    def setUp(self): self.m=Monitor()
    def test_initial(self): self.assertEqual(self.m.update({'a':{}})[0]['event'],'initial')
    def test_connect(self):
        self.m.update({}); self.assertEqual(self.m.update({'a':{}})[0]['event'],'connected')
    def test_disconnect(self):
        self.m.update({'a':{}}); self.assertEqual(self.m.update({})[0]['event'],'disconnected')
    def test_change(self):
        self.m.update({'a':{'port':'COM1'}}); self.assertEqual(self.m.update({'a':{'port':'COM2'}})[0]['event'],'changed')
    def test_same(self):
        self.m.update({'a':{}}); self.assertEqual(self.m.update({'a':{}}),[])
    def test_copy(self):
        d={'a':{'port':'COM1'}}; self.m.update(d); d['a']['port']='COM2'; self.assertEqual(self.m.update(d)[0]['previous']['port'],'COM1')
