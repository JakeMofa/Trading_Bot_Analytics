"""No DB/vendor/host operations: validate exact supervisor fixture admission."""
import asyncio
from pathlib import Path
import sys
import unittest
sys.path.insert(0,str(Path(__file__).resolve().parents[2]/'backend'))
sys.path.insert(0,str(Path(__file__).resolve().parent))
from experiment import fixture_store
from postgres.live_ingest import _live_store
from postgres.live_supervisor import run_bounded

class SupervisorFixture(unittest.IsolatedAsyncioTestCase):
    async def test_actual_supervisor_fixture_reaches_proof_and_stub_sources(self):
        store=fixture_store(lambda ro:None);_live_store(store)
        stop=asyncio.Event();checks=[];opened=[]
        def owner():checks.append(True);return True
        async def source(*args,**kwargs):opened.append(True);stop.set();await stop.wait()
        result=await run_bounded(store,None,stop,owner_check=owner,
            disable_collector=lambda:{'collector_enabled':False},max_seconds=3,
            coinbase=source,market=source,candles=source)
        self.assertEqual(result,'stopped');self.assertTrue(checks);self.assertTrue(opened)

if __name__=='__main__':unittest.main()
