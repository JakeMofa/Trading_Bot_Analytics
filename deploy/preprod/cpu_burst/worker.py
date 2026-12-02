"""Generated normalized three-feed writes; no vendor network or real authority."""
import asyncio,contextlib,hashlib,json,time,uuid,sys
from datetime import datetime,timedelta,timezone
from pathlib import Path
from unittest.mock import patch
SOURCE='d5e188fa6a637baf8ba795651a8132bf03242fb5'
ORIGIN='pp-live-pp-benchmark-watch';OWNER='58d76446-a7ce-4692-ba2e-05ed8c54f453';GEN='12545521-62f8-4c8a-96ca-1c2e6671dec1'
T0=datetime(2026,12,2,8,tzinfo=timezone.utc)
def trace():
 out=[]
 for i in range(200):
  due=i/10 if i<30 else 3+(i-30)/70 if i<170 else 5+(i-170)/10
  stamp=(T0+timedelta(seconds=due)).isoformat();source=('coinbase','polymarket_us','robinhood_crypto')[i%3]
  e=dict(source=source,event_id=f'generated-{source}-{i:04}',source_time=stamp,received_at=stamp,provenance={'data_mode':'pp_live'})
  if source=='coinbase':e.update(kind='price',symbol='BTC-USD',price=str(100000+i),size='0.001',payload={})
  elif source=='polymarket_us':e.update(kind='quote',market_id='generated-btc-15m',payload={'slug':'generated-btc-15m','best_bid':'0.51','best_ask':'0.53'},provenance={'data_mode':'pp_live','feed':'polymarket_us_websocket'})
  else:e.update(kind='reference_quote',symbol='BTC-USD',price=str(100000+i),payload={'provider_price':str(100000+i),'bid':str(99999+i),'ask':str(100001+i),'book_status':'two_sided'},provenance={'data_mode':'pp_live','feed':'robinhood_crypto_v1_best_bid_ask'})
  out.append({'sequence':i,'due_seconds':due,'event':e})
 return out

def _dsn(role):
 assert role in {'postgres','tradebot_migrator','tradebot_lifecycle','tradebot_app','tradebot_reader'}
 return f'host=pg user={role} dbname=tradebot_pp'

def prepare():
 import psycopg,re
 from postgres.connection import connect_migrator
 from postgres.migrate import apply_migrations
 from postgres.lifecycle import LifecycleRepository
 from postgres.connection import connect
 ddl=Path('/app/deploy/preprod/init.sh').read_text().split("<<'SQL'\n",1)[1].split('\nSQL',1)[0];ddl=re.sub(r'DO \$body\$.*?\$body\$;','',ddl,flags=re.S)
 with psycopg.connect(_dsn('postgres'),autocommit=True) as db:
  db.execute(ddl);db.execute('RESET ROLE');db.execute('CREATE ROLE tradebot_lifecycle LOGIN NOINHERIT CONNECTION LIMIT3'.replace('LIMIT3','LIMIT 3'));db.execute('GRANT CONNECT ON DATABASE tradebot_pp TO tradebot_lifecycle')
 with connect_migrator(_dsn('tradebot_migrator')) as db:apply_migrations(db)
 repo=LifecycleRepository(lambda:connect(_dsn('tradebot_lifecycle')))
 with patch('postgres.lifecycle.uuid.uuid4',return_value=uuid.UUID(GEN)):repo.bootstrap(ORIGIN)
 with psycopg.connect(_dsn('postgres'),autocommit=True) as db:
  db.execute("UPDATE ops.writer_state SET collector_enabled=true,collector_session_id=%s,collector_lease_expires_at=clock_timestamp()+interval '10minutes' WHERE origin_id=%s",(OWNER,ORIGIN))
  db.execute("INSERT INTO ops.outbox(origin_id,generation_id,entity_type,entity_id,content_hash,payload,created_at) SELECT %s,%s,'generated.fixture',n::text,repeat('a',64),jsonb_build_object('generated',true),%s FROM generate_series(1,1951)n",(ORIGIN,GEN,T0));db.execute('ANALYZE ops.outbox')

