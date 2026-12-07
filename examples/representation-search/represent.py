"""Exact text/number demonstrations and a half-open binary-search trace."""
from decimal import Decimal
import unicodedata
import struct


def utf8_records(text):
    return [(f'U+{ord(char):04X}', char.encode('utf-8').hex(' ').upper()) for char in text]


def wrap_integer(value, width=8, signed=False):
    """Explicit fixed-width model: Python integers themselves do not wrap this way."""
    if not isinstance(width, int) or isinstance(width, bool) or width < 1:
        raise ValueError('Width must be a positive integer')
    unsigned = value % (1 << width)
    return unsigned - (1 << width) if signed and unsigned >= (1 << (width-1)) else unsigned


def lower_bound(values, target):
    """First index with value >= target. Precondition: values are sorted ascending."""
    lo, hi = 0, len(values)
    trace = []
    while lo < hi:
        mid = lo + (hi-lo)//2
        trace.append((lo, hi, mid, values[mid]))
        if values[mid] < target:
            lo = mid+1
        else:
            hi = mid
    return lo, trace


def checked_integer(value, width=8, signed=False):
    lower = -(1 << (width-1)) if signed else 0
    upper = (1 << (width-1))-1 if signed else (1 << width)-1
    if not lower <= value <= upper:
        raise OverflowError('Value is outside the selected fixed-width range')
    return value


def float32(value):
    return struct.unpack('!f', struct.pack('!f', value))[0]


def protocol_trace(events):
    """Order-only DFA. AUTH is a trusted abstract event, not authentication code."""
    transitions = {'START': {'HELLO':'CONNECTED'}, 'CONNECTED': {'AUTH':'READY'},
                   'READY': {'DATA':'READY','FIN':'FINISHED'}, 'FINISHED': {'CLOSE':'CLOSED'}}
    states = ['START']
    for event in events:
        states.append(transitions.get(states[-1], {}).get(event, 'ERROR'))
    return states, states[-1] == 'CLOSED'


def main():
    text = 'Aé中👩‍💻'
    print('text:', text, 'code points:', len(text), 'UTF-8 bytes:', len(text.encode('utf-8')))
    print('UTF-8:', utf8_records(text))
    decomposed = 'e\u0301'
    composed = unicodedata.normalize('NFC', decomposed)
    print('NFC:', len(decomposed), 'code points ->', len(composed), 'code point;', utf8_records(composed))
    print('uint8 250 + 10:', wrap_integer(250+10))
    try:
        checked_integer(250+10)
    except OverflowError:
        print('checked uint8 250 + 10: rejected')
    print('Python integer 250 + 10:', 250+10)
    print('binary float:', repr(0.1+0.2), 'equals 0.3:', 0.1+0.2 == 0.3)
    print('decimal strings:', Decimal('0.1')+Decimal('0.2'))
    print('binary32 16777216 + 1:', int(float32(float32(16777216)+1)))
    index, trace = lower_bound([2, 4, 4, 7, 9, 12], 4)
    print('lower_bound [2,4,4,7,9,12], target 4:', index)
    for lo, hi, mid, value in trace:
        print('search lo hi mid value:', lo, hi, mid, value)
    for events in [('HELLO','AUTH','DATA','DATA','FIN','CLOSE'), ('HELLO','DATA','AUTH','FIN','CLOSE')]:
        states, accepted = protocol_trace(events)
        print('protocol:', ' '.join(events), 'states:', states, 'accepted:', accepted)


if __name__ == '__main__':
    main()
