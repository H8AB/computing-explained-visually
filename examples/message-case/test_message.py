import sqlite3
import tempfile
import unittest
from pathlib import Path
from message import MessageService, Recipient


class MessageTests(unittest.TestCase):
    def setUp(self):
        self.tmp = tempfile.TemporaryDirectory()
        self.path = Path(self.tmp.name) / 'server'
        self.service = MessageService(self.path)
        self.receiver = Recipient(Path(self.tmp.name) / 'receiver')

    def tearDown(self):
        self.service.close()
        self.receiver.close()
        self.tmp.cleanup()

    def send(self):
        return self.service.send('alice', 'm1', 'bob', 'Meet at 18:00')

    def test_retry_after_restart_retains_one_message(self):
        self.assertEqual(self.send(), 1)
        self.service.close()
        self.service = MessageService(self.path)
        self.assertEqual(self.send(), 1)
        self.assertEqual(self.service.db.execute('SELECT COUNT(*) FROM outbox').fetchone()[0], 1)

    def test_same_key_changed_payload_rejected(self):
        self.send()
        with self.assertRaises(ValueError):
            self.service.send('alice', 'm1', 'bob', 'Different')
        self.assertEqual(self.service.db.execute('SELECT body FROM messages').fetchone()[0], 'Meet at 18:00')

    def test_lost_ack_is_retried_without_duplicate_copy(self):
        seq = self.send()
        with self.assertRaises(TimeoutError):
            self.service.dispatch(self.receiver, lose_ack=True)
        self.assertEqual(self.service.status(seq), 'stored')
        self.assertEqual(self.receiver.count(), 1)
        self.service.dispatch(self.receiver)
        self.assertEqual(self.receiver.count(), 1)
        self.assertEqual(self.service.status(seq), 'delivered')

    def test_recipient_event_is_needed_for_read(self):
        seq = self.send()
        with self.assertRaises(ValueError):
            self.service.mark_read(seq, 'bob')
        self.service.dispatch(self.receiver)
        with self.assertRaises(ValueError):
            self.service.mark_read(seq, 'mallory')
        self.service.mark_read(seq, 'bob')
        self.assertEqual(self.service.status(seq), 'read')

    def test_outbox_failure_rolls_back_message(self):
        self.service.db.execute("CREATE TRIGGER fail_outbox BEFORE INSERT ON outbox BEGIN SELECT RAISE(ABORT,'simulated failure'); END")
        with self.assertRaises(sqlite3.IntegrityError):
            self.send()
        self.assertEqual(self.service.db.execute('SELECT COUNT(*) FROM messages').fetchone()[0], 0)


if __name__ == '__main__':
    unittest.main()
