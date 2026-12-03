import asyncio
import base64
import time
import hashlib
import json
import unittest
from dataclasses import replace

import httpx

from postgres.versioned_storage_reader import (BASE, BUCKET, ORIGIN, PROJECT,
    MAX_INFO_BYTES, MAX_OBJECT_BYTES, ObjectPin, PolicyReceipt,
    VersionedReadError, VersionedStorageReader)


class Bytes(httpx.AsyncByteStream):
    def __init__(self, body): self.body=body
    async def __aiter__(self): yield self.body


class ReaderTests(unittest.IsolatedAsyncioTestCase):
    def setUp(self):
        self.body=b'opaque gzip archive bytes; no decode'
        self.receipt=PolicyReceipt(PROJECT,BUCKET,ORIGIN,'00000000-0000-4000-8000-000000000001','a'*64,True,'00000000-0000-4000-8000-000000000003')
        digest=hashlib.sha256(self.body).hexdigest()
        self.pin=ObjectPin(f'raw-v1/{hashlib.sha256(ORIGIN.encode()).hexdigest()}/{self.receipt.generation}/{digest}.jsonl.gz',
            '00000000-0000-4000-8000-000000000002',digest,len(self.body))
        self.info=dict(bucket_id=BUCKET,name=self.pin.key,version=self.pin.version,
            is_versioned=True,is_delete_marker=False,size=len(self.body),archived_at='2026-12-03T00:00:00Z',etag='not-a-sha')
        self.token=self.token_for()
        self.requests=[]

    def token_for(self, **changes):
        claims=dict(iss=f'https://{PROJECT}.supabase.co/auth/v1',sub=self.receipt.reader_uid,
            role='authenticated',exp=int(time.time())+3600,
            app_metadata={'tradebot_origin':ORIGIN,'tradebot_role':'pp_storage_history_reader'})
        claims.update(changes)
        return 'header.'+base64.urlsafe_b64encode(json.dumps(claims).encode()).decode().rstrip('=')+'.signature'

    def reader(self, *, info=None, body=None, status=200, headers=None, clock=None, enabled=True):
        def handler(request):
            self.requests.append(request)
            payload=json.dumps(self.info if info is None else info).encode() if '/object/info/' in request.url.path else self.body if body is None else body
            return httpx.Response(status,stream=Bytes(payload),headers=headers)
        return VersionedStorageReader(self.receipt,self.token,'sb_publishable_offline',enabled=enabled,
            mock_transport=httpx.MockTransport(handler),**({} if clock is None else {'clock':clock}))

    async def test_exact_version_routes_independent_of_current_and_etag(self):
        async with self.reader() as reader: result=await reader.read(self.pin)
        self.assertEqual(result['body'],self.body)
        self.assertFalse(result['retirement_authorized']);self.assertFalse(result['immutable_retention_proven'])
        self.assertEqual(result['provider'],'supabase-unqualified')
        self.assertEqual(len(self.requests),2)
        for request,route in zip(self.requests,('object/info','object')):
            self.assertEqual(str(request.url).split('?')[0],BASE+'/'+route+'/'+BUCKET+'/'+self.pin.key)
            self.assertEqual(dict(request.url.params),{'versionId':self.pin.version})
            self.assertEqual(request.headers['accept-encoding'],'identity')
            self.assertEqual(request.method,'GET')
            self.assertEqual(request.headers['apikey'],'sb_publishable_offline')
            self.assertEqual(request.headers['cache-control'],'no-store, no-cache')
            self.assertEqual(request.headers['pragma'],'no-cache')

    async def test_off_by_default_before_credentials_or_network(self):
        async with VersionedStorageReader(self.receipt,self.token,'sb_publishable_offline') as reader:
            with self.assertRaisesRegex(VersionedReadError,'candidate_disabled'): await reader.read(self.pin)

    async def test_scope_and_size_refusal_before_network(self):
        for pin in (replace(self.pin,key='../x'),replace(self.pin,key=self.pin.key+'?versionId=x'),
            replace(self.pin,version=''),replace(self.pin,bytes=True),replace(self.pin,bytes=MAX_OBJECT_BYTES+1)):
            with self.subTest(pin=pin), self.assertRaises(VersionedReadError):
                async with self.reader() as reader: await reader.read(pin)
        self.assertEqual(self.requests,[])
        for receipt in (replace(self.receipt,project='other'),replace(self.receipt,bucket='market-raw'),
            replace(self.receipt,private=False),replace(self.receipt,origin='pp-live-pp'),replace(self.receipt,policy_sha256='')):
            with self.assertRaises(VersionedReadError): VersionedStorageReader(receipt,self.token,'sb_publishable_offline')

    async def test_malformed_or_different_version_never_downloads(self):
        for key,value in [('version','00000000-0000-4000-8000-000000000003'),('name','other'),
            ('bucket_id','other'),('is_versioned',1),('is_delete_marker',True),('size',True),('size',999)]:
            self.requests=[]
            with self.subTest(key=key), self.assertRaises(VersionedReadError):
                async with self.reader(info={**self.info,key:value}) as reader: await reader.read(self.pin)
            self.assertEqual(len(self.requests),1)
        async with self.reader(info={k:v for k,v in self.info.items() if k!='is_versioned'}) as reader:
            with self.assertRaises(VersionedReadError): await reader.read(self.pin)

    async def test_conflicting_camel_case_rejected(self):
        async with self.reader(info={**self.info,'isVersioned':False}) as reader:
            with self.assertRaisesRegex(VersionedReadError,'metadata_conflicting'): await reader.read(self.pin)

    async def test_no_redirect_or_current_fallback_or_retry(self):
        for status in (301,302,404,401,403,429,500):
            self.requests=[]
            with self.subTest(status=status), self.assertRaises(VersionedReadError):
                async with self.reader(status=status,headers={'Location':'http://127.0.0.1/secret'}) as reader: await reader.read(self.pin)
            self.assertEqual(len(self.requests),1)

    async def test_info_bound_and_body_exact_hash_and_size(self):
        async with self.reader(info={**self.info,'extra':'x'*MAX_INFO_BYTES}) as reader:
            with self.assertRaisesRegex(VersionedReadError,'response_size_limit'): await reader.read(self.pin)
        for body in (self.body+b'x', self.body[:-1],b'x'*len(self.body)):
            with self.subTest(body=body), self.assertRaises(VersionedReadError):
                async with self.reader(body=body) as reader: await reader.read(self.pin)

    async def test_transport_encoding_not_expanded(self):
        async with self.reader(headers={'Content-Encoding':'gzip'}) as reader:
            with self.assertRaisesRegex(VersionedReadError,'unexpected_content_encoding'): await reader.read(self.pin)

    async def test_per_request_absolute_and_shared_cycle_clock(self):
        for sequence,code in (([0,0,0,5],'request_deadline'),([0,21],'cycle_deadline')):
            values=iter(sequence);last=[0]
            def clock():
                last[0]=next(values,last[0]);return last[0]
            with self.subTest(code=code), self.assertRaisesRegex(VersionedReadError,code):
                async with self.reader(clock=clock) as reader: await reader.read(self.pin)

    async def test_sanitized_failure_does_not_expose_tokens_bodies_or_exception(self):
        def failure(_): raise RuntimeError('secret-callback-error')
        async with VersionedStorageReader(self.receipt,self.token,'sb_publishable_offline',enabled=True,mock_transport=httpx.MockTransport(failure)) as reader:
            with self.assertRaises(VersionedReadError) as caught: await reader.read(self.pin)
        self.assertEqual(str(caught.exception),'version_transport_unavailable')
        self.assertIsNone(caught.exception.__context__)

    async def test_malformed_or_deep_metadata_errors_detached(self):
        for body in (b'\xff',b'{not json',b'['*2000+b']'*2000):
            async def handler(_): return httpx.Response(200,stream=Bytes(body))
            async with VersionedStorageReader(self.receipt,self.token,'sb_publishable_offline',enabled=True,
                    mock_transport=httpx.MockTransport(handler)) as reader:
                with self.assertRaisesRegex(VersionedReadError,'metadata_invalid_(json|shape)') as caught:
                    await reader.read(self.pin)
            self.assertIsNone(caught.exception.__context__)

    async def test_duplicate_raw_metadata_fields_rejected(self):
        def handler(_): return httpx.Response(200,stream=Bytes(b'{"version":"a","version":"b"}'))
        async with VersionedStorageReader(self.receipt,self.token,'sb_publishable_offline',enabled=True,mock_transport=httpx.MockTransport(handler)) as reader:
            with self.assertRaisesRegex(VersionedReadError,'metadata_duplicate'): await reader.read(self.pin)

    async def test_real_local_slow_headers_and_trickling_body_are_cancelled(self):
        # Only the offline MockTransport talks to an owned loopback fixture;
        # production adapter still accepts no endpoint/client override.
        for slow_headers in (True,False):
            tasks=set(); closed=asyncio.Event()
            async def serve(reader,writer):
                task=asyncio.current_task();tasks.add(task)
                try:
                    if slow_headers: await asyncio.sleep(6)
                    writer.write(b'HTTP/1.1 200 OK\r\n\r\n');await writer.drain()
                    while True:
                        writer.write(b' ');await writer.drain();await asyncio.sleep(.10)
                except (ConnectionError,asyncio.CancelledError): pass
                finally:
                    writer.close();tasks.discard(task)
            server=await asyncio.start_server(serve,'127.0.0.1',0)
            port=server.sockets[0].getsockname()[1]
            class Slow(httpx.AsyncByteStream):
                async def __aiter__(self):
                    while data:=await local_reader.read(8192): yield data
                async def aclose(self):
                    local_writer.close();await local_writer.wait_closed();closed.set()
            async def transport(request):
                nonlocal local_reader,local_writer
                local_reader,local_writer=await asyncio.open_connection('127.0.0.1',port)
                try: await local_reader.readuntil(b'\r\n\r\n')
                except BaseException:
                    local_writer.close();await local_writer.wait_closed();closed.set();raise
                return httpx.Response(200,stream=Slow())
            local_reader=local_writer=None
            start=asyncio.get_running_loop().time()
            try:
                async with VersionedStorageReader(self.receipt,self.token,'sb_publishable_offline',
                        enabled=True,mock_transport=httpx.MockTransport(transport)) as reader:
                    with self.assertRaisesRegex(VersionedReadError,'request_deadline'):
                        await reader.read(self.pin)
                self.assertLess(asyncio.get_running_loop().time()-start,5)
                await asyncio.wait_for(closed.wait(),1)
            finally:
                server.close();await server.wait_closed()
                for task in list(tasks): task.cancel()
                await asyncio.gather(*tasks,return_exceptions=True)

    async def test_reader_claims_are_scoped_fresh_and_not_service_role(self):
        for changes in ({'role':'service_role'},{'sub':'wrong'},{'iss':'https://other/auth/v1'},
                {'exp':True},{'exp':int(time.time())},{'app_metadata':{'tradebot_origin':'other'}}):
            async with VersionedStorageReader(self.receipt,self.token_for(**changes),'sb_publishable_offline',
                    enabled=True,mock_transport=httpx.MockTransport(lambda r:self.fail('network'))) as reader:
                with self.assertRaisesRegex(VersionedReadError,'reader_claims_invalid'): await reader.read(self.pin)

    async def test_secret_or_service_gateway_key_refused_before_request(self):
        for key in ('sb_secret_forbidden','service_role','legacy-opaque-key'):
            async with VersionedStorageReader(self.receipt,self.token,key,
                    enabled=True,mock_transport=httpx.MockTransport(lambda r:self.fail('network'))) as reader:
                with self.assertRaisesRegex(VersionedReadError,'publishable_key_required'):
                    await reader.read(self.pin)

    async def test_injected_arbitrary_network_client_not_supported(self):
        with self.assertRaisesRegex(VersionedReadError,'invalid_test_transport'):
            VersionedStorageReader(self.receipt,self.token,'sb_publishable_offline',mock_transport=object())


if __name__=='__main__': unittest.main()
