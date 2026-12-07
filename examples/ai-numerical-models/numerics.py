"""Explicit numerical/accounting models; no AI API, tensor kernel or benchmark."""
from decimal import Decimal, ROUND_HALF_EVEN
import math


def linear_loss_gradient(xs, ys, weight=0.0, bias=0.0):
    """Mean squared error and gradients for y_hat=weight*x+bias, no regularizer."""
    if not xs or len(xs)!=len(ys):raise ValueError('Nonempty aligned training values required')
    residuals=[weight*x+bias-y for x,y in zip(xs,ys)]
    size=len(xs)
    return (sum(r*r for r in residuals)/size,
            2*sum(r*x for r,x in zip(residuals,xs))/size,
            2*sum(residuals)/size)


def attention(query, keys, values):
    """One scaled-dot-product head; caller supplies only the visible causal prefix."""
    if not query or not keys or len(keys)!=len(values):raise ValueError('Empty or misaligned attention inputs')
    if any(len(k)!=len(query) for k in keys) or any(len(v)!=len(values[0]) for v in values):
        raise ValueError('Inconsistent attention dimensions')
    scores=[sum(q*k for q,k in zip(query,key))/math.sqrt(len(query)) for key in keys]
    shift=max(scores);exps=[math.exp(score-shift) for score in scores]
    weights=[value/sum(exps) for value in exps]
    output=[sum(weight*value[j] for weight,value in zip(weights,values)) for j in range(len(values[0]))]
    return scores,weights,output


def causal_outputs(queries, keys, values):
    if not len(queries)==len(keys)==len(values):raise ValueError('Aligned token positions required')
    return [attention(q,keys[:i+1],values[:i+1])[2] for i,q in enumerate(queries)]


def kv_storage(batch,layers,kv_heads,head_dim,tokens,element_bytes):
    dimensions=(batch,layers,kv_heads,head_dim,tokens,element_bytes)
    if any(not isinstance(x,int) or isinstance(x,bool) or x < 0 for x in dimensions):
        raise ValueError('Nonnegative integer dimensions required')
    return 2*batch*layers*kv_heads*head_dim*tokens*element_bytes


def quantize(values, scale=Decimal('0.5'), zero=8, bits=4):
    """Unsigned affine teaching format with nearest/ties-even rounding and clipping."""
    if scale <= 0 or bits < 1 or not 0 <= zero < (1 << bits):
        raise ValueError('Invalid quantization format')
    result=[]
    for value in values:
        value=Decimal(str(value))
        raw=int((value/scale).to_integral_value(rounding=ROUND_HALF_EVEN))+zero
        q=min((1 << bits)-1,max(0,raw))
        reconstructed=scale*(q-zero)
        result.append(dict(value=value,raw=raw,q=q,reconstructed=reconstructed,error=reconstructed-value))
    return result


def weight_storage(parameters, bits=4, group_size=64, metadata_per_group=3):
    if any(not isinstance(x,int) or isinstance(x,bool) or x <= 0 for x in (parameters,bits,group_size,metadata_per_group)):
        raise ValueError('Positive integer dimensions are required')
    weights=(parameters*bits+7)//8
    groups=(parameters+group_size-1)//group_size
    metadata=groups*metadata_per_group
    return dict(packed_weights=weights,groups=groups,metadata=metadata,total=weights+metadata)


def task_cost(review_minutes=2, verified_success=80):
    """One synthetic batch: 120 model calls, 100 tool calls, 30 reviews, 11 CNY overhead."""
    minutes=Decimal(str(review_minutes))
    if minutes < 0 or not isinstance(verified_success,int) or not 0 <= verified_success <= 100:
        raise ValueError('Invalid minutes or task count')
    model=120*Decimal('0.2');tools=100*Decimal('0.05');review=30*minutes*Decimal('1')
    total=model+tools+review+Decimal('11')
    return dict(model=model,tools=tools,review=review,total=total,
                per_verified=total/verified_success if verified_success else None,
                meets_85_task_requirement=verified_success >= 85)


def fmt(value):
    return format(value.normalize(),'f') if isinstance(value,Decimal) else str(value)


def main():
    loss,dw,db=linear_loss_gradient([1,2],[2,4])
    weight,bias=0-.1*dw,0-.1*db
    print('training MSE/dw/db, rounded display:',*[round(value,8) for value in [loss,dw,db]])
    print('simultaneous update w/b/MSE, rounded display:',*[round(value,8) for value in [weight,bias,linear_loss_gradient([1,2],[2,4],weight,bias)[0]]])
    queries=[[1,0],[1,0],[0,1]];keys=[[1,0],[0,1],[1,1]];values=[[2,0],[0,4],[2,4]]
    scores,weights,output=attention(queries[1],keys[:2],values[:2])
    print('attention row2 weights, rounded8:',[round(value,8) for value in weights])
    print('causal attention outputs, rounded8:',[[round(value,8) for value in row] for row in causal_outputs(queries,keys,values)])
    print('raw float32 KV bytes for 2/3 positions:',kv_storage(1,1,1,2,2,4),kv_storage(1,1,1,2,3,4))
    rows=quantize([-5,-1.2,0,1.3,5])
    for row in rows:
        print('quantize x/raw/q/reconstructed/error:',*[fmt(row[key]) for key in ['value','raw','q','reconstructed','error']])
    errors=[abs(row['error']) for row in rows]
    print('max absolute error:',fmt(max(errors)),'mean absolute error:',fmt(sum(errors)/len(errors)))
    print('1M weight bytes, 4bit + metadata:',weight_storage(1000000))
    print('FP16 payload bytes:',1000000*2)
    for minutes,success in [(2,80),(1,80),(3,80),(2,50),(2,0)]:
        result=task_cost(minutes,success)
        print('CNY batch review minutes / verified tasks:',minutes,success,
              {key:fmt(value) if isinstance(value,Decimal) else value for key,value in result.items()})
    print('manual baseline CNY per verified task:',fmt(Decimal(180)/90),'verified tasks:',90)


if __name__ == '__main__':
    main()
