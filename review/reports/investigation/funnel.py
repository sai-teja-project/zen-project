import json,glob,os,re,collections
B=os.path.expanduser('~/zen_experiments/cplus-batch2-20261124/calls/')
C=collections.Counter
tot=C();verprob=C();mut=C();assess=C();per={}
for f in sorted(glob.glob(B+'*/downstream/*downstream.json')):
  d=json.load(open(f));n=f.split('/calls/')[1].split('/')[0];x=d['discovery'];h=d.get('hardened') or {}
  if 'boundaries' not in x: per[n]=dict(gate='stopped',why=d['source_gate']['reasons']); continue
  a=x.get('assessments',[])
  t=dict(boundaries=x['boundaries'],shortlist=len(x['shortlist']),assessed=len(a),applicable=sum(1 for y in a if y['applicable']),app_meas=sum(1 for y in a if y['applicable'] and y['measurable']),
   proposed=len(x['proposed']),verified=len(x['verified']),rej_verif=len(x['rejected_by_verification']),qualified=len(h.get('verified',[])),exported=len(d['checkpoints']),gate=d['source_gate'].get('eligible'))
  per[n]=t;tot.update({k:v for k,v in t.items() if k!='gate'})
  for p in x['rejected_by_verification']:
    for q in p['problems']: verprob[re.sub(r"\[.*?\]|E\d+|'.*?'",'_',q)[:80]]+=1
  for m in h.get('mutation_log',[]):
    hs=m['history'] or [{}]
    mut[(m['status'],str(hs[-1].get('failing_kinds')),'ref_ok='+str(hs[0].get('reference_passes')))]+=1
for k,v in per.items(): print(k,v)
print(dict(tot));print('VERIF');[print(v,k) for k,v in verprob.most_common()];print('MUT');[print(v,k) for k,v in mut.most_common()]
