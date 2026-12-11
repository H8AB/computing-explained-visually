"""Exact input representation, a division contract, DFA traces and a finite proof table."""


def counts(text):
    """Case-sensitive Python whitespace splitting; no normalization or model tokenizer."""
    result={};trace=[]
    for token in text.split():
        result[token]=result.get(token,0)+1;trace.append(dict(result))
    return dict(bytes=len(text.encode('utf-8')),tokens=len(text.split()),counts=result,trace=trace)


def divide(a,b):
    if type(a) is not int or type(b) is not int or a<0 or b<=0:
        raise ValueError('Nonnegative integer a and positive integer b required; booleans excluded')
    q,r=0,a;trace=[(q,r)]
    while r>=b:
        q+=1;r-=b;trace.append((q,r))
    return q,r,trace


TRANSITIONS=({'a':1,'b':0},{'a':1,'b':2},{'a':1,'b':3},{'a':1,'b':0})
def match_abb(text):
    state=0;trace=[state]
    for char in text:
        if char not in {'a','b'}:raise ValueError('Outside the declared alphabet')
        state=TRANSITIONS[state][char];trace.append(state)
    return state==3,trace


def diagonal_table():
    """Symbolic consequences under the assumed total H, not a halting algorithm."""
    return [dict(assumed_prediction=prediction,defined_D_halts=not prediction,
                 prediction_correct=prediction==(not prediction)) for prediction in [True,False]]


def main():
    example=counts('red blue red')
    print('157 ASCII fixture:',example)
    print('157 case-sensitive counterexample:',counts('Red red')['counts'])
    q,r,trace=divide(17,5)
    print('158 subtraction states (q,r):',trace)
    print('158 postcondition:',17==5*q+r and 0<=r<5,'result:',(q,r))
    print('158 group sizes:',[q+1]*r+[q]*(5-r),'sum:',q*5+r)
    try:divide(17,0)
    except ValueError:print('158 zero divisor: rejected before execution')
    for text in ['aabb','abba','']:
        accepted,states=match_abb(text);print('159',repr(text),'states:',states,'full match:',accepted)
    print('160 finite symbolic diagonal cases:',diagonal_table())
    print('Scope: actual fixed text, integer loop and finite automaton; diagonal table is a logical argument, not a universal program analyzer or an infinite-loop experiment')


if __name__=='__main__':main()
