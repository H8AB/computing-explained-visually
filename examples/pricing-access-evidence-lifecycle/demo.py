"""Fictional CNY economics, access checks, causal contrasts and migration gates."""
from decimal import Decimal,ROUND_FLOOR
import json

def number(value):return format(value.normalize(),'f')

def costs(requests,subscribers=100):
    if type(requests) is not int or requests<0 or type(subscribers) is not int or subscribers<0:raise ValueError('nonnegative integer counts required')
    revenue=Decimal(subscribers)*20;cost=Decimal(1500)+Decimal('.03')*requests
    return {'requests':requests,'revenue_cny':number(revenue),'cost_cny':number(cost),'surplus_cny':number(revenue-cost),'average_cost_cny_per_request':number(cost/requests) if requests else None}

def pricing():
    return {'10000_requests':costs(10000),'20000_requests':costs(20000),'max_whole_requests_without_loss':int(((Decimal(2000)-1500)/Decimal('.03')).to_integral_value(rounding=ROUND_FLOOR)),'16666_requests':costs(16666),'16667_requests':costs(16667),'real_provider_prices':False}

def accessibility():
    names=['keyboard','screen reader','zoom 200%','low bandwidth'];before=[True,False,False,True];after=[True]*4
    return {'fictional_purchase_paths':[{'path':n,'baseline_pass':b,'revised_pass':a} for n,b,a in zip(names,before,after)],'before_passed':sum(before),'after_passed':sum(after),'actual_accessibility_audit':False,'energy_or_carbon_measurements':None}

def difference(success_a,total_a,success_b,total_b):
    if not 0<=success_a<=total_a or not 0<=success_b<=total_b or total_a<=0 or total_b<=0:raise ValueError('valid counts required')
    return round(100*(success_a/total_a-success_b/total_b),6)

def causal():
    return {'fictional_self_selected':{'adopters':[8,10],'nonadopters':[6,10],'difference_percentage_points':difference(8,10,6,10),'interpretation':'association, possible selection/confounding'},'separate_fictional_random_assignment':{'assigned_AI':[16,20],'assigned_control':[12,20],'difference_percentage_points':difference(16,20,12,20),'interpretation':'assignment contrast under randomization and outcome assumptions; small sample, not a general productivity claim'},'actual_experiment':False}

def migration_gate(cases,gates,canary_passed=False):
    required={'retention','schema','auth'}
    if not cases or not all(cases) or set(gates)!=required or not all(gates.values()):return 'blocked'
    return 'promote' if canary_passed else 'canary'

def route(old_active,replacement_approved):
    if old_active:return 'old service available; rollback may be considered'
    return 'approved replacement' if replacement_approved else 'refuse: no approved available route'

def lifecycle():
    gates={'retention':True,'schema':True,'auth':True}
    return {'frozen_old_cases':[True,True,True],'candidate_cases':[True,False,True],'candidate_decision':migration_gate([True,False,True],gates),'fixed_cases':[True]*3,'fixed_decision':migration_gate([True]*3,gates),'after_successful_canary':migration_gate([True]*3,gates,True),'retired_old_with_approved_replacement':route(False,True),'retired_old_without_approved_replacement':route(False,False),'live_API_called':False}

def run():return {'201':pricing(),'202':accessibility(),'203':causal(),'204':lifecycle()}
if __name__=='__main__':print(json.dumps(run(),indent=2))
