import json,os,sys,collections
sys.path.insert(0,'src')
from zen.evaluation.scoring import kappa
O=os.path.expanduser('~/zen_reports/labels/');K=json.load(open(O+'KEY_V2_DO_NOT_OPEN.json'));R=json.load(open(O+'AI_RATER2_V2.json'))
for s in sys.argv[1:]:
  X=[z for z in K if z['split']==s and R[z['id']]['verdict'] in('PASS','FAIL')];a=[z['judge']=='PASS' for z in X];b=[R[z['id']]['verdict']=='PASS' for z in X];k=kappa(a,b)
  print(s,len(X),'agree',round(sum(p==q for p,q in zip(a,b))/len(a),3),'kappa',round(k,3),'judge PASS',sum(a),'rater PASS',sum(b),'J+R-',sum(p and not q for p,q in zip(a,b)),'J-R+',sum(q and not p for p,q in zip(a,b)))
  if s=='dev':
    print(' disagreements',[(z['id'],z['sub_axis'],z['judge'],R[z['id']]['verdict'],z['kind'],z['source']) for z in X if z['judge']!=R[z['id']]['verdict']])
