"""Real Chromium, native EventSource and a loopback-only market rollover fixture."""
from collections import Counter
from datetime import datetime, timedelta, timezone
from http.server import BaseHTTPRequestHandler, ThreadingHTTPServer
import importlib.util
import json
import os
from pathlib import Path
import shutil
import threading
import time
import unittest


@unittest.skipUnless(importlib.util.find_spec('playwright'), 'requires Playwright and Chromium')
class DashboardVisibilityBrowserTests(unittest.TestCase):
    def test_hidden_tab_releases_stream_and_resumes_with_current_market(self):
        from playwright.sync_api import expect, sync_playwright
        html = (Path(__file__).resolve().parents[1]/'postgres/dashboard.html').read_bytes()
        now = datetime.now(timezone.utc)
        def snapshot(market, target, received, saved, archived):
            return dict(environment='preprod',data_mode='pp_live',origin_id='pp-live-generated-fixture',
                        generated_at=datetime.now(timezone.utc).isoformat(),revision=received,
                        collector={'enabled':True},feeds={},quote_counts=dict(received=received,saved=saved,archived=archived,duplicates=0),
                        market=dict(id=market,slug=market,start=now.isoformat(),end=(now+timedelta(minutes=15)).isoformat(),
                                    active=True,status='open',target_usd=target))
        current = [snapshot('fixture-first','90000',40,39,37)]
        requests = Counter()
        closed = threading.Event()
        shutdown = threading.Event()
        class Fixture(BaseHTTPRequestHandler):
            def log_message(self,*args): pass
            def do_GET(self):
                path=self.path.partition('?')[0]
                requests[path]+=1
                self.send_response(200)
                if path=='/events':
                    self.send_header('Content-Type','text/event-stream')
                    self.end_headers()
                    try:
                        while not shutdown.is_set():
                            self.wfile.write(b'data: '+json.dumps(current[0]).encode()+b'\n\n')
                            self.wfile.flush()
                            if shutdown.wait(.12):break
                    except (BrokenPipeError,ConnectionResetError):
                        closed.set()
                    return
                if path=='/dashboard':
                    body=html;ctype='text/html'
                else:
                    body=json.dumps(current[0] if path=='/state/current' else {'points':[]}).encode()
                    ctype='application/json'
                self.send_header('Content-Type',ctype)
                self.send_header('Content-Length',str(len(body)))
                self.end_headers()
                self.wfile.write(body)

        with sync_playwright() as playwright:
            options=[os.environ.get('CHROME_BIN'),shutil.which('chromium'),shutil.which('google-chrome'),
                     '/Applications/Google Chrome.app/Contents/MacOS/Google Chrome',playwright.chromium.executable_path]
            chrome=next((p for p in options if p and Path(p).is_file()),None)
            if chrome is None:self.skipTest('requires an installed Chromium browser')
            browser=playwright.chromium.launch(executable_path=chrome)
            with ThreadingHTTPServer(('127.0.0.1',0),Fixture) as server:
                worker=threading.Thread(daemon=True,target=server.serve_forever)
                worker.start()
                try:
                    page=browser.new_page()
                    # Headless Chromium has no OS tab strip. Set the visibility signal
                    # explicitly; the requests and EventSource are native Chromium.
                    page.add_init_script("""
                        let hiddenForTest = false;
                        Object.defineProperty(document,'hidden',{get:()=>hiddenForTest});
                        window.visibilityForTest=value=>{
                          hiddenForTest=value; document.dispatchEvent(new Event('visibilitychange'));
                        };
                        const Original=window.EventSource; window.testStreams=[];
                        window.EventSource=class extends Original {
                          constructor(url){super(url);window.testStreams.push(this);}
                        };
                    """)
                    page.goto(f'http://127.0.0.1:{server.server_address[1]}/dashboard',wait_until='domcontentloaded')
                    expect(page.locator('#market-slug')).to_have_text('fixture-first')
                    page.wait_for_function('window.testStreams[0]?.readyState===1')
                    page.evaluate('visibilityForTest(true)')
                    self.assertTrue(closed.wait(2),'server still has the hidden SSE subscriber')
                    self.assertEqual(page.evaluate('testStreams[0].readyState'),2)
                    before = requests.copy()
                    next_market = snapshot('fixture-next',None,43,39,37)
                    late_tick = (now-timedelta(seconds=45)).isoformat()
                    next_market['coinbase'] = {'price_usd':'90007','source_time':late_tick,'received_at':late_tick,
                                               'event_id':'fixture-old-reference'}
                    current[0] = next_market
                    # Cross the client's 5s HTTP fallback interval while hidden.
                    page.wait_for_timeout(5200)
                    self.assertEqual(requests,before)
                    page.evaluate('visibilityForTest(false)')
                    page.wait_for_function('window.testStreams[1]?.readyState===1')
                    expect(page.locator('#market-slug')).to_have_text('fixture-next')
                    expect(page.locator('#target')).to_have_text('Pending')
                    expect(page.locator('#quote-progress')).to_contain_text('Saved 39 · Archived 37')
                    expect(page.locator('#quote-progress')).to_contain_text('awaiting local commit')
                    expect(page.locator('#live-reference-age')).to_contain_text('STALE stream tick')
                    # The visible stream can publish an unsaved book without a DB refresh.
                    quote_at = datetime.now(timezone.utc).isoformat()
                    current[0] = dict(next_market,generated_at=quote_at,polymarket={
                        'market_id':'fixture-next','event_id':'socket-quote','received_at':quote_at,'source_time':quote_at,
                        'best_bid':'0.61','best_ask':'0.63','provenance':{'feed':'polymarket_us_websocket'}})
                    expect(page.locator('#market-up')).to_contain_text('61',timeout=5000)
                    expect(page.locator('#quote-progress')).to_contain_text('Saved 39 · Archived 37')
                    # A callback already queued from the closed source must not rewind
                    # the market, even if its generated_at would pass ordinary ordering.
                    late = snapshot('late-old-market','88888',99,99,99)
                    late['generated_at']=(datetime.now(timezone.utc)+timedelta(days=1)).isoformat()
                    page.evaluate('(s)=>testStreams[0].onmessage({data:JSON.stringify(s)})',late)
                    expect(page.locator('#market-slug')).to_have_text('fixture-next')
                    expect(page.locator('#target')).to_have_text('Pending')
                    page.evaluate('visibilityForTest(false)')
                    self.assertEqual(page.evaluate('testStreams.length'),2)
                    page.close()
                finally:
                    shutdown.set()
                    browser.close()
                    server.shutdown()
                    worker.join(2)
