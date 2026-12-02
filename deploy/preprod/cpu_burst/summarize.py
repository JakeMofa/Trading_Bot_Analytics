import json,math,statistics,sys
from pathlib import Path
p=Path(sys.argv[1]);d=json.loads(p.read_text());out=[]
def tails(v):
 v=sorted(v);return {'p50_ms':statistics.median(v),'p95_ms':v[math.ceil(.95*len(v))-1],'p99_ms':v[math.ceil(.99*len(v))-1],'max_ms':max(v)}
def kv(s):return {p[0]:int(p[1]) for l in s.splitlines() if len(p:=l.split())==2 and p[1].isdigit()}
for c in d['cases']:
 r=c['result'];rows=r['events'];v={'quota':c['quota'],'elapsed_s':r['elapsed_s'],'catchup_s':r['catchup_s'],'planned_to_receipt':tails([1000*(e['received_s']-e['planned_s']) for e in rows]),'queue':tails([1000*(e['native_start_s']-e['received_s']) for e in rows]),'native_to_commit':tails([1000*(e['committed_s']-e['native_start_s']) for e in rows]),'planned_to_commit':tails([1000*(e['committed_s']-e['planned_s']) for e in rows]),'owner_max_ms':max(o['elapsed_ms'] for o in r['owner_checks']),'ownership_all_true':all(o['result'] is True for o in r['owner_checks'])}
 w=r['trace_window'];a,b=w['counters_before'],w['counters_after']
 if a and b:
  x,y=kv(a['cpu.stat']),kv(b['cpu.stat']);v['cpu_trace_delta']={k:y[k]-x[k] for k in x};v['average_cpu_cores']=(y['usage_usec']-x['usage_usec'])/(r['elapsed_s']*1e6);v['quota_saturation_not_proved_by_startup']='Counters include only trace, not migration/setup; inspect usage and throttled deltas before claiming perturbation achieved.'
 out.append(v)
print(json.dumps({'scope':d['scope'],'completed':d['completed'],'cases':out},indent=2))
