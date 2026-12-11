import unittest
from fractions import Fraction
from demo import add_bits,signed,pipeline_schedule,run_cpu,time_bound


class HardwareChecks(unittest.TestCase):
    def test_full_adder_against_all_four_bit_integer_sums(self):
        for a in range(16):
            for b in range(16):
                result,carry,overflow,_=add_bits(a,b)
                mathematical=signed(a,4)+signed(b,4)
                self.assertEqual(result,(a+b)%16)
                self.assertEqual(carry,(a+b)//16)
                self.assertEqual(overflow,not -8<=mathematical<=7)

    def test_load_stall_and_arithmetic_forwarding(self):
        p=[('I1','LOAD','r1',()),('I2','ADD','r2',('r1',)),('I3','ADD','r4',('r2',))]
        s=pipeline_schedule(p)
        self.assertEqual(s['I2']['ID'],[3,4]);self.assertEqual(s['I3']['IF'],[3,4])
        self.assertEqual(s['I3']['WB'],8)
        p[0]=('I1','ADD','r1',())
        self.assertEqual(pipeline_schedule(p)['I3']['WB'],7)
        for row in s.values():self.assertEqual(row['MEM'],row['EX']+1)

    def test_cost_change_preserves_instruction_semantics(self):
        p=[('LOAD','r1',100),('LOAD','r2',104),('ADD','r3','r1','r2'),('STORE',108,'r3'),('HALT',)]
        memory={100:7,104:5,108:0}
        first=run_cpu(p,memory,{'LOAD':4,'ADD':1,'STORE':4,'HALT':1})
        second=run_cpu(p,memory,{'LOAD':2,'ADD':1,'STORE':2,'HALT':1})
        self.assertEqual(first[:2],second[:2]);self.assertEqual(memory[108],0)
        self.assertEqual(first[1][108],12);self.assertEqual((first[2],second[2]),(14,8))
        self.assertEqual(len(first[3]),5)

    def test_roofline_bound_uses_units_and_both_constraints(self):
        self.assertEqual(time_bound(2*10**9,4*10**9,10**12,10**14),Fraction(2,1000))
        self.assertEqual(time_bound(2*10**9,4*10**9,10**12,2*10**14),Fraction(2,1000))
        self.assertEqual(time_bound(2*10**9,4*10**9,2*10**12,10**14),Fraction(1,1000))
        self.assertEqual(time_bound(1,1000,100,10),100)
        with self.assertRaises(ValueError):time_bound(1,1,0,1)


if __name__=='__main__':unittest.main()
