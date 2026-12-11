"""Exact educational circuits, pipeline schedules and instruction counts."""
from fractions import Fraction


def signed(value,width):
    return value-(1<<width) if value & (1<<(width-1)) else value


def add_bits(a,b,width=4):
    if width<1 or not 0<=a<1<<width or not 0<=b<1<<width:
        raise ValueError('Operands must fit the selected unsigned width')
    carry, result, trace=0,0,[]
    carry_into_sign=0
    for index in range(width):
        x,y=(a>>index)&1,(b>>index)&1
        if index==width-1:carry_into_sign=carry
        bit=x^y^carry
        outgoing=(x&y)|((x^y)&carry)
        trace.append((x,y,carry,bit,outgoing))
        result|=bit<<index
        carry=outgoing
    return result,carry,bool(carry_into_sign^carry),trace


def pipeline_schedule(instructions):
    """Single issue, in order, IF/ID/EX/MEM/WB; full forwarding.

    LOAD data becomes available at the end of MEM; arithmetic at the end of EX.
    A consumer needs its value at the start of EX. No branch/cache/resource stalls.
    IF and ID hold their current instruction when EX cannot accept it.
    """
    schedules,available={},{}
    previous=None
    for name,op,destination,reads in instructions:
        identifier=2 if previous is None else previous['EX']
        execute=max(identifier+1,max((available.get(reg,0)+1 for reg in reads),default=0))
        fetch_start=1 if previous is None else previous['ID'][0]
        current={'IF':list(range(fetch_start,identifier)),
                 'ID':list(range(identifier,execute)),
                 'EX':execute,'MEM':execute+1,'WB':execute+2}
        schedules[name]=current
        if destination:
            available[destination]=current['MEM'] if op=='LOAD' else execute
        previous=current
    return schedules


def run_cpu(program,memory,costs):
    registers={f'r{i}':0 for i in range(1,5)}
    memory=dict(memory);cycles=0;trace=[]
    for instruction in program:
        op,*args=instruction;cycles+=costs[op]
        if op=='LOAD':registers[args[0]]=memory[args[1]]
        elif op=='ADD':registers[args[0]]=registers[args[1]]+registers[args[2]]
        elif op=='STORE':memory[args[0]]=registers[args[1]]
        elif op!='HALT':raise ValueError('Unknown teaching opcode')
        trace.append((op,dict(registers),dict(memory),cycles))
        if op=='HALT':break
    return registers,memory,cycles,trace


def time_bound(byte_count,operations,bandwidth,compute):
    if min(byte_count,operations)<0 or min(bandwidth,compute)<=0:
        raise ValueError('Nonnegative work and positive capacities required')
    return max(Fraction(byte_count,bandwidth),Fraction(operations,compute))


def main():
    result,carry,overflow,trace=add_bits(7,3)
    print('121 bit columns a,b,carry-in,sum,carry-out:',trace)
    print('121 result:',f'{result:04b}','unsigned',result,'signed',signed(result,4),'carry',carry,'signed overflow',overflow)
    instructions=[('I1','LOAD','r1',()),('I2','ADD','r2',('r1','r3')),('I3','ADD','r4',('r2','r5'))]
    schedule=pipeline_schedule(instructions)
    for name,row in schedule.items():print('122',name,row)
    print('122 last WB:',max(row['WB'] for row in schedule.values()),'cycles; baseline 7; one load-use stall')
    program=[('LOAD','r1',100),('LOAD','r2',104),('ADD','r3','r1','r2'),('STORE',108,'r3'),('HALT',)]
    memory={100:7,104:5,108:0}
    old=run_cpu(program,memory,{'LOAD':4,'ADD':1,'STORE':4,'HALT':1})
    new=run_cpu(program,memory,{'LOAD':2,'ADD':1,'STORE':2,'HALT':1})
    print('123 registers:',old[0],'memory[108]:',old[1][108])
    print('123 cycles/CPI:',old[2],old[2]/len(old[3]),'->',new[2],new[2]/len(new[3]))
    print('123 same-frequency speedup:',old[2]/new[2])
    work=(2_000_000_000,4_000_000_000)
    for label,bandwidth,compute in [('base',10**12,10**14),('double compute',10**12,2*10**14),('double bandwidth',2*10**12,10**14)]:
        print('124',label,'optimistic bound ms:',float(1000*time_bound(*work,bandwidth,compute)))
    print('124 arithmetic intensity: 2 operations/byte; knee: 100 operations/byte')
    print('Scope: fixed teaching models; no real CPU, GPU or service timing')


if __name__=='__main__':main()
