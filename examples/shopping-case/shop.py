"""Two separately committed SQLite ledgers; no payment API or real money."""
import sqlite3
from decimal import Decimal
from pathlib import Path
from tempfile import TemporaryDirectory


def minor(value):
    if type(value) is not int or value <= 0:
        raise ValueError('positive integer minor units required')
    return value


class Provider:
    def __init__(self, path):
        self.db = sqlite3.connect(str(path))
        self.db.execute('''CREATE TABLE IF NOT EXISTS ledger(
          op TEXT PRIMARY KEY,kind TEXT,order_id TEXT,amount INTEGER)''')

    def record(self, op, kind, order, amount):
        minor(amount)
        with self.db:
            self.db.execute('BEGIN IMMEDIATE')
            row = self.db.execute('SELECT kind,order_id,amount FROM ledger WHERE op=?', (op,)).fetchone()
            if row:
                if row != (kind, order, amount):
                    raise ValueError('operation id payload changed')
                return False
            if kind not in ('pay', 'refund'):
                raise ValueError('invalid kind')
            paid, refunded = self.totals(order)
            if kind == 'pay' and paid:
                raise ValueError('order already paid')
            if kind == 'refund' and amount + refunded > paid:
                raise ValueError('refund exceeds received payment')
            self.db.execute('INSERT INTO ledger VALUES(?,?,?,?)', (op, kind, order, amount))
            return True

    def totals(self, order):
        rows = self.db.execute('SELECT kind,SUM(amount) FROM ledger WHERE order_id=? GROUP BY kind', (order,)).fetchall()
        values = dict(rows)
        return values.get('pay', 0), values.get('refund', 0)

    def close(self):
        self.db.close()


class Shop:
    def __init__(self, path, provider):
        self.provider = provider
        self.db = sqlite3.connect(str(path))
        self.db.executescript('''
          CREATE TABLE IF NOT EXISTS stock(id INTEGER PRIMARY KEY,qty INTEGER CHECK(qty>=0));
          INSERT OR IGNORE INTO stock VALUES(1,1);
          CREATE TABLE IF NOT EXISTS orders(id TEXT PRIMARY KEY,price INTEGER,state TEXT);
        ''')

    def reserve(self, order, price=2000):
        minor(price)
        with self.db:
            self.db.execute('BEGIN IMMEDIATE')
            old = self.db.execute('SELECT price FROM orders WHERE id=?', (order,)).fetchone()
            if old:
                if old[0] != price:
                    raise ValueError('order id payload changed')
                return False
            if self.db.execute('UPDATE stock SET qty=qty-1 WHERE id=1 AND qty>=1').rowcount != 1:
                raise ValueError('out of stock')
            self.db.execute('INSERT INTO orders VALUES(?,?,?)', (order, price, 'reserved'))
            return True

    def pay(self, order, op, lose_response=False):
        row = self.db.execute('SELECT price FROM orders WHERE id=?', (order,)).fetchone()
        if row is None:
            raise ValueError('no order')
        self.provider.record(op, 'pay', order, row[0])
        if lose_response:
            raise TimeoutError('payment committed; response lost')
        self.reconcile(order)

    def reconcile(self, order):
        paid, refunded = self.provider.totals(order)
        row = self.db.execute('SELECT price FROM orders WHERE id=?', (order,)).fetchone()
        if row is None:
            raise ValueError('no order')
        if paid == row[0]:
            with self.db:
                self.db.execute('UPDATE orders SET state=? WHERE id=?', ('paid', order))
        return paid, refunded

    def refund(self, order, op, amount, confirmed=False):
        minor(amount)
        # Confirmation is a trusted test input from an operator, not from model text.
        if confirmed is not True:
            raise PermissionError('specific operator confirmation required')
        prior = self.provider.db.execute('SELECT kind,order_id,amount FROM ledger WHERE op=?', (op,)).fetchone()
        if prior:
            if prior != ('refund', order, amount):
                raise ValueError('operation id payload changed')
            return False
        paid, refunded = self.reconcile(order)
        if amount + refunded > 500:
            raise PermissionError('teaching authorization budget exceeded')
        self.provider.record(op, 'refund', order, amount)
        return True

    def close(self):
        self.db.close()


def monthly_cost():
    return Decimal('400') + 10000 * Decimal('.05') + 20 * 5 * Decimal('1')


def demo():
    with TemporaryDirectory() as folder:
        provider = Provider(Path(folder) / 'provider')
        shop = Shop(Path(folder) / 'shop', provider)
        shop.reserve('o1')
        print('Reserve o1: price 2000 minor units; stock 0')
        try:
            shop.reserve('o2')
        except ValueError:
            print('Reserve o2: rejected; stock 0')
        try:
            shop.pay('o1', 'p1', lose_response=True)
        except TimeoutError:
            print('Payment response lost: outcome unknown to client')
        print('Provider query: paid %d; refunded %d' % shop.reconcile('o1'))
        shop.pay('o1', 'p1')
        print('Retry p1: one payment; order paid')
        try:
            shop.refund('o1', 'r-denied', 600, confirmed=True)
        except PermissionError:
            print('Refund 600: denied by 500 authorization budget')
        shop.refund('o1', 'r1', 300, confirmed=True)
        shop.refund('o1', 'r1', 300, confirmed=True)
        paid, refunded = shop.reconcile('o1')
        print('Refund r1 retried: paid %d; refunded %d; net %d' % (paid, refunded, paid - refunded))
        print('Synthetic monthly service cost: %.2f; per completed order %.2f' % (monthly_cost(), monthly_cost()/10000))
        shop.close()
        provider.close()


if __name__ == '__main__':
    demo()
