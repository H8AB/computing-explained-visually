"""Persistent teaching outbox and recipient deduplication. No network or crypto."""
import sqlite3
from pathlib import Path
from tempfile import TemporaryDirectory


class MessageService:
    def __init__(self, path):
        self.db = sqlite3.connect(str(path))
        self.db.executescript('''
          CREATE TABLE IF NOT EXISTS messages(
            seq INTEGER PRIMARY KEY AUTOINCREMENT, sender TEXT, op TEXT,
            recipient TEXT, body TEXT, read INTEGER DEFAULT 0,
            UNIQUE(sender,op));
          CREATE TABLE IF NOT EXISTS outbox(seq INTEGER PRIMARY KEY, delivered INTEGER DEFAULT 0);
        ''')

    def send(self, sender, op, recipient, body):
        if not all(isinstance(x, str) and x.strip() for x in (sender, op, recipient, body)):
            raise ValueError('nonempty strings required')
        with self.db:
            self.db.execute('BEGIN IMMEDIATE')
            row = self.db.execute('SELECT seq,recipient,body FROM messages WHERE sender=? AND op=?',
                                  (sender, op)).fetchone()
            if row:
                if row[1:] != (recipient, body):
                    raise ValueError('operation id bound to another payload')
                return row[0]
            cursor = self.db.execute('INSERT INTO messages(sender,op,recipient,body) VALUES(?,?,?,?)',
                                     (sender, op, recipient, body))
            seq = cursor.lastrowid
            self.db.execute('INSERT INTO outbox(seq) VALUES(?)', (seq,))
            return seq

    def dispatch(self, receiver, lose_ack=False):
        rows = self.db.execute('''SELECT m.seq,m.sender,m.op,m.recipient,m.body
          FROM messages m JOIN outbox o ON m.seq=o.seq WHERE o.delivered=0 ORDER BY m.seq''').fetchall()
        for row in rows:
            receiver.accept(row)
            if lose_ack:
                raise TimeoutError('recipient committed; acknowledgement lost')
            with self.db:
                self.db.execute('UPDATE outbox SET delivered=1 WHERE seq=?', (row[0],))

    def mark_read(self, seq, recipient):
        # Identity is a trusted test input, not an implemented login system.
        with self.db:
            row = self.db.execute('''SELECT m.recipient,o.delivered FROM messages m
              JOIN outbox o ON m.seq=o.seq WHERE m.seq=?''', (seq,)).fetchone()
            if row != (recipient, 1):
                raise ValueError('wrong recipient or no delivery acknowledgement')
            self.db.execute('UPDATE messages SET read=1 WHERE seq=?', (seq,))

    def status(self, seq):
        row = self.db.execute('''SELECT m.read,o.delivered FROM messages m
          JOIN outbox o ON m.seq=o.seq WHERE m.seq=?''', (seq,)).fetchone()
        if row is None:
            raise KeyError(seq)
        return 'read' if row[0] else 'delivered' if row[1] else 'stored'

    def close(self):
        self.db.close()


class Recipient:
    def __init__(self, path):
        self.db = sqlite3.connect(str(path))
        self.db.execute('''CREATE TABLE IF NOT EXISTS inbox(
          sender TEXT,op TEXT,recipient TEXT,body TEXT,PRIMARY KEY(sender,op,recipient))''')

    def accept(self, message):
        _, sender, op, recipient, body = message
        with self.db:
            self.db.execute('INSERT OR IGNORE INTO inbox VALUES(?,?,?,?)',
                            (sender, op, recipient, body))

    def count(self):
        return self.db.execute('SELECT COUNT(*) FROM inbox').fetchone()[0]

    def close(self):
        self.db.close()


def demo():
    with TemporaryDirectory() as folder:
        service = MessageService(Path(folder) / 'server.sqlite')
        recipient = Recipient(Path(folder) / 'recipient.sqlite')
        seq = service.send('alice', 'm1', 'bob', 'Meet at 18:00')
        print('Accepted: sequence %d; status %s' % (seq, service.status(seq)))
        print('Same-key retry: sequence %d' % service.send('alice', 'm1', 'bob', 'Meet at 18:00'))
        try:
            service.dispatch(recipient, lose_ack=True)
        except TimeoutError:
            print('Delivery attempt 1: acknowledgement lost; server status stored')
        service.dispatch(recipient)
        print('Delivery attempt 2: recipient copies %d; status %s' % (recipient.count(), service.status(seq)))
        service.mark_read(seq, 'bob')
        print('Recipient event: status %s' % service.status(seq))
        print('Synthetic SLO: 9992/10000 = 99.92%; bad budget 10; remaining 2')
        recipient.close()
        service.close()


if __name__ == '__main__':
    demo()
