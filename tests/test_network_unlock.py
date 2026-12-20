import tempfile
import unittest
from pathlib import Path
from core.network_unlock import pixel_devices, create_case, advance_case, read_cases

class NetworkUnlockTests(unittest.TestCase):
    def setUp(self):
        self.temp = tempfile.TemporaryDirectory()
        self.addCleanup(self.temp.cleanup)
        self.path = Path(self.temp.name) / "cases.json"
        self.identity = {"model": "Pixel 8", "android": "15"}

    def test_only_authorized_pixel_identity(self):
        report = {"android": {"devices": [
            {"transport": "adb", "state": "device", "serial": "secret", "info": {"manufacturer": "Google", "model": "Pixel 8", "android": "15", "flash_locked": "0"}},
            {"transport": "adb", "state": "unauthorized", "info": {"manufacturer": "Google", "model": "Pixel 9"}},
            {"transport": "adb", "state": "device", "info": {"manufacturer": "Samsung", "model": "Galaxy"}},
            {"transport": "fastboot", "state": "fastboot", "info": {"manufacturer": "Google", "model": "Pixel 7"}},
        ]}}
        self.assertEqual(pixel_devices(report), [{"model": "Pixel 8", "android": "15", "lock_status": "indeterminado"}])

    def test_requires_authorization_and_carrier(self):
        with self.assertRaises(ValueError):
            create_case(self.path, self.identity, "Carrier")
        with self.assertRaises(ValueError):
            create_case(self.path, self.identity, "", True)
        self.assertFalse(self.path.exists())

    def test_tracks_manual_workflow(self):
        case = create_case(self.path, self.identity, "Carrier", True)
        for state in ("submitted", "approved", "test_passed"):
            case = advance_case(self.path, case["id"], state)
        self.assertEqual(read_cases(self.path)[0]["state"], "test_passed")
        self.assertEqual(case["lock_status"], "indeterminado")
        self.assertTrue(all(e["source"] == "technician_reported" for e in case["events"]))

    def test_blocks_invalid_transition(self):
        case = create_case(self.path, self.identity, "Carrier", True)
        with self.assertRaises(ValueError):
            advance_case(self.path, case["id"], "test_passed")
        self.assertEqual(read_cases(self.path)[0]["state"], "prepared")

    def test_corrupt_history_is_not_overwritten(self):
        self.path.write_text("invalid")
        with self.assertRaises(ValueError):
            create_case(self.path, self.identity, "Carrier", True)
        self.assertEqual(self.path.read_text(), "invalid")

    def test_no_device_identifier_persisted(self):
        case = create_case(self.path, dict(self.identity, serial="secret", imei="secret"), "Carrier", True)
        self.assertNotIn("secret", self.path.read_text())
        self.assertIn("id", case)

if __name__ == "__main__":
    unittest.main()
