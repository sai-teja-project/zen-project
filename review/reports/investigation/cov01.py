import json,glob,os,collections,sys
sys.path.insert(0,'src')
from zen.qa.axes import registry
R=registry();E=os.path.expanduser('~/zen_experiments/');N="A01.S01 A01.S02 A01.S03 A02.S01 A02.S02 A02.S04 A03.S03 A03.S06 A04.S02 A05.S02 A05.S06 A06.S01 A07.S01 A07.S02 A07.S04 A07.S06 A08.S01 A09.S01".split()
It=collections.Counter();Cl=collections.defaultdict(set);ok=[];bad={};cost=collections.Counter();st=collections.defaultdict(collections.Counter)
for b in('cplus-v01-20261124','cplus-v01lang-20261124'):
  ch={c['id']:c for c in json.load(open(E+b+'/situations.json'))['chosen'] if c.get('id')}
  for d in sorted(glob.glob(E+b+'/calls/*')):
    i=os.path.basename(d).split('__')[0];dd=d+('/downstream_fix1' if os.path.isdir(d+'/downstream_fix1') else '/downstream')
    fs=glob.glob(dd+'/*__downstream.json')
    if not fs: bad[i]=['no downstream'];continue
    x=json.load(open(fs[0]));g=x['source_gate']
    if not g['eligible']: bad[i]=(ch[i]['targets'],[r for r in dict.fromkeys(g['reasons'])][:4]);continue
    ok.append((b,i))
    for a in x['discovery'].get('assessments') or []:
      if a.get('sub_axis_id') in N: st[a['sub_axis_id']]['assessed']+=1;st[a['sub_axis_id']]['applicable']+=a.get('applicable') is True
    for a in x['discovery'].get('proposed') or []:
      s=a.get('sub_axis_id') or a.get('sub_axis');st[s]['proposed']+=1
    for a in x['discovery'].get('verified') or []:
      s=a.get('sub_axis_id') or a.get('sub_axis');st[s]['verified']+=1
    for l in (open(dd+'/qualified_checkpoints.jsonl') if os.path.exists(dd+'/qualified_checkpoints.jsonl') else []):
      if l.strip():
        s=json.loads(l)['hidden']['qualification']['sub_axis_id'];It[s]+=1;Cl[s].add(i)
print('pass',len(ok),'of',len(ok)+len(bad));[print('  fail',k,v) for k,v in bad.items()]
v0={x['sub_axis']:x['items'] for x in json.load(open(os.path.expanduser('~/zen_reports/zenvoice_bench_v0/COVERAGE.json')))}
print('items',sum(It.values()))
for s in sorted(R):
  print(s,'v0',v0.get(s,0),'v0.1',It[s],'calls',len(Cl[s]),dict(st[s]) if s in N else '')
print('covered v0',sum(v>0 for v in v0.values()),'v0.1',len(It),'union',len({s for s,v in v0.items() if v}|set(It)),'new',sorted(set(It)-{s for s,v in v0.items() if v}))
json.dump({'ok':ok,'bad':bad,'items':It},open(os.path.expanduser('~/zen_reports/v01/RESULT.json'),'w'),default=list)
for b in('cplus-v01-20261124',):
  for f in glob.glob(E+b+'/**/api_ledger.jsonl',recursive=True):
    for l in open(f):
      o=json.loads(l);s=o['stage'];m='s' if 'sonnet' in o['model'] else 'f';cost['sit' if s=='situation_synthesis' else 'qual' if '/downstream' in f else 'gen',m]+=o.get('cost_usd') or 0
print({f'{a}/{b}':round(v,3) for (a,b),v in cost.items()},round(sum(cost.values()),3))
