"""Best-effort PP display snapshots. The Unix datagram never acknowledges a write."""
import asyncio
import json
import os
from pathlib import Path
import socket
import stat

SOCKET_PATH = '/run/quote-display/live.sock'


def enabled(settings):
    return (settings.environment == 'preprod' and settings.data_mode == 'pp_live'
            and os.environ.get('TRADEBOT_PP_QUOTE_DISPLAY') == '1')


class DisplaySender:
    def __init__(self, origin, path=SOCKET_PATH):
        self.origin = origin
        self.path = path
        self.socket = socket.socket(socket.AF_UNIX, socket.SOCK_DGRAM)
        self.socket.setblocking(False)

    def send(self, snapshot):
        body = json.dumps({'origin': self.origin, **snapshot}, separators=(',', ':')).encode()
        if len(body) <= 8192:
            try:
                self.socket.sendto(body, self.path)
            except OSError:
                # API restarts and a full display buffer must never hold the writer.
                pass


async def receive(state, path=SOCKET_PATH):
    endpoint = Path(path)
    if endpoint.exists() and stat.S_ISSOCK(endpoint.stat().st_mode):
        endpoint.unlink()
    with socket.socket(socket.AF_UNIX, socket.SOCK_DGRAM) as receiver:
        receiver.bind(path)
        os.chmod(path, 0o600)
        receiver.setblocking(False)
        try:
            while True:
                data = await asyncio.get_running_loop().sock_recv(receiver, 8193)
                if len(data) <= 8192:
                    try:
                        packet = json.loads(data)
                        if packet['origin'] == state.settings.origin_id:
                            if packet.get('type') == 'source_health':
                                from .benchmark_telemetry import ORIGIN, valid_counts
                                if (packet['origin'] == ORIGIN and state.health_session
                                        and packet.get('session') == state.health_session
                                        and valid_counts(packet.get('counts'))):
                                    from .feed_controls import COMPONENTS
                                    pending = packet.get('unconfirmed_components', [])
                                    allowed = {part for group in COMPONENTS.values() for part in group}
                                    if (isinstance(pending, list) and len(pending) <= len(allowed)
                                            and all(isinstance(part,str) and part in allowed for part in pending)):
                                        state.source_health = {'session': state.health_session, 'observed_at': state.clock().timestamp(),
                                                               'counts': packet['counts'], 'unconfirmed_components': pending}
                            elif packet.get('type') == 'robinhood_reference':
                                state.publish_robinhood(packet['reference'])
                            else:
                                state.display(packet)
                    except (UnicodeDecodeError, ValueError, TypeError, KeyError):
                        continue
        finally:
            endpoint.unlink(missing_ok=True)
