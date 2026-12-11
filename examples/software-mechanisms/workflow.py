"""Explicit local file and billing contracts used in articles109–112."""
import copy
import csv
import io
import os
from pathlib import Path
import re
import tempfile

MAX_CENTS = 99999999999


def aliases():
    a = [[10], [20]]
    b = a
    c = a.copy()
    d = copy.deepcopy(a)
    a[0].append(11)
    b = [99]
    return {'a': a, 'b': b, 'c': c, 'd': d}


def pure_total(prices, fee):
    return sum(prices) + fee


def mutated_total(prices, fee):
    prices.append(fee)
    return sum(prices)


def shipping(subtotal):
    if type(subtotal) is not int or subtotal < 0:
        raise ValueError('Nonnegative integer cents required; booleans excluded')
    if subtotal == 0:
        return 0
    return subtotal + 500 if subtotal < 5000 else subtotal


def csv_total(text):
    parser = csv.DictReader(io.StringIO(text, newline=''))
    if parser.fieldnames != ['id', 'amount_cents']:
        raise ValueError('Expected exact id,amount_cents columns')
    seen, total = set(), 0
    for row in parser:
        if set(row) != {'id', 'amount_cents'} or None in row.values():
            raise ValueError('Malformed row')
        key, amount = row['id'], row['amount_cents']
        if not key.strip() or key in seen:
            raise ValueError('A nonempty unique ID is required')
        if not re.fullmatch(r'[0-9]+', amount):
            raise ValueError('Amount must use ASCII integer digits')
        normalized = amount.lstrip('0') or '0'
        if len(normalized) > len(str(MAX_CENTS)):
            raise ValueError('Selected amount limit exceeded')
        number = int(normalized)
        if number > MAX_CENTS or total + number > MAX_CENTS:
            raise ValueError('Selected amount/total limit exceeded')
        seen.add(key)
        total += number
    return total


def publish_text(target, text, before_replace=None):
    """Single-writer atomic namespace replacement, without a durability claim."""
    target = Path(target)
    fd, candidate = tempfile.mkstemp(prefix='.course-', dir=target.parent)
    try:
        with os.fdopen(fd, 'w', encoding='utf-8', newline='') as output:
            output.write(text)
        if before_replace is not None:
            before_replace()
        os.replace(candidate, target)
    finally:
        try:
            os.unlink(candidate)
        except FileNotFoundError:
            pass


def publish_bill(source, target, before_replace=None):
    source, target = Path(source), Path(target)
    if (source.resolve() == target.resolve()
            or (target.exists() and os.path.samefile(source, target))):
        raise ValueError('Input must not be the output')
    with source.open(encoding='utf-8', newline='') as input_file:
        text = input_file.read()
    total = csv_total(text)
    publish_text(target, f'total_cents={total}\n', before_replace)
    return total
