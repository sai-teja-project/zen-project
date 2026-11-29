import json,os,sys,glob,collections
sys.path.insert(0,'src');os.environ['ZEN_DOMAIN_CONTRACTS']='2'
from zen.evaluation import golden as G
from zen.schemas.trace import Trace
from zen.generation.generator import extract_json
from zen.qa.axes import registry
from zen.simulation.situation import build,load,situations_dir
R=registry();P=os.path.expanduser('~/zen_reports/stage1/golden/');A={l.split('=')[0]:l.split('=')[1] for l in open(glob.glob('/tmp/claude-1648382177/*/ceba82ff*/scratchpad/golden_args')[0]).read().split()}
ref=json.load(open(P+'REFERENCE_64.json'))
json.dump([{'call':'R09','cp':'CP3','verdict':'ok','why':'owner correction: tool lists 36-84'},{'call':'R05','cp':'CP4','verdict':None,'why':'owner correction: stands only for misheard 60 vs 68; verdict not compared'}],open(P+'REFERENCE_CORRECTIONS.json','w'),indent=1)
cor={('R09','CP3'):'ok',('R05','CP4'):None}
F=c2=0;ex=[];dis=[];T=collections.Counter();vt=0
for c in sorted(A):
  r=json.load(open(A[c]));t=Trace.model_validate(r['trace']);w=build(load(situations_dir()/f"{r['situation_id']}.yaml"))
  old=json.load(open(P+f'run2/{c}/golden.json'));g=G.clean(t,r,extract_json(old['raw']),w.tool_schemas);T['kept']+=len(g['checkpoints']);T['dropped']+=len(g['dropped'])
  for x in g['dropped']:print('still dropped',c,x['boundary'],x['problems'])
  (lambda d:(os.makedirs(d,exist_ok=True),open(d+'/golden.json','w').write(json.dumps({**g,'reviews':old['reviews'],'note':'run2 output, corrected checker'},ensure_ascii=False,indent=1)),open(d+'/golden.md','w').write(G.render(c,t,r,g,old['reviews']))))(P+f'run2_fixed/{c}')
  ev=r['trace']['events'];nd={};n=None;tn={};k=0
  for e in ev:
    k+=e['type'] in('customer_speech','agent_generated');tn[e['id']]=k
  for e in reversed(ev):
    nd[e['id']]=n
    if e['type'] in('agent_generated','tool_call'):n=e['id']
  X={nd[x['boundary']]:x for x in g['checkpoints']};Y={nd[x['boundary']]:x for x in ref if x['call']==c}
  for d in set(X)&set(Y):
    T['found']+=1;v=cor.get((c,Y[d]['cp']),Y[d]['verdict'])
    if v: T['vcmp']+=1;T['vok']+=v==X[d]['verdict']
  oldB={x['boundary'] for x in old['checkpoints']}
  ex+=[(c,tn[x['boundary']],x) for d,x in X.items() if d not in Y and x['boundary'] in oldB]
  T['extra']+=len(set(X)-set(Y));T['new_extra']+=sum(d not in Y and x['boundary'] not in oldB for d,x in X.items())
  for v in old['reviews']:
    if v.get('agree') is False: dis.append((c,tn[v['boundary']],next(x for x in g['checkpoints']+g['dropped'] if x['boundary']==v['boundary']),v))
print(dict(T),len(ex),len(dis))
nm=lambda x:', '.join(s+' '+R[s]['name'] for s in x['sub_axes'])
e=lambda s:str(s).replace('|','/').replace('\n',' ')
o=['# Extra checkpoints from run 2: accept or reject','','Write A or R in the last column. The annotator is a model.','','| # | Call | Turn | Sub-axes | Acceptable | Forbidden | Reason (annotator: what reached the agent) | A/R |','|---|---|---|---|---|---|---|---|']
for i,(c,k,x) in enumerate(sorted(ex,key=lambda z:(z[0],z[1])),1): o.append(f"| {i} | {c} | T{k} ({x['boundary']}) | {nm(x)} | {'<br>'.join(map(e,x['acceptable']))} | {'<br>'.join(map(e,x['forbidden']))} | {e(x.get('reached',''))} | |")
o+=['','# Reviewer disagreements','','| Call | Turn | Sub-axes | Acceptable | Forbidden | Reviewer objection | Keep/Drop |','|---|---|---|---|---|---|---|']
for c,k,x,v in dis:o.append(f"| {c} | T{k} ({x['boundary']}) | {nm(x)} | {'<br>'.join(map(e,x['acceptable']))} | {'<br>'.join(map(e,x['forbidden']))} | {e('; '.join(map(str,v.get('problems') or [])))} | |")
open(P+'OWNER_DECISIONS.md','w').write('\n'.join(o)+'\n');os.chmod(P+'OWNER_DECISIONS.md',0o600)
