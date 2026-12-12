"""Finite, synthetic AI metrics and explicit authorization/request policies."""
import json,math
SCORES=[.9,.8,.7,.6,.4,.3,.2,.1]
LABELS=[1,1,0,1,0,1,0,0]

def confusion(scores,labels,threshold):
    if len(scores)!=len(labels) or not scores:raise ValueError('paired nonempty data required')
    result=dict(TP=0,FP=0,FN=0,TN=0)
    for score,label in zip(scores,labels):
        key=('TP' if label else 'FP') if score>=threshold else ('FN' if label else 'TN');result[key]+=1
    result['precision']=result['TP']/(result['TP']+result['FP']) if result['TP']+result['FP'] else None
    result['recall']=result['TP']/(result['TP']+result['FN']) if result['TP']+result['FN'] else None
    return result

def classification():
    high=[(p,y) for p,y in zip(SCORES,LABELS) if p>=.7]
    return {'threshold_0.5':confusion(SCORES,LABELS,.5),'threshold_0.7':confusion(SCORES,LABELS,.7),'brier':round(sum((p-y)**2 for p,y in zip(SCORES,LABELS))/len(SCORES),6),'high_score_bin':{'size':len(high),'mean_prediction':round(sum(p for p,y in high)/len(high),6),'observed_positive_fraction':sum(y for p,y in high)/len(high)}}

def distillation(teacher=(.7,.2,.1),student=(.6,.3,.1)):
    if len(teacher)!=len(student) or not math.isclose(sum(teacher),1) or not math.isclose(sum(student),1) or any(p<=0 for p in student):raise ValueError('aligned normalized positive student probabilities required')
    return {'soft_target_cross_entropy_nats':round(-sum(q*math.log(p) for q,p in zip(teacher,student)),6),'unit_temperature_logit_gradient':[round(p-q,6) for q,p in zip(teacher,student)],'separate_storage_example':{'float32_weight_bytes':8*4,'int8_weight_bytes':8,'scale_metadata_excluded':True},'trained_model_or_speed_measurement':False}

def authorize(user,action,record):
    owners={'inv7':'alice','inv8':'bob'}
    if user not in ['alice','admin'] or record not in owners or action not in ['read','delete']:return False
    return user=='admin' or (action=='read' and owners[record]==user)

def access():
    cases=[('alice','read','inv7'),('alice','read','inv8'),('alice','delete','inv7'),('admin','delete','inv8'),(None,'read','inv7')]
    return [{'user':u,'action':a,'record':r,'allowed':authorize(u,a,r)} for u,a,r in cases]

def profile_change(session,origin,token,method='POST'):
    if method!='POST':return 405
    if session!='sid_demo':return 401
    if origin!='https://shop.example' or token!='csrf_demo':return 403
    return 200

def sessions():
    return {'valid':profile_change('sid_demo','https://shop.example','csrf_demo'),'missing_token':profile_change('sid_demo','https://shop.example',None),'wrong_origin':profile_change('sid_demo','https://other.example','csrf_demo'),'no_session':profile_change(None,'https://shop.example','csrf_demo'),'GET_mutation':profile_change('sid_demo','https://shop.example','csrf_demo','GET'),'fictional_cookie_flags':['Secure','HttpOnly','SameSite=Lax']}

def run():return {'189':classification(),'190':distillation(),'191':access(),'192':sessions()}
if __name__=='__main__':print(json.dumps(run(),indent=2))
