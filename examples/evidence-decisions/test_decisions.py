import json
import unittest
from fractions import Fraction
from demo import SOURCE,export_owned,import_mapped,read_record,paired_summary,wilson,facility_energy,profile_allowed


class DecisionChecks(unittest.TestCase):
    def test_migration_keeps_scope_versions_permissions_and_tombstone(self):
        payload=export_owned(SOURCE,'Alice');exported=json.loads(payload)
        self.assertEqual([d['id'] for d in exported],['D1','D3'])
        target=import_mapped(payload,{'Alice':'acctA'})
        self.assertEqual(target[0]['version'],2);self.assertEqual(target[1]['version'],3)
        self.assertEqual(read_record(target,'D1','acctA'),'policy 2')
        self.assertIsNone(read_record(target,'D1','Bob'))
        self.assertIsNone(read_record(target,'D3','acctA'))
        self.assertEqual(SOURCE[0]['owner'],'Alice')
        with self.assertRaises(ValueError):export_owned([{'id':'D1','text':'policy 2'}],'Alice')
        with self.assertRaises(ValueError):import_mapped(payload,{})

    def test_paired_cells_and_denominators(self):
        summary=paired_summary()
        self.assertEqual((summary['n'],summary['baseline'],summary['candidate']),(20,15,18))
        self.assertEqual((summary['difference_pp'],summary['relative_percent']),(15,20))
        lower,upper=wilson(18,20)
        self.assertAlmostEqual(lower,0.6989617935882066)
        self.assertAlmostEqual(upper,0.9721341060158468)
        self.assertLess(lower,.9);self.assertGreater(upper,.9)

    def test_energy_units_and_same_period_ratio(self):
        result=facility_energy()
        self.assertEqual(result['facility_mwh'],630720)
        self.assertEqual(result['facility_gwh'],Fraction(15768,25))
        self.assertEqual(facility_energy(hours=4380)['facility_mwh']*2,result['facility_mwh'])
        self.assertNotEqual(100*8760*Fraction(6,5),result['facility_mwh'])

    def test_required_profile_never_falls_back(self):
        old,new={'legacy'},{'legacy','H'}
        self.assertEqual(profile_allowed(new,new),'H')
        for client,server in [(old,new),(new,old),(old,old)]:self.assertIsNone(profile_allowed(client,server))


if __name__=='__main__':unittest.main()
