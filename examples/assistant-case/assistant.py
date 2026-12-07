"""Offline quoted retrieval and operator-confirmed ticket mutation; no LLM/API."""
import sqlite3
from pathlib import Path
from tempfile import TemporaryDirectory


class Assistant:
    def __init__(self, path):
        self.db = sqlite3.connect(str(path))
        self.db.executescript('''
          CREATE TABLE IF NOT EXISTS docs(id TEXT PRIMARY KEY,version INTEGER,audience TEXT,body TEXT,deleted INTEGER DEFAULT 0);
          CREATE TABLE IF NOT EXISTS tickets(id TEXT PRIMARY KEY,state TEXT,version INTEGER);
          CREATE TABLE IF NOT EXISTS operations(op TEXT PRIMARY KEY,actor TEXT,ticket TEXT,expected INTEGER,action TEXT,result INTEGER);
          INSERT OR IGNORE INTO docs VALUES('policy',1,'public','Returns within 7 days.',0);
          INSERT OR IGNORE INTO docs VALUES('internal',1,'staff','Internal supplier code: S-17.',0);
          INSERT OR IGNORE INTO tickets VALUES('t1','open',4);
        ''')
        self.cache = {}
        self.cache_hits = 0

    def update(self, doc, body):
        with self.db:
            self.db.execute('UPDATE docs SET body=?,version=version+1 WHERE id=?', (body, doc))

    def delete(self, doc):
        with self.db:
            self.db.execute('UPDATE docs SET deleted=1,version=version+1 WHERE id=?', (doc,))
        self.cache = {key: value for key, value in self.cache.items() if key[1] != doc}

    @staticmethod
    def allowed(role, audience):
        return role in ('public', 'staff') and (audience == 'public' or role == 'staff')

    def answer(self, query, role='public', before_return=None):
        # Literal token overlap illustrates retrieval only. It is not an embedding,
        # language model, semantic entailment check or calibrated confidence score.
        words = set(query.lower().replace('?', '').split())
        candidates = []
        for doc, version, audience, body, deleted in self.db.execute('SELECT * FROM docs'):
            if deleted or not self.allowed(role, audience):
                continue
            score = len(words & set(body.lower().replace('.', '').split()))
            if score:
                candidates.append((score, doc, version, audience, body))
        if not candidates:
            return 'No supported answer.'
        _, doc, version, audience, body = sorted(candidates, key=lambda row: (-row[0], row[1]))[0]
        if before_return:
            before_return()
        live = self.db.execute('SELECT version,audience,body,deleted FROM docs WHERE id=?', (doc,)).fetchone()
        if live is None or live[0] != version or live[3] or not self.allowed(role, live[1]):
            return 'No supported answer.'
        key = (role, doc, version)
        if key in self.cache:
            self.cache_hits += 1
            return self.cache[key]
        self.cache[key] = '%s [%s-v%d]' % (body, doc, version)
        return self.cache[key]

    def close_ticket(self, actor, ticket, expected_version, op, confirmed=False):
        # The operator identity and confirmation are trusted test inputs. A real
        # server must authenticate them and bind consent to this exact operation.
        if actor != 'reviewer' or confirmed is not True or ticket != 't1':
            raise PermissionError('specific operator confirmation required')
        if type(expected_version) is not int or not isinstance(op, str) or not op:
            raise ValueError('invalid operation')
        with self.db:
            self.db.execute('BEGIN IMMEDIATE')
            old = self.db.execute('SELECT actor,ticket,expected,action,result FROM operations WHERE op=?', (op,)).fetchone()
            payload = (actor, ticket, expected_version, 'close')
            if old:
                if old[:4] != payload:
                    raise ValueError('operation id payload changed')
                return old[4]
            if self.db.execute('UPDATE tickets SET state=?,version=version+1 WHERE id=? AND version=? AND state=?',
                               ('closed', ticket, expected_version, 'open')).rowcount != 1:
                raise ValueError('stale version or ticket not open')
            result = expected_version + 1
            self.db.execute('INSERT INTO operations VALUES(?,?,?,?,?,?)', (op,) + payload + (result,))
            return result

    def close(self):
        self.db.close()


def demo():
    with TemporaryDirectory() as folder:
        assistant = Assistant(Path(folder) / 'assistant')
        print('Initial answer: ' + assistant.answer('returns'))
        assistant.update('policy', 'Returns within 14 days.')
        print('After source update: ' + assistant.answer('returns'))
        print('Public query for internal supplier: ' + assistant.answer('supplier'))
        print('Unknown query: ' + assistant.answer('weather'))
        assistant.delete('policy')
        print('After source deletion: ' + assistant.answer('returns'))
        try:
            assistant.close_ticket('reviewer', 't1', 4, 'r1')
        except PermissionError:
            print('Unconfirmed tool write: denied')
        print('Confirmed r1: ticket t1 version %d' % assistant.close_ticket('reviewer', 't1', 4, 'r1', True))
        print('Retry r1: ticket t1 version %d' % assistant.close_ticket('reviewer', 't1', 4, 'r1', True))
        try:
            assistant.close_ticket('reviewer', 't1', 4, 'r2', True)
        except ValueError:
            print('New write using stale version 4: rejected')
        assistant.close()


if __name__ == '__main__':
    demo()
