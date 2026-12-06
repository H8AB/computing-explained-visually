import unittest
from cpu import CPU, DirectMappedCache, MachineError, PROGRAM, State


class CPUTests(unittest.TestCase):
    def test_exact_architectural_trace(self):
        states = CPU(PROGRAM, [40, 0, 0, 0]).run()
        self.assertEqual(states, [
            State(0, 0, (40, 0, 0, 0), False),
            State(1, 40, (40, 0, 0, 0), False),
            State(2, 42, (40, 0, 0, 0), False),
            State(3, 42, (40, 42, 0, 0), False),
            State(3, 42, (40, 42, 0, 0), True),
        ])

    def test_rejected_step_preserves_state(self):
        for instruction in ['LOAD R1,[4]', 'STORE R1,[4]', 'LOAD R1,[-1]',
                            'ADD R2,2', 'ADD R1,256', 'ADD R1,-1', 'JUMP 0', 8]:
            with self.subTest(instruction=instruction):
                cpu = CPU([instruction], [40, 0, 0, 0])
                before = cpu.state()
                with self.assertRaises(MachineError):
                    cpu.step()
                self.assertEqual(cpu.state(), before)

    def test_overflow_does_not_wrap(self):
        cpu = CPU(['LOAD R1,[0]', 'ADD R1,2'], [255])
        cpu.step()
        before = cpu.state()
        with self.assertRaisesRegex(MachineError, 'overflow'):
            cpu.step()
        self.assertEqual(cpu.state(), before)

    def test_limits_and_halted_state(self):
        cpu = CPU(['HALT'], [0])
        self.assertTrue(cpu.run(max_steps=1)[-1].halted)
        with self.assertRaises(MachineError):
            cpu.step()
        with self.assertRaisesRegex(MachineError, 'PC outside'):
            CPU(['ADD R1,1'], [0]).run()
        with self.assertRaisesRegex(MachineError, 'step limit'):
            CPU(PROGRAM, [40, 0]).run(max_steps=2)
        for ram in ([], [-1], [256], [True]):
            with self.assertRaises(MachineError):
                CPU(PROGRAM, ram)

    def test_cache_trace_conflicts_and_spatial_reuse(self):
        cache = DirectMappedCache()
        outcomes = [cache.access(a) for a in [0, 1, 0, 4, 0]]
        self.assertEqual(outcomes, [(0, 0, 0, False), (0, 0, 0, True),
                                   (0, 0, 0, True), (2, 0, 1, False),
                                   (0, 0, 0, False)])
        self.assertEqual((cache.hits, cache.misses), (2, 3))
        self.assertFalse(cache.access(2)[3])  # line 1 is independent
        self.assertTrue(cache.access(0)[3])
        before = (cache.tags[:], cache.hits, cache.misses)
        with self.assertRaises(ValueError):
            cache.access(-1)
        self.assertEqual((cache.tags, cache.hits, cache.misses), before)


if __name__ == '__main__':
    unittest.main()
