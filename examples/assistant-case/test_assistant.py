import tempfile
import unittest
from pathlib import Path
from assistant import Assistant


class AssistantTests(unittest.TestCase):
    def setUp(self):
        self.tmp = tempfile.TemporaryDirectory()
        self.path = Path(self.tmp.name) / 'assistant'
        self.assistant = Assistant(self.path)

    def tearDown(self):
        self.assistant.close()
        self.tmp.cleanup()

    def test_permissions_before_scoring(self):
        self.assertEqual(self.assistant.answer('supplier'), 'No supported answer.')
        self.assertIn('S-17', self.assistant.answer('supplier', 'staff'))
        self.assertEqual(self.assistant.answer('returns', 'unknown'), 'No supported answer.')

    def test_updated_version_changes_answer(self):
        self.assertIn('7 days. [policy-v1]', self.assistant.answer('returns'))
        self.assistant.update('policy', 'Returns within 14 days.')
        self.assertEqual(self.assistant.answer('returns'), 'Returns within 14 days. [policy-v2]')

    def test_quote_cache_reuse_never_skips_live_permission_check(self):
        first = self.assistant.answer('returns')
        self.assertEqual(self.assistant.answer('returns'), first)
        self.assertEqual(self.assistant.cache_hits, 1)
        self.assistant.update('policy', 'Returns within 14 days.')
        self.assertEqual(self.assistant.answer('returns'), 'Returns within 14 days. [policy-v2]')
        self.assertEqual(self.assistant.cache_hits, 1)
        with self.assistant.db:
            self.assistant.db.execute("UPDATE docs SET audience='staff' WHERE id='policy'")
        self.assertEqual(self.assistant.answer('returns'), 'No supported answer.')
        self.assertEqual(self.assistant.cache_hits, 1)

    def test_delete_rechecked_before_return(self):
        result = self.assistant.answer('returns', before_return=lambda: self.assistant.delete('policy'))
        self.assertEqual(result, 'No supported answer.')
        self.assertFalse(self.assistant.cache)

    def test_revoked_audience_rechecked(self):
        def revoke():
            with self.assistant.db:
                self.assistant.db.execute("UPDATE docs SET audience='staff' WHERE id='policy'")
        self.assertEqual(self.assistant.answer('returns', before_return=revoke), 'No supported answer.')

    def test_unknown_and_unconfirmed_are_rejected(self):
        self.assertEqual(self.assistant.answer('weather'), 'No supported answer.')
        for actor, confirmed in [('reviewer', False), ('document', True)]:
            with self.assertRaises(PermissionError):
                self.assistant.close_ticket(actor, 't1', 4, 'r1', confirmed)
        self.assertEqual(self.assistant.db.execute('SELECT version FROM tickets').fetchone()[0], 4)

    def test_confirmation_requires_boolean_true(self):
        for flag in ['false', 'yes', 1, [True], False, None]:
            with self.assertRaises(PermissionError):
                self.assistant.close_ticket('reviewer', 't1', 4, 'r1', flag)
        self.assertEqual(self.assistant.db.execute('SELECT version FROM tickets').fetchone()[0], 4)

    def test_approved_write_replay_persists_and_stale_write_fails(self):
        self.assertEqual(self.assistant.close_ticket('reviewer', 't1', 4, 'r1', True), 5)
        self.assistant.close()
        self.assistant = Assistant(self.path)
        self.assertEqual(self.assistant.close_ticket('reviewer', 't1', 4, 'r1', True), 5)
        with self.assertRaises(ValueError):
            self.assistant.close_ticket('reviewer', 't1', 4, 'r2', True)
        with self.assertRaises(ValueError):
            self.assistant.close_ticket('reviewer', 't1', 5, 'r1', True)
        self.assertEqual(self.assistant.db.execute('SELECT COUNT(*) FROM operations').fetchone()[0], 1)


if __name__ == '__main__':
    unittest.main()
