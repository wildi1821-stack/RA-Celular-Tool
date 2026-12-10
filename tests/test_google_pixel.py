import unittest
from platforms.google.compatibility import assess
from platforms.google.diagnostics import summarize

class GooglePixelTests(unittest.TestCase):
    def test_reported_versions(self):
        for version in ('14', '15'):
            self.assertTrue(assess('Google', 'Pixel 8', version)['version_reportada'])
    def test_other_devices(self):
        self.assertFalse(assess('Samsung', 'Galaxy', '14')['version_reportada'])
        self.assertFalse(assess('Google', 'Pixel 5', '13')['version_reportada'])
    def test_no_verified_unlock(self):
        self.assertFalse(summarize({})['compatibilidad_unlock_verificada'])
