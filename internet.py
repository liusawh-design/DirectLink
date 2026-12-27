"""One-time, attended internet sessions. No LAN listener or persistent room."""
import asyncio
import base64
import os
import secrets
import time

from aiohttp import ClientConnectionError, ClientSession, ClientTimeout
from aiortc import RTCIceServer
from aiortc.rtcicetransport import parse_stun_turn_uri
from cryptography.hazmat.primitives.ciphers.aead import AESGCM

PAGE = 'https://liusawh-design.github.io/DirectLink/connect-v1.html'
PIPE = 'https://ppng.io/'
STUN = 'stun:stun.cloudflare.com:3478'
MAX_WIRE = 65536


def ice_servers():
    servers = [RTCIceServer(STUN)]
    url, user, password = (os.environ.get('DIRECTLINK_TURN_' + key, '').strip()
                           for key in ('URL', 'USER', 'PASSWORD'))
    if url or user or password:
        if not (url.startswith(('turn:', 'turns:')) and user and password):
            raise ValueError('Incomplete TURN settings')
        try:
            uri = parse_stun_turn_uri(url)
            if (uri['transport'] not in ('udp', 'tcp') or
                    uri['scheme'] == 'turns' and uri['transport'] != 'tcp' or
                    not 0 < uri['port'] < 65536):
                raise ValueError
        except (ValueError, KeyError, TypeError) as exc:
            raise ValueError('Invalid TURN settings') from exc
        servers.append(RTCIceServer(url, username=user, credential=password))
    return servers


def encode(data):
    return base64.urlsafe_b64encode(data).rstrip(b'=').decode('ascii')


class Invitation:
    def __init__(self):
        self.servers = ice_servers()
        self.room = secrets.token_hex(16)
        self._key = AESGCM.generate_key(bit_length=256)
        self.until = time.monotonic() + 300
        self.task = None
        self.failure = 'wan_signal'

    @property
    def link(self):
        return f'{PAGE}#v1.{self.room}.{encode(self._key)}'

    def path(self, kind):
        return 'dl1-' + self.room + '-' + kind

    def seal(self, kind, sdp):
        nonce = secrets.token_bytes(12)
        body = AESGCM(self._key).encrypt(nonce, sdp.encode(), self.path(kind).encode())
        return encode(nonce + body)

    def open(self, kind, packet):
        if not 38 <= len(packet) <= MAX_WIRE:
            raise ValueError('Invalid size')
        raw = base64.b64decode(packet + b'=' * (-len(packet) % 4), altchars=b'-_', validate=True)
        return AESGCM(self._key).decrypt(raw[:12], raw[12:], self.path(kind).encode()).decode()

    def cancel(self):
        if self.task and self.task is not asyncio.current_task():
            self.task.cancel()

    async def receive(self, http):
        # Some proxies close idle HTTP requests before the five-minute expiry.
        url = PIPE + self.path('offer')
        for attempt in range(4):
            try:
                async with http.get(url, allow_redirects=False) as res:
                    if res.status != 200:
                        raise ValueError('Signaling unavailable')
                    data = bytearray()
                    async for chunk in res.content.iter_chunked(4096):
                        data.extend(chunk)
                        if len(data) > MAX_WIRE:
                            raise ValueError('Oversize offer')
                    return self.open('offer', bytes(data))
            except (OSError, asyncio.TimeoutError, ClientConnectionError):
                if attempt == 3:
                    raise
                await asyncio.sleep(1 + attempt)

    async def run(self, host):
        try:
            timeout = ClientTimeout(total=None, sock_connect=12, sock_read=95)
            async with ClientSession(timeout=timeout, auto_decompress=False) as http:
                async with asyncio.timeout(max(0, self.until - time.monotonic())):
                    sdp = await self.receive(http)
                if host.invitation is not self or time.monotonic() >= self.until:
                    raise TimeoutError
                async with asyncio.timeout(30):
                    self.failure = 'wan_failed'
                    answer = await host.answer('Internet', sdp, self.servers)
                    if host.invitation is not self:
                        return
                    has_relay = ' typ relay' in answer
                    has_host_route = ' typ srflx' in answer or has_relay
                    no_route = not has_host_route and ' typ srflx' not in sdp and ' typ relay' not in sdp
                    if len(self.servers)>1 and not has_relay:
                        route_error = 'wan_turn'
                    else:
                        route_error = 'wan_route' if no_route else 'wan_failed'
                    self.failure = 'wan_signal'
                    packet = self.seal('answer', answer)
                    async with http.post(PIPE + self.path('answer'), data=packet,
                                         allow_redirects=False) as res:
                        if res.status != 200:
                            raise ValueError('Answer not delivered')
                        self.failure = route_error
                        async for _ in res.content.iter_chunked(1024):
                            pass
        except Exception:
            # Never log a signaling URL, SDP, key or TURN credentials.
            if host.invitation is self and not (host.session and host.session.channel):
                host.stop('wan_expired' if time.monotonic() >= self.until else self.failure)
