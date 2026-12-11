from contextlib import closing
from fractions import Fraction as F
import unittest
from demo import train,segments,forward_path,Ledger,REGIONS,choose_region


class CheckpointNetworkChecks(unittest.TestCase):
    def test_full_checkpoint_matches_uninterrupted_momentum_state(self):
        whole=train([2,-1]);self.assertEqual(whole,[dict(next_step=1,w=F(4,5),v=2),dict(next_step=2,w=F(18,25),v=F(4,5))])
        cp=whole[0];self.assertEqual(train([-1],w=cp['w'],v=cp['v'],start_step=cp['next_step'])[-1],whole[-1])
        self.assertEqual(train([-1],w=cp['w'],v=0,start_step=1)[-1]['w'],F(9,10))

    def test_segment_lengths_and_byte_sequence_conservation(self):
        rows,next_seq=segments();self.assertEqual(rows,[dict(sequence=1000,payload_bytes=1460,ip_packet_bytes=1500),dict(sequence=2460,payload_bytes=540,ip_packet_bytes=580)])
        self.assertEqual(sum(r['payload_bytes'] for r in rows),2000);self.assertEqual(next_seq,3000)
        self.assertEqual(segments(0),([],1000));self.assertEqual([x['payload_bytes'] for x in segments(2000,mtu=1280)[0]],[1240,760])

    def test_hop_budget_and_end_destination_are_separate(self):
        trace,dropped=forward_path();self.assertIsNone(dropped);self.assertEqual([x['ttl'] for x in trace],[64,63,62]);self.assertEqual(len({x['destination_ip'] for x in trace}),1);self.assertEqual([x['next_hop'] for x in trace],['R1','R2','destination'])
        self.assertEqual(forward_path(ttl=2)[1]['dropped_at'],'R2')

    def test_real_sql_actor_payload_expiration_and_retry_contract(self):
        with closing(Ledger()) as x:
            self.assertEqual(x.call('Alice','K',1200,0),(1,True));self.assertEqual(x.call('Alice','K',1200,5),(1,False))
            with self.assertRaises(ValueError):x.call('Alice','K',1300,6)
            self.assertEqual(x.call('Bob','K',1200,6),(2,True))
            for actor,key,now in [('Alice','K',30),('Alice','K',31),('Alice','unknown',1),('Mallory','K',1)]:
                with self.assertRaises(PermissionError):x.call(actor,key,1200,now)
            self.assertEqual(x.count(),2)

    def test_sql_failure_rolls_back_order_and_dedup_together(self):
        with closing(Ledger()) as x:
            with self.assertRaises(RuntimeError):x.call('Alice','K',1200,0,fail_after_order=True)
            self.assertEqual(x.count(),0);self.assertEqual(x.db.execute('SELECT COUNT(*) FROM dedup').fetchone()[0],0)
            self.assertEqual(x.call('Alice','K',1200,1),(1,True))

    def test_pruning_then_reaccepting_drops_original_guarantee(self):
        with closing(Ledger()) as x:
            x.call('Alice','K',1200,0);x.unsafe_prune_and_reissue_same_key('Alice','K',31);self.assertEqual(x.call('Alice','K',1200,31),(2,True));self.assertEqual(x.count(),2)

    def test_region_scope_health_and_required_data_version(self):
        r={k:dict(v) for k,v in REGIONS.items()};self.assertEqual(choose_region(r),'R1');self.assertEqual(choose_region(r,allowed=('R3',)),'R3')
        r['R1']['healthy']=False;self.assertEqual(choose_region(r),'R2');r['R2']['version']=7;self.assertIsNone(choose_region(r))


if __name__=='__main__':unittest.main()