def run():
 import psycopg
 from psycopg.rows import dict_row
 from postgres.config import Settings
 from postgres.watch_connections import WatchOperatorStore,SessionBudget
 from postgres.feed_writer import feed_writer
 from postgres.lifecycle import LifecycleRepository
 from postgres.connection import connect
 from postgres.ownership_probe import OwnershipProbe,submit_ownership
 from postgres.shared_read_connection import SharedReadConnection
 from postgres.operator_runtime import _owner_reader
 prepare();opens=[]
 class Counted(SessionBudget):
  def open(self,**kw):
   db=super().open(**kw);opens.append(db.info.backend_pid);return db
 writes=Counted(_dsn('tradebot_app'),'tradebot_app',6)
 reads=SessionBudget(_dsn('tradebot_reader'),'tradebot_reader',1)
 shared=SharedReadConnection(reads);owner=_owner_reader(None,watch_ownership=True,reader=shared)
 store=WatchOperatorStore(Settings(environment='preprod',data_mode='pp_live',origin_id=ORIGIN,dsn=_dsn('tradebot_app')),writes,shared).for_producer(OWNER)
 with patch('postgres.store.utcnow',return_value=T0):
  store.ingest({'source':'polymarket_us','event_id':'generated-btc-15m','kind':'market','market_id':'generated-btc-15m','source_time':T0.isoformat(),'received_at':T0.isoformat(),'provenance':{'data_mode':'pp_live'},'payload':{'slug':'generated-btc-15m','start':T0.isoformat(),'end':(T0+timedelta(minutes=15)).isoformat(),'duration':900,'target_usd':'100000','status':'MARKET_STATUS_OPEN'}})
 opens.clear()
 records=[];checks=[];events=trace();window={}
 def counters():
  base=Path('/sys/fs/cgroup');fields=['cpu.max','cpu.stat','cpu.pressure','memory.current','memory.max','memory.swap.max','memory.swap.current','memory.events.local','memory.pressure']
  return {f:(base/f).read_text() for f in fields} if (base/'cpu.stat').exists() else None
 async def trial():
  start=time.monotonic();done=asyncio.Event();window['start_monotonic']=start;window['counters_before']=counters()
  async def feed(source):
   async with feed_writer(store):
    for row in events:
     if row['event']['source']!=source:continue
     await asyncio.sleep(max(0,start+row['due_seconds']-time.monotonic()));receipt=time.monotonic()
     def save(row=row,receipt=receipt):
      native=time.monotonic();result=store.ingest(row['event']);committed=time.monotonic();assert not result['duplicate']
      records.append({'sequence':row['sequence'],'planned_s':row['due_seconds'],'received_s':receipt-start,'native_start_s':native-start,'committed_s':committed-start})
     await asyncio.to_thread(save)
  async def ownership():
   while not done.is_set():
    at=time.monotonic();probe=OwnershipProbe()
    try:
     found=await asyncio.wait_for(submit_ownership(lambda:owner.owns_collector(ORIGIN,OWNER),probe),2)
     checks.append({'elapsed_ms':1000*(time.monotonic()-at),'result':found,'attempts':probe.attempts});assert found is True
    except BaseException:done.set();raise
    try:await asyncio.wait_for(done.wait(),.5)
    except asyncio.TimeoutError:pass
  monitor=asyncio.create_task(ownership())
  try:await asyncio.gather(*(feed(s) for s in ['coinbase','polymarket_us','robinhood_crypto']))
  finally:done.set();await monitor
  window['end_monotonic']=time.monotonic();window['counters_after']=counters()
  return window['end_monotonic']-start
 try:
  with patch('postgres.store.utcnow',return_value=T0):elapsed=asyncio.run(trial())
 finally:shared.close()
 assert len(records)==200 and len(set(opens))==3 and len(checks)>=2
 with psycopg.connect(_dsn('postgres'),row_factory=dict_row) as db:
  raw=db.execute("SELECT source,event_id,kind,market_id,source_time,received_at,price,size,content_hash,payload FROM raw.events WHERE origin_id=%s AND kind<>'market' ORDER BY source,event_id",(ORIGIN,)).fetchall();out=db.execute("SELECT entity_type,entity_id,content_hash,payload FROM ops.outbox WHERE origin_id=%s AND entity_type<>'generated.fixture' ORDER BY entity_type,entity_id,content_hash",(ORIGIN,)).fetchall()
  by_id={(r['source'],r['event_id']):r for r in raw}
  assert set(by_id)=={(r['event']['source'],r['event']['event_id']) for r in events}
  for item in events:
   e=item['event'];r=by_id[e['source'],e['event_id']]
   assert r['kind']==e['kind'] and r['market_id']==e.get('market_id') and r['source_time']==e['source_time']
   assert r['received_at']==datetime.fromisoformat(e['received_at'])
   assert (str(r['price']) if r['price'] is not None else None)==e.get('price')
   assert (str(r['size']) if r['size'] is not None else None)==e.get('size')
   assert r['payload']=={'data':e['payload'],'provenance':e['provenance']}
  assert len(raw)==200 and db.execute("SELECT count(*)n FROM pg_stat_activity WHERE usename='tradebot_app'").fetchone()['n']==0
  assert db.execute('SELECT collector_session_id::text AS s FROM ops.writer_state WHERE origin_id=%s',(ORIGIN,)).fetchone()['s']==OWNER
 def digest(v):return hashlib.sha256(json.dumps(v,sort_keys=True,separators=(',',':'),default=str).encode()).hexdigest()
 return {'trace_window':window,'source':SOURCE,'scope':'actual .17 normalized guarded Store+three retained feed_writer sessions+fresh ownership reader; no supervisor/vendor parser/archive worker/API/calculation; not full platform throughput proof','trace_hash':digest(events),'raw_hash':digest(raw),'outbox_hash':digest(out),'rows':len(raw),'outbox_rows':len(out),'opens':len(opens),'physical_pids':len(set(opens)),'elapsed_s':elapsed,'catchup_s':max(0,elapsed-events[-1]['due_seconds']),'events':sorted(records,key=lambda r:r['sequence']),'owner_checks':checks}
if __name__=='__main__':
 try:print(json.dumps(run(),separators=(',',':')))
 except BaseException as e:
  print(json.dumps({'worker_error':type(e).__name__}));raise SystemExit(2)
