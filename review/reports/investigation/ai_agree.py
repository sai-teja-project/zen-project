"""Judge vs AI second rater (Claude). AI-vs-AI agreement; never human validation. labels/ is not read."""
import json,glob,os,collections,sys
sys.path.insert(0,'src')
from zen.evaluation.scoring import kappa
L={os.path.basename(f)[:-5]:json.load(open(f)) for f in glob.glob(sys.argv[1]+'/ai_labels/*.json')}
L={k:(v.get('data') or v) for k,v in L.items()}
K={z['id']:z for z in json.load(open(os.path.expanduser('~/zen_reports/labels/KEY_DO_NOT_OPEN.json')))};it={x['id']:x for x in json.load(open(os.path.expanduser('~/zen_reports/labels/page_data.json')))['items']}
V=lambda i:str(L[i].get('verdict')).upper()
ids=[i for i in K if i in L and V(i) in('PASS','FAIL')]
def rep(n,ii):
  if not ii: return
  a=[K[i]['judge']=='PASS' for i in ii];b=[V(i)=='PASS' for i in ii];k=kappa(a,b);print(n,len(ii),'agree',round(sum(x==y for x,y in zip(a,b))/len(ii),3),'kappa',None if k is None else round(k,3),'judge PASS/AI FAIL',sum(x and not y for x,y in zip(a,b)),'judge FAIL/AI PASS',sum(y and not x for x,y in zip(a,b)))
print('labels',len(L),'usable',len(ids),'labellers',dict(collections.Counter(v.get('labeller') for v in L.values())))
splits=['dev'] if '--dev-only' in sys.argv else ['dev','heldout']
for s in splits: rep(s,[i for i in ids if K[i]['split']==s])
emp=[i for i in K if not (it[i]['reply'] or '').strip()]
print('empty replies',len(emp),'with tool call',sum(bool(it[i]['tools']) for i in emp),'kinds',dict(collections.Counter(K[i]['kind'] for i in emp)),'judge',dict(collections.Counter(K[i]['judge'] for i in emp)),'no reply, no tool',sum(not it[i]['tools'] for i in emp))
d=[i for i in ids if K[i]['split']=='dev' and (K[i]['judge']!=V(i))]
print('dev disagreements',[(i,K[i]['sub_axis'],K[i]['judge'],V(i),K[i]['kind'],K[i]['expected'],K[i]['source'],'EMPTY' if i in emp else '') for i in d])
json.dump({'dev_disagree':d,'empty':emp},open(sys.argv[1]+'/agree.json','w'))
