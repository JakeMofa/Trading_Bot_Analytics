"""No DB/vendor/host operations: validate exact supervisor fixture admission."""
import asyncio
from pathlib import Path
import sys
import unittest
sys.path.insert(0,str(Path(__file__).resolve().parents[2]/'backend'))
sys.path.insert(0,str(Path(__file__).resolve().parent))
from experiment import fixture_store,ORIGIN,validate_targeted
from postgres.live_ingest import _live_store
from postgres.live_supervisor import run_bounded

class SupervisorFixture(unittest.IsolatedAsyncioTestCase):
    async def test_actual_supervisor_fixture_reaches_proof_and_stub_sources(self):
        from postgres.cloud_origin_binding import DISPLAY_ORIGIN
        self.assertNotEqual(ORIGIN,DISPLAY_ORIGIN)
        store=fixture_store(lambda ro:None);_live_store(store)
        stop=asyncio.Event();checks=[];opened=[]
        def owner():checks.append(True);return True
        async def source(*args,**kwargs):opened.append(True);stop.set();await stop.wait()
        result=await run_bounded(store,None,stop,owner_check=owner,
            disable_collector=lambda:{'collector_enabled':False},max_seconds=3,
            coinbase=source,market=source,candles=source)
        self.assertEqual(result,'stopped');self.assertTrue(checks);self.assertTrue(opened)

class ResultGate(unittest.TestCase):
    def test_unknown_or_unexecuted_control_cannot_pass(self):
        import copy
        trial={'result':'stopped','would_open_sources':True,'native_callbacks':[{'result':'true'}],
               'probes':[{'outcomes':[{'outcome':'success','late':False}]}]}
        report={'cases':[{'result':{'trials':[copy.deepcopy(trial) for _ in range(5)]}} for _ in range(3)]}
        validate_targeted(report)
        for change in ({'would_open_sources':False},{'native_callbacks':[]},{'result':'unclassified_supervisor_failure'}):
            bad=copy.deepcopy(report);bad['cases'][0]['result']['trials'][0].update(change)
            with self.assertRaises(RuntimeError):validate_targeted(bad)
        bad=copy.deepcopy(report);bad['cases'][2]['result']['trials'][0]['result']='unclassified_supervisor_failure'
        with self.assertRaises(RuntimeError):validate_targeted(bad)
        bad=copy.deepcopy(report);bad['cases'][2]['result']['trials'][0]['probes'][0]['outcomes']=[{'outcome':'async_deadline','late':False}]
        with self.assertRaises(RuntimeError):validate_targeted(bad)

if __name__=='__main__':unittest.main()
