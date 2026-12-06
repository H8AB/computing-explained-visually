"""A complete, deliberately small order-language recognizer (Python 3.9+)."""
from itertools import product

STATES = ('NEW', 'PAID', 'SHIPPED', 'DELIVERED', 'CANCELED', 'ERROR')
ALPHABET = ('pay', 'ship', 'deliver', 'cancel')
START = 'NEW'
ACCEPTING = frozenset(('DELIVERED', 'CANCELED'))

# Every state/symbol pair has exactly one next state. ERROR is absorbing.
TRANSITIONS = {state: {event: 'ERROR' for event in ALPHABET} for state in STATES}
TRANSITIONS['NEW'].update(pay='PAID', cancel='CANCELED')
TRANSITIONS['PAID'].update(ship='SHIPPED', cancel='CANCELED')
TRANSITIONS['SHIPPED']['deliver'] = 'DELIVERED'


def transition(state, event):
    """Unknown tokens are input errors; known but misplaced tokens enter ERROR."""
    if not isinstance(state, str) or state not in TRANSITIONS:
        raise ValueError('Unknown state')
    if not isinstance(event, str) or event not in ALPHABET:
        raise ValueError('Unknown event: expected pay, ship, deliver or cancel')
    return TRANSITIONS[state][event]


def simulate(events):
    """Return (final state, accepted, complete immutable transition trace)."""
    if isinstance(events, (str, bytes)):
        raise ValueError('Expected a sequence of event tokens, not one text string')
    state = START
    trace = []
    for event in events:
        next_state = transition(state, event)
        trace.append((state, event, next_state))
        state = next_state
    return state, state in ACCEPTING, tuple(trace)


def bounded_check(max_length=5):
    """Compare every string up to a bound with an independent finite-language oracle."""
    if type(max_length) is not int or max_length < 0:
        raise ValueError('Expected a nonnegative integer bound')
    language = {('cancel',), ('pay', 'cancel'), ('pay', 'ship', 'deliver')}
    checked = accepted = 0
    for length in range(max_length + 1):
        for word in product(ALPHABET, repeat=length):
            result = simulate(word)[1]
            if result != (word in language):
                raise AssertionError('Recognizer disagrees with declared language: ' + repr(word))
            checked += 1
            accepted += int(result)
    return checked, accepted


def main():
    print('Q = ' + ', '.join(STATES))
    print('Alphabet = ' + ', '.join(ALPHABET))
    print('Start = NEW; accepting = DELIVERED, CANCELED')
    for word in [(), ('pay',), ('pay', 'ship', 'deliver'), ('pay', 'cancel'),
                 ('cancel',), ('ship', 'pay'), ('pay', 'pay')]:
        final, accepted, trace = simulate(word)
        print('\nInput: ' + (' '.join(word) if word else '<empty>'))
        for before, event, after in trace:
            print('  {} --{}--> {}'.format(before, event, after))
        print('Final: {}; accepted: {}'.format(final, str(accepted).lower()))
    try:
        simulate(('refund',))
    except ValueError as error:
        print('\nInput error: ' + str(error))
    checked, accepted = bounded_check()
    print('\nBounded check: {} words of lengths 0..5; {} accepted'.format(checked, accepted))
    print('This enumeration is bounded evidence, not a proof for arbitrary lengths.')


if __name__ == '__main__':
    main()
