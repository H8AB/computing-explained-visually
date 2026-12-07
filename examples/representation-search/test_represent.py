import bisect
import itertools
import unicodedata
import unittest
import re
from decimal import Decimal
from represent import checked_integer, float32, lower_bound, protocol_trace, utf8_records, wrap_integer


class RepresentationTests(unittest.TestCase):
    def test_utf8_roundtrip_and_normalization(self):
        self.assertEqual(utf8_records('A中🙂'), [('U+0041','41'),('U+4E2D','E4 B8 AD'),('U+1F642','F0 9F 99 82')])
        self.assertEqual(len('A中🙂'.encode('utf-8')), 8)
        self.assertEqual('A中🙂'.encode('utf-8').decode('utf-8'), 'A中🙂')
        self.assertEqual(len('Aé中👩‍💻'),6)
        self.assertEqual(len('Aé中👩‍💻'.encode('utf-8')),17)
        self.assertNotEqual('é', 'e\u0301')
        self.assertEqual(unicodedata.normalize('NFC', 'e\u0301'), 'é')
        with self.assertRaises(UnicodeDecodeError): b'\xff'.decode('utf-8')

    def test_fixed_width_model_and_python_distinction(self):
        self.assertEqual(wrap_integer(256), 0)
        self.assertEqual(wrap_integer(128, signed=True), -128)
        self.assertEqual(wrap_integer(-129, signed=True), 127)
        for value in range(-512, 513):
            self.assertIn(wrap_integer(value), range(256))
            self.assertIn(wrap_integer(value, signed=True), range(-128, 128))
            self.assertEqual(wrap_integer(value) % 256, value % 256)
        self.assertEqual(255+1, 256)
        self.assertEqual(checked_integer(255),255)
        with self.assertRaises(OverflowError): checked_integer(260)
        with self.assertRaises(OverflowError): checked_integer(128,signed=True)

    def test_decimal_input_and_binary_approximation(self):
        self.assertNotEqual(0.1+0.2, 0.3)
        self.assertEqual(Decimal('0.1')+Decimal('0.2'), Decimal('0.3'))
        self.assertNotEqual(Decimal(0.1), Decimal('0.1'))
        self.assertEqual(float32(float32(16777216)+1),16777216)
        self.assertEqual(float32(16777218),16777218)

    def test_lower_bound_against_library_and_partition(self):
        for size in range(7):
            for values in itertools.combinations_with_replacement(range(3), size):
                for target in range(-1, 4):
                    index, trace = lower_bound(values, target)
                    self.assertEqual(index, bisect.bisect_left(values, target))
                    self.assertTrue(all(value < target for value in values[:index]))
                    self.assertTrue(all(value >= target for value in values[index:]))
                    self.assertTrue(all(0 <= lo <= mid < hi <= len(values) for lo,hi,mid,_ in trace))
                    widths = [hi-lo for lo,hi,_,_ in trace]
                    self.assertTrue(all(a > b for a,b in zip(widths,widths[1:])))

    def test_protocol_against_independent_language_description(self):
        for size in range(7):
            for events in itertools.product(['HELLO','AUTH','DATA','FIN','CLOSE'],repeat=size):
                _, accepted = protocol_trace(events)
                expected = re.fullmatch(r'HELLO AUTH(?: DATA)* FIN CLOSE', ' '.join(events)) is not None
                self.assertEqual(accepted, expected, events)
        self.assertEqual(protocol_trace(['HELLO','UNKNOWN'])[0][-1],'ERROR')
        self.assertFalse(protocol_trace(['HELLO','AUTH'])[1])
        self.assertFalse(protocol_trace(['HELLO','AUTH','FIN','CLOSE','DATA'])[1])


if __name__ == '__main__':
    unittest.main()
