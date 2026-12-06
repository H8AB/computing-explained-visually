import unittest

from world import ACCEPTING, ALPHABET, STATES, TRANSITIONS, bounded_check, simulate, transition


class WorldTests(unittest.TestCase):
    def test_total_deterministic_table(self):
        self.assertEqual(set(TRANSITIONS), set(STATES))
        for state in STATES:
            self.assertEqual(set(TRANSITIONS[state]), set(ALPHABET))
            for event in ALPHABET:
                self.assertIn(transition(state, event), STATES)

    def test_complete_success_trace(self):
        self.assertEqual(simulate(('pay', 'ship', 'deliver')), (
            'DELIVERED', True,
            (('NEW', 'pay', 'PAID'), ('PAID', 'ship', 'SHIPPED'),
             ('SHIPPED', 'deliver', 'DELIVERED'))))

    def test_acceptance_is_only_at_end(self):
        self.assertFalse(simulate(())[1])
        self.assertFalse(simulate(('pay',))[1])
        self.assertFalse(simulate(('pay', 'ship'))[1])
        self.assertTrue(simulate(('cancel',))[1])
        self.assertTrue(simulate(('pay', 'cancel'))[1])
        self.assertFalse(simulate(('cancel', 'pay'))[1])

    def test_sink_and_repeated_pay(self):
        self.assertEqual(simulate(('ship', 'pay'))[0], 'ERROR')
        self.assertEqual(simulate(('pay', 'pay'))[0], 'ERROR')
        for event in ALPHABET:
            self.assertEqual(transition('ERROR', event), 'ERROR')
            for state in ACCEPTING:
                self.assertEqual(transition(state, event), 'ERROR')

    def test_input_errors(self):
        for events in [('refund',), (None,), ([],), 'pay', b'pay']:
            with self.subTest(events=events), self.assertRaises(ValueError):
                simulate(events)
        with self.assertRaises(ValueError):
            transition('MISSING', 'pay')

    def test_bounded_language_agreement(self):
        self.assertEqual(bounded_check(5), (1365, 3))
        for bound in [-1, True, 1.5]:
            with self.assertRaises(ValueError):
                bounded_check(bound)


if __name__ == '__main__':
    unittest.main()
