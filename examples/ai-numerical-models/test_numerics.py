from decimal import Decimal
import unittest
from numerics import attention,causal_outputs,kv_storage,linear_loss_gradient,quantize,task_cost,weight_storage


class NumericalTests(unittest.TestCase):
    def test_gradient_against_finite_difference(self):
        xs,ys=[1,2],[2,4];w,b=.3,.1;eps=1e-6
        _,dw,db=linear_loss_gradient(xs,ys,w,b)
        estimate_w=(linear_loss_gradient(xs,ys,w+eps,b)[0]-linear_loss_gradient(xs,ys,w-eps,b)[0])/(2*eps)
        estimate_b=(linear_loss_gradient(xs,ys,w,b+eps)[0]-linear_loss_gradient(xs,ys,w,b-eps)[0])/(2*eps)
        self.assertAlmostEqual(dw,estimate_w,places=6);self.assertAlmostEqual(db,estimate_b,places=6)
        loss,dw,db=linear_loss_gradient(xs,ys)
        self.assertEqual((loss,dw,db),(10,-10,-6))
        self.assertAlmostEqual(linear_loss_gradient(xs,ys,-.1*dw,-.1*db)[0],1.06)

    def test_attention_mask_prefix_and_cached_last_query(self):
        queries=[[1,0],[0,1],[1,1]];keys=[[1,0],[0,1],[1,1]];values=[[2,0],[0,4],[2,4]]
        whole=causal_outputs(queries,keys,values)
        self.assertEqual(whole[0],[2,0])
        cached_keys=[];cached_values=[]
        for i,query in enumerate(queries):
            cached_keys.append(keys[i]);cached_values.append(values[i])
            scores,weights,output=attention(query,cached_keys,cached_values)
            self.assertAlmostEqual(sum(weights),1)
            self.assertEqual(output,whole[i])
        self.assertEqual(causal_outputs(queries,keys,values)[:2],causal_outputs(queries[:2],keys[:2],values[:2]))
        scores,weights,output=attention([0],[[-1000],[1000]],[[3],[7]])
        self.assertEqual(weights,[.5,.5]);self.assertEqual(output,[5])
        _,weights,output=attention([1,0],[[1,0],[0,1]],[[2,0],[0,4]])
        self.assertAlmostEqual(weights[0],.6697615493266569)
        self.assertAlmostEqual(output[0],1.3395230986533138)
        self.assertAlmostEqual(output[1],1.3209538026933725)

    def test_kv_dimensions_and_legacy_weight_counts_are_distinct(self):
        self.assertEqual(kv_storage(1,2,1,4,3,2),96)
        self.assertEqual(kv_storage(1,2,1,4,6,2),192)
        self.assertEqual((kv_storage(1,1,1,2,2,4),kv_storage(1,1,1,2,3,4)),(32,48))
        with self.assertRaises(ValueError):kv_storage(1,2,1,4,-1,2)

    def test_quantization_clipping_and_exact_errors(self):
        rows=quantize([-5,-1.2,0,1.3,5])
        self.assertEqual([r['q'] for r in rows],[0,6,8,11,15])
        self.assertEqual([r['reconstructed'] for r in rows],list(map(Decimal,['-4','-1','0','1.5','3.5'])))
        self.assertEqual(sum(abs(r['error']) for r in rows)/5,Decimal('.58'))
        for value in range(-40,36):
            row=quantize([Decimal(value)/10])[0]
            self.assertLessEqual(abs(row['error']),Decimal('.25'))
        self.assertEqual(quantize([Decimal('.25')])[0]['q'],8)  # nearest, ties-even

    def test_weight_metadata_and_partial_packing(self):
        self.assertEqual(weight_storage(1000000),dict(packed_weights=500000,groups=15625,metadata=46875,total=546875))
        self.assertEqual(weight_storage(65)['total'],39)
        with self.assertRaises(ValueError):weight_storage(0)

    def test_cost_denominator_quality_and_review_sensitivity(self):
        self.assertEqual(task_cost()['total'],100)
        self.assertEqual(task_cost()['per_verified'],Decimal('1.25'))
        self.assertFalse(task_cost()['meets_85_task_requirement'])
        self.assertEqual(task_cost(1)['per_verified'],Decimal('.875'))
        self.assertEqual(task_cost(3)['per_verified'],Decimal('1.625'))
        self.assertEqual(task_cost(2,50)['per_verified'],2)
        self.assertIsNone(task_cost(2,0)['per_verified'])
        with self.assertRaises(ValueError):task_cost(-1)


if __name__ == '__main__':unittest.main()
