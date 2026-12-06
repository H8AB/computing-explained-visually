import copy
import json
from pathlib import Path
import tempfile
import unittest

from check import ORDERS, PRINCIPALS, allowed, backup, digest, perform, restore, review_dependencies, safe_log


class SecurityFixtureTests(unittest.TestCase):
    def test_owner_read_returns_only_needed_fields(self):
        self.assertEqual(perform(PRINCIPALS["C1"], "read", "O15"), {"order_id": "O15", "status": "shipped"})

    def test_wrong_owner_role_and_export_are_denied(self):
        for principal, action in ((PRINCIPALS["C2"], "read"), (PRINCIPALS["A1"], "read"), (PRINCIPALS["C1"], "export")):
            with self.subTest(principal=principal, action=action):
                self.assertFalse(allowed(principal, action, "O15"))
                with self.assertRaisesRegex(PermissionError, "^forbidden$"):
                    perform(principal, action, "O15")
        wrong_role = dict(PRINCIPALS["C1"], role="analyst")
        self.assertFalse(allowed(wrong_role, "read", "O15"))

    def test_unknown_resource_is_not_an_existence_oracle(self):
        with self.assertRaisesRegex(PermissionError, "^forbidden$"):
            perform(PRINCIPALS["C2"], "read", "UNKNOWN")

    def test_redaction_removes_both_mock_values(self):
        email, token = ORDERS["O15"]["email"], ORDERS["O15"]["token"]
        record = safe_log(PRINCIPALS["C1"], "read", "O15", "allow", email, token)
        serialized = json.dumps(record)
        self.assertNotIn(email, serialized)
        self.assertNotIn(token, serialized)
        self.assertEqual(record["email"], "[REDACTED]")
        self.assertEqual(set(record), {"actor", "action", "resource", "outcome", "email", "token"})

    def test_restore_bytes_meaning_and_no_overwrite(self):
        with tempfile.TemporaryDirectory() as temporary:
            folder = Path(temporary)
            original = json.dumps(ORDERS, sort_keys=True).encode("utf-8")
            trusted = digest(original)
            source, saved, target = folder / "source", folder / "backup", folder / "restored"
            source.write_bytes(original)
            self.assertEqual(backup(source, saved), trusted)
            source.write_bytes(b"damaged")
            restored = restore(saved, target, trusted)
            self.assertEqual(restored, ORDERS)
            self.assertEqual(target.read_bytes(), original)
            self.assertEqual(source.read_bytes(), b"damaged")
            with self.assertRaises(FileExistsError):
                restore(saved, target, trusted)
            with self.assertRaises(FileExistsError):
                backup(source, saved)
            self.assertEqual(saved.read_bytes(), original)

    def test_tamper_fails_before_creating_restore_target(self):
        with tempfile.TemporaryDirectory() as temporary:
            folder = Path(temporary)
            saved, target = folder / "backup", folder / "restored"
            saved.write_bytes(b"{}")
            with self.assertRaisesRegex(ValueError, "^backup integrity mismatch$"):
                restore(saved, target, digest(b'{"expected":true}'))
            self.assertFalse(target.exists())

    def test_dependency_review_is_explicit_not_a_vulnerability_scan(self):
        reviewed = review_dependencies()
        self.assertEqual(len(reviewed), 4)
        manifest = {"format": 1, "third_party": ["fictional-package"], "standard_library": {name: "purpose" for name in reviewed}}
        with self.assertRaisesRegex(ValueError, "dependency list differs"):
            review_dependencies(manifest)
        manifest["third_party"] = []
        manifest["standard_library"]["surprise"] = "unreviewed"
        with self.assertRaises(ValueError):
            review_dependencies(manifest)


if __name__ == "__main__":
    unittest.main()
