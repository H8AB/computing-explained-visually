import json
from pathlib import Path
import tempfile
import unittest
import subprocess
import sys

from service import App, build_package, request, running, verify_package


class DeliveryTests(unittest.TestCase):
    def test_real_http_release_selection_and_rollback(self):
        app = App()
        with running(app) as address:
            self.assertEqual(address[0], "127.0.0.1")
            self.assertGreater(address[1], 0)
            for version, label in (("v1", "Shipped"), ("v2", "With carrier"), ("v1", "Shipped")):
                app.select_release(version)
                code, health = request(address, "/health")
                self.assertEqual((code, health), (200, {"ok": True, "release": version}))
                code, order = request(address, "/orders/O15")
                self.assertEqual((code, order["release"], order["status"], order["label"]), (200, version, "shipped", label))
                self.assertEqual(order["updated_at"], "2026-12-01T10:00:00Z")

    def test_logs_never_copy_request_material(self):
        app = App()
        with running(app) as address:
            request(address, "/orders/O15?email=ana@example.invalid&token=MOCK-TOKEN", {"Authorization": "Bearer MOCK-TOKEN"})
            code, result = request(address, "/unknown/ana@example.invalid")
        self.assertEqual((code, result["error"]), (404, "not_found"))
        logs = json.dumps(app.logs)
        for forbidden in ("ana@", "MOCK-TOKEN", "Authorization", "127.0.0.1", "?email"):
            self.assertNotIn(forbidden, logs)
        self.assertEqual(app.logs[-1]["route"], "<unmatched>")
        self.assertEqual(set(app.logs[0]), {"method", "route", "status", "release"})

    def test_unknown_release_rejected_without_state_change(self):
        app = App("v2")
        with self.assertRaisesRegex(ValueError, "unknown release"):
            app.select_release("latest")
        self.assertEqual(app.release, "v2")

    def test_package_hashes_detect_change_and_refuse_overwrite(self):
        with tempfile.TemporaryDirectory() as temporary:
            target = Path(temporary) / "bundle"
            build_package(target)
            self.assertTrue(verify_package(target))
            original = (target / "service.py").read_bytes()
            with self.assertRaises(FileExistsError):
                build_package(target)
            self.assertEqual((target / "service.py").read_bytes(), original)
            (target / "releases.json").write_text("{}", encoding="utf-8")
            with self.assertRaisesRegex(ValueError, "digest mismatch"):
                verify_package(target)

    def test_manifest_does_not_accept_arbitrary_file_names(self):
        with tempfile.TemporaryDirectory() as temporary:
            target = build_package(Path(temporary) / "bundle")
            manifest = {"format": 1, "sha256": {"../outside": "0" * 64}}
            (target / "manifest.json").write_text(json.dumps(manifest), encoding="utf-8")
            with self.assertRaisesRegex(ValueError, "unexpected package"):
                verify_package(target)

    def test_packaged_service_runs_from_a_fresh_location(self):
        expected = (Path(__file__).resolve().parent / "expected-output.txt").read_text(encoding="utf-8")
        with tempfile.TemporaryDirectory() as temporary:
            bundle = build_package(Path(temporary) / "bundle")
            result = subprocess.run([sys.executable, str(bundle / "service.py")], cwd=temporary,
                                    check=True, capture_output=True, text=True, timeout=10)
            self.assertEqual(result.stdout, expected)
            self.assertEqual(result.stderr, "")


if __name__ == "__main__":
    unittest.main()
