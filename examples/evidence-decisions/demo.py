"""Scoped metadata migration, paired statistics, energy units and policy models."""
from fractions import Fraction
import json
import math


SOURCE=[dict(id='D1',version=2,text='policy 2',owner='Alice',allowed=['Alice'],deleted=False),
        dict(id='D2',version=1,text='private Bob',owner='Bob',allowed=['Bob'],deleted=False),
        dict(id='D3',version=3,owner='Alice',allowed=['Alice'],deleted=True)]


def export_owned(records,actor):
    required={'id','version','owner','allowed','deleted'}
    result=[]
    for record in records:
        if not required<=set(record):raise ValueError('Required identity/version/permission/deletion metadata missing')
        if record['owner']!=actor:continue
        if type(record['deleted']) is not bool or type(record['version']) is not int or record['version']<1:raise ValueError('Invalid typed metadata')
        if actor not in record['allowed']:raise ValueError('Actor outside the declared export policy')
        if not record['deleted'] and 'text' not in record:raise ValueError('Live content missing')
        result.append(dict(record,allowed=list(record['allowed'])))
    return json.dumps(result,sort_keys=True,ensure_ascii=False)


def import_mapped(payload,identities):
    records=json.loads(payload);result=[]
    for source in records:
        if source['owner'] not in identities or any(a not in identities for a in source['allowed']):
            raise ValueError('Explicit mapping required; do not silently drop or broaden permissions')
        record=dict(source,owner=identities[source['owner']],allowed=[identities[a] for a in source['allowed']])
        result.append(record)
    return result


def read_record(records,identifier,actor):
    for record in records:
        if record['id']==identifier and not record['deleted'] and actor in record['allowed']:return record['text']
    return None


def paired_summary(both=14,baseline_only=1,candidate_only=4,neither=1):
    cells=(both,baseline_only,candidate_only,neither)
    if any(type(x) is not int or x<0 for x in cells) or sum(cells)==0:raise ValueError('Nonnegative paired counts required')
    n=sum(cells);baseline=both+baseline_only;candidate=both+candidate_only
    delta=Fraction(candidate-baseline,n)
    return dict(n=n,baseline=baseline,candidate=candidate,
                difference_pp=float(delta*100),
                relative_percent=float(Fraction(candidate-baseline,baseline)*100) if baseline else None)


def wilson(successes,n,z=1.96):
    if n<1 or not 0<=successes<=n:raise ValueError('Valid successes and sample size required')
    p=successes/n;denominator=1+z*z/n
    center=(p+z*z/(2*n))/denominator
    half=z*math.sqrt(p*(1-p)/n+z*z/(4*n*n))/denominator
    return max(0,center-half),min(1,center+half)


def facility_energy(average_it_mw=60,pue=Fraction(6,5),hours=8760):
    """PUE is the matched-period facility/IT energy ratio, not an average of ratios."""
    if average_it_mw<0 or pue<1 or hours<0:raise ValueError('Invalid selected energy parameters')
    it_mwh=average_it_mw*hours;facility_mwh=it_mwh*pue
    return dict(average_facility_mw=average_it_mw*pue,it_mwh=it_mwh,
                facility_mwh=facility_mwh,facility_gwh=facility_mwh/1000)


def profile_allowed(client,server,required='H'):
    return required if required in client and required in server else None


def main():
    self_host=dict(setup_amortized=1,compute=12,storage=3,review=2)
    managed=dict(service=10,review=2)
    print('152 fictional USD/day: self-host',sum(self_host.values()),'managed',sum(managed.values()))
    print('152 scope: same supplied 1000-task/day scenario; component licenses and data rights remain separate')
    payload=export_owned(SOURCE,'Alice');target=import_mapped(payload,{'Alice':'acctA'})
    print('153 exported IDs:',[d['id'] for d in target],'live:',[d['id'] for d in target if not d['deleted']],'tombstones:',[d['id'] for d in target if d['deleted']])
    print('153 D1 acctA/Bob:',read_record(target,'D1','acctA'),read_record(target,'D1','Bob'))
    print('153 D3 deleted content:',read_record(target,'D3','acctA'))
    print('154 paired summary:',paired_summary())
    lower,upper=wilson(18,20)
    print('154 conditional Wilson for candidate fraction:',f'[{lower:.6f}, {upper:.6f}]','not a paired-difference interval')
    values=facility_energy()
    print('155 synthetic average facility MW:',float(values['average_facility_mw']))
    print('155 IT/facility MWh:',values['it_mwh'],int(values['facility_mwh']),'facility GWh:',f'{float(values["facility_gwh"]):.2f}')
    print('155 half-year GWh:',f'{float(facility_energy(hours=4380)["facility_gwh"]):.2f}')
    print('156 hypothetical lifetime + migration:',15+5,'years; exceeds hypothetical10:',15+5>10)
    old,new={'legacy'},{'legacy','H'}
    for label,client,server in [('new/new',new,new),('old/new',old,new),('new/old',new,old),('old/old',old,old)]:
        print('156',label,'=>',profile_allowed(client,server) or 'reject')
    print('Scope: fixed metadata, synthetic task counts, energy and symbolic profiles; no AI run, quantum forecast, legal clearance or crypto protocol')


if __name__=='__main__':main()
