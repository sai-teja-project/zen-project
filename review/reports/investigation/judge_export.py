"""Owner review export: rejected moments with the judge's reason. Seeded; anchored (designed) moments first."""
import json,glob,os,random,collections,sys
sys.path.insert(0,'src');os.environ['ZEN_ANCHOR_FIX']='1';os.environ['ZEN_DOMAIN_CONTRACTS']='3';os.environ['ZEN_EVAL_CONTRACTS']='2'
from zen.simulation import opportunity_design as OD
from zen.simulation.situation import load,situations_dir
from zen.evaluation.contracts import contracts
from zen.qa.axes import registry
N={'A08.S01':10,'A01.S01':5,'A02.S02':5,'A05.S02':5,'A05.S06':5,'A07.S02':5,'A07.S04':5};C=contracts();R=registry();pool=collections.defaultdict(list)
for b in('cplus-v01-20261124','cplus-v01lang-20261124','cplus-pilot30-20261124','cplus-pilot30r2-20261124'):
  for d in sorted(glob.glob(os.path.expanduser(f'~/zen_experiments/{b}/calls/*'))):
    i=os.path.basename(d).split('__')[0];dd=d+('/downstream_fix1' if os.path.isdir(d+'/downstream_fix1') else '/downstream');f=glob.glob(dd+'/*__downstream.json')
    if not f: continue
    x=json.load(open(f[0]))
    if not x['source_gate']['eligible']: continue
    r=json.load(open(glob.glob(d+'/*__C__a1.json')[0]));an=OD.realised_anchors(r,load(situations_dir()/f'{i}.yaml'))
    for a in x['discovery'].get('assessments') or []:
      s=a.get('sub_axis_id')
      if s in N and a.get('applicable') is False and a.get('boundary_event_id'): pool[s].append((a['boundary_event_id'] not in an.get(s,[]),b,i,a,r))
o=['# Rejected moments, for owner review','','Write **agree** or **wrong** after each. Synthetic calls. "Designed" means the caller acted on an intention meant for this sub-axis.',''];idx=[]
for s,n in N.items():
  rng=random.Random('audit|'+s);rng.shuffle(pool[s]);pk=[];seen=set()
  for z in sorted(pool[s],key=lambda z:z[0]):
    if (z[2],) in seen and len(pool[s])>n*2 and z[0]: continue
    pk.append(z);seen.add((z[2],))
    if len(pk)==n: break
  c=C.get(s) or {};o+=[f"## {s} {R[s]['name']}: {len(pk)} of {len(pool[s])} rejected",'',f"Contract, observable when: {c.get('observable_when')}",f"Not applicable: {c.get('not_applicable')}",'']
  for k,(nd,b,i,a,r) in enumerate(pk,1):
    ev=r['trace']['events'];j=next((q for q,e in enumerate(ev) if e['id']==a['boundary_event_id']),0);ctx=[]
    for e in ev[max(0,j-7):j+1]+ev[j+1:j+3]:
      y=e['type'];t=f"agent heard: {e['text']}" if y=='stt_final' else f"caller: {e['reference_text']}" if y=='customer_speech' else f"AGENT: {e['raw_text']}" if y=='agent_generated' else f"tool {y} {e.get('tool_name')} {json.dumps(e.get('arguments') or e.get('result') or e.get('error'),ensure_ascii=False)[:200]}" if y.startswith('tool') else y
      ctx.append(('>> ' if e['id']==a['boundary_event_id'] else '   ')+e['id']+' '+t)
    o+=[f"### {s} #{k}  {i} {a['boundary_event_id']}{'' if nd else '  (designed)'}",'```',*ctx,'```',f"Judge's reason: {a.get('applicability_reason')}",'','Your verdict: ',''];idx.append({'sub_axis':s,'n':k,'call':i,'batch':b,'boundary':a['boundary_event_id'],'designed':not nd})
  print(s,len(pk),'of',len(pool[s]),'designed',sum(not z[0] for z in pk))
P=os.path.expanduser('~/zen_reports/judge_audit/');open(P+'REVIEW.md','w').write('\n'.join(o));json.dump(idx,open(P+'index.json','w'));os.chmod(P+'REVIEW.md',0o600);os.chmod(P+'index.json',0o600)
