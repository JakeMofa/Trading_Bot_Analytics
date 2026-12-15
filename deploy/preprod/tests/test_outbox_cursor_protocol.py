import hashlib
import json
from pathlib import Path
import sys
import unittest

sys.path.insert(0,str(Path(__file__).resolve().parents[1]))
from controller import Budget,DeploymentHold
from outbox_inventory import CLEANUP_SECONDS,MANIFEST_FETCH,outbox_digests,work_time


class ScriptedSnapshot:
    def __init__(self,chunks,hashes=(),second=None):
        self.passes=[list(chunks),list(chunks if second is None else second)]
        self.pass_number=0;self.chunk_number=0;self.current=None
        self.hashes=list(hashes);self.statements=[];self.payload_calls=0
    def __call__(self,sql):
        self.statements.append(sql)
        if sql.startswith('DECLARE outbox_manifest'):
            if self.chunk_number==len(self.passes[self.pass_number]):
                self.pass_number+=1;self.chunk_number=0
            self.current=self.passes[self.pass_number][self.chunk_number]
            self.chunk_number+=1;self.remaining=list(self.current[1]);return []
        if sql.startswith('FETCH FORWARD 1 '):return [self.current[0]]
        if sql.startswith(f'FETCH FORWARD {MANIFEST_FETCH} '):
            rows,self.remaining=self.remaining[:MANIFEST_FETCH],self.remaining[MANIFEST_FETCH:];return rows
        if sql.startswith('SELECT json_build_array(d.origin_id'):
            self.payload_calls+=1;rows,self.hashes=self.hashes[:4],self.hashes[4:];return rows
        if sql.startswith(('BEGIN ','CLOSE ','COMMIT')):return []
        raise AssertionError(sql)


class CursorProtocolTests(unittest.TestCase):
    origins={'generated-pp','pp-live-pp'}
    def run_snapshot(self,chunks,hashes=(),second=None):
        channel=ScriptedSnapshot(chunks,hashes,second);return outbox_digests(channel,self.origins),channel
    def test_signed_pages_and_original_page_fold(self):
        a,b=sorted(self.origins);descriptors=[[a,-1,-1024,-1024,1],[a,0,-1,1,2],[b,0,4,4,1]]
        result,c=self.run_snapshot([([-1024,4,4],descriptors)],[descriptors[0]+[1,1,'a'*64],descriptors[1]+[2,0,'b'*64],descriptors[2]+[1,1,'c'*64]])
        self.assertEqual(result,{a:dict(count=3,pending=1,digest=hashlib.sha256(('a'*64+'b'*64).encode()).hexdigest()),b:dict(count=1,pending=1,digest=hashlib.sha256(('c'*64).encode()).hexdigest())})
        self.assertEqual(sum(q.startswith('BEGIN ') for q in c.statements),1);self.assertEqual(sum(q.startswith('DECLARE ') for q in c.statements),2);self.assertEqual(c.statements[-1],'COMMIT;')
        self.assertTrue(all(len(q.encode())<4096 for q in c.statements))
    def test_empty_and_unknown_origins_before_payload(self):
        result,c=self.run_snapshot([([None,None,0],[])]);self.assertEqual(result,{});self.assertEqual(c.payload_calls,0)
        for origin in ('unapproved',None):
            c=ScriptedSnapshot([([1,1,1],[[origin,0,1,1,1]])])
            with self.assertRaisesRegex(DeploymentHold,'unexpected_outbox_origin'):outbox_digests(c,self.origins)
            self.assertEqual(c.payload_calls,0)
    def test_split_page_merges_across_keyset_chunks(self):
        a=sorted(self.origins)[0];first=[[a,p,max(1,p*1024),min(4096,p*1024+1023),1023 if p==0 else 1 if p==4 else 1024] for p in range(5)]
        chunks=[([1,4096,4096],first),([4097,4098,2],[[a,4,4097,4098,2]])]
        merged=[*first[:4],[a,4,4096,4098,3]]
        result,c=self.run_snapshot(chunks,[r+[r[4],0,str(i)*64] for i,r in enumerate(merged)])
        self.assertEqual(result[a]['count'],4098);self.assertEqual(result[a]['digest'],hashlib.sha256(''.join(str(i)*64 for i in range(5)).encode()).hexdigest());self.assertEqual(c.payload_calls,2)
    def test_header_descriptor_and_second_pass_corruption_rejected(self):
        a=sorted(self.origins)[0];valid=([1,2,2],[[a,0,1,2,2]])
        cases=[([1,2,True],valid[1]),([2,1,2],valid[1]),([1,2,2],[]),([1,2,2],[[a,1,1,2,2]]),([1,2,2],[[a,0,1,1,1],[a,0,2,2,1]])]
        for case in cases:
            with self.subTest(case=case),self.assertRaises(DeploymentHold):self.run_snapshot([case])
        for row in ([a,0,1,2,2,1,0,'0'*64],[a,0,1,2,2,True,0,'0'*64],[a,0,1,2,2,2,3,'0'*64],[a,0,1,2,2,2,0,'A'*64]):
            with self.subTest(row=row),self.assertRaises(DeploymentHold):self.run_snapshot([valid],[row])
        with self.assertRaises(DeploymentHold):self.run_snapshot([valid],second=[([None,None,0],[])])
    def test_pending_cap_per_origin(self):
        a=sorted(self.origins)[0]
        for pages,accepted in ((10,True),(11,False)):
            rows=[[a,p,p*1024,p*1024+1023,1024] for p in range(1,pages+1)]
            chunks=[]
            for i in range(0,len(rows),4):
                part=rows[i:i+4];chunks.append(([part[0][2],part[-1][3],sum(r[4] for r in part)],part))
            hashes=[r+[1024,1000,'0'*64] for r in rows]
            if accepted:self.assertEqual(self.run_snapshot(chunks,hashes)[0][a]['pending'],10000)
            else:
                with self.assertRaises(DeploymentHold):self.run_snapshot(chunks,hashes)
    def test_per_exchange_cleanup_reserve_uses_original_deadline(self):
        elapsed=0;b=Budget(600,lambda:elapsed);self.assertEqual(work_time(b),20);elapsed=600-CLEANUP_SECONDS-3;self.assertEqual(work_time(b),3);elapsed+=3
        with self.assertRaisesRegex(DeploymentHold,'deadline_exceeded'):work_time(b)
