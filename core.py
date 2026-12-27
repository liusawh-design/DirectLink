import asyncio, secrets, json, time, socket, ipaddress
from i18n import client_page
from internet import Invitation
import ifaddr
from aiohttp import web
from aiortc import RTCPeerConnection, RTCConfiguration, RTCSessionDescription, VideoStreamTrack
from av import VideoFrame
from PIL import ImageGrab, Image

def local(ip):
    return any(ipaddress.ip_address(ip) in ipaddress.ip_network(n) for n in
               ('10.0.0.0/8','172.16.0.0/12','192.168.0.0/16','127.0.0.0/8'))

def tail_ip(ip):
    try:
        return ipaddress.IPv4Address(ip) in ipaddress.IPv4Network('100.64.0.0/10')
    except ValueError:
        return False


def tail_addresses():
    """Never treat a carrier's shared address range as a normal LAN."""
    result=[]
    names={'tailscale','tailscale tunnel','tailscale0'}
    for adapter in ifaddr.get_adapters():
        for entry in adapter.ips:
            labels=(adapter.nice_name,getattr(entry,'nice_name',''))
            if (entry.is_IPv4 and tail_ip(entry.ip) and
                    any((label or '').strip().casefold() in names for label in labels)):
                result.append(entry.ip)
    return sorted(set(result))


def adapters():
    """Prefer physical LAN adapters, retaining manual choice for VPN/tunnel users."""
    ranked=[]
    for a in ifaddr.get_adapters():
        name=a.nice_name or a.name
        virtual=any(word in name.casefold() for word in (
            'virtual','vmware','wsl','hyper-v','vpn','tunnel','wireguard','tailscale','bluetooth','tap-','tun-'))
        for entry in a.ips:
            if entry.is_IPv4 and local(entry.ip) and not entry.ip.startswith('127.'):
                ranked.append((virtual,entry.ip,name))
    entries={}
    for _,ip,name in sorted(ranked,key=lambda item:item[0]):
        entries.setdefault(ip,name)
    entries['127.0.0.1']=''
    return entries

def addresses():
    return list(adapters())

class Desktop(VideoStreamTrack):
    def __init__(self, session):
        super().__init__()
        self.s = session
        self.last = 0
    def grab(self):
        image = ImageGrab.grab()
        if image.mode != 'RGB':
            image = image.convert('RGB')
        self.s.size = image.size
        image.thumbnail((self.s.width, self.s.width), Image.Resampling.BILINEAR)
        w,h = image.size
        if w%2 or h%2:
            image = image.crop((0,0,w-w%2,h-h%2))
        return VideoFrame.from_image(image)
    async def recv(self):
        await self.s.ready.wait()
        await asyncio.sleep(max(0,self.last + 1/15 - time.monotonic()))
        self.last = time.monotonic()
        if not self.s.mode:
            raise asyncio.CancelledError
        try:
            frame = await asyncio.to_thread(self.grab)
        except Exception:
            self.s.host.stop('capture_error')
            raise
        frame.pts = int(self.last * 90000)
        from fractions import Fraction
        frame.time_base = Fraction(1,90000)
        return frame

class Controls:
    def __init__(self):
        from pynput import mouse, keyboard
        self.mouse, self.kb = mouse.Controller(), keyboard.Controller()
        self.buttons, self.keys = mouse.Button, keyboard.Key
        self.held = False
    def release(self):
        if self.held:
            self.mouse.release(self.buttons.left)
            self.held = False
    def apply(self,d,size):
        k = d['k']
        if k in ('move','click','right','down','up','double') and size:
            self.mouse.position = tuple(round((n-1)*min(1,max(0,float(d[a])))) for a,n in zip('xy',size))
            if k == 'down' and not self.held:
                self.mouse.press(self.buttons.left)
                self.held = True
            elif k == 'up':
                self.release()
            elif k in ('click','right','double'):
                self.mouse.click(self.buttons.right if k=='right' else self.buttons.left,2 if k=='double' else 1)
        elif k=='release':
            self.release()
        elif k=='media':
            v=d['v']
            if v in ('play_pause','volume_up','volume_down','volume_mute'):
                key=getattr(self.keys,'media_'+v,None)
                if key is not None:
                    self.kb.tap(key)
        elif k=='wheel':
            self.mouse.scroll(0,max(-5,min(5,int(d['v']))))
        elif k=='text':
            self.kb.type(''.join(c for c in str(d['v'])[:100] if c.isprintable()))
        elif k=='key':
            v=d['v']
            if v in ('enter','backspace','tab','esc','left','right','up','down','delete','space','page_up','page_down'):
                self.kb.tap(getattr(self.keys,v))
            elif v in ('c','v','a','z','s','x'):
                import sys
                with self.kb.pressed(self.keys.cmd if sys.platform=='darwin' else self.keys.ctrl):
                    self.kb.tap(v)

class Session:
    def __init__(self,host,ip,servers=None):
        self.host,self.ip = host,ip
        self.pc = RTCPeerConnection(RTCConfiguration(iceServers=servers or []))
        self.ready = asyncio.Event()
        self.mode = self.channel = self.controls = self.size = None
        self.resumed = False
        self.width = 1280
        self.token = secrets.token_urlsafe(32)
        self.code = '%06d'%secrets.randbelow(1000000)
        self.deadline = time.monotonic()+(50 if servers else 25)
        @self.pc.on('connectionstatechange')
        def state():
            if self.pc.connectionState in ('failed','closed','disconnected') and host.session is self:
                host.lost()
        @self.pc.on('datachannel')
        def opened(ch):
            if self.channel or host.session is not self:
                ch.close()
                return
            self.channel = ch
            ch.send(json.dumps(dict(code=self.code)))
            self.deadline = time.monotonic()+60
            host.changed()
            ch.on('message',self.message)
            @ch.on('close')
            def closed():
                if host.session is self:
                    host.lost()
    def approve(self,mode,resumed=False):
        if mode not in ('view','control') or not self.channel or self.mode or self.host.session is not self:
            return
        if mode=='control':
            self.controls = Controls()
        self.host.saved=None
        self.resumed=resumed
        self.mode=mode
        self.deadline=time.monotonic()+20
        self.channel.send(json.dumps(dict(mode=mode, token=self.token if self.host.auto else '')))
        self.ready.set()
        self.host.record(self.ip,mode,resumed)
        self.host.changed()
    def revoke(self):
        """Local-only downgrade. Ignore queued input before publishing the new mode."""
        if self.host.session is not self or self.mode!='control':
            return
        controls,self.controls=self.controls,None
        self.mode='view'
        self.host.saved=None
        self.host.record(self.ip,'revoked',False)
        try:
            controls.release()
            self.channel.send(json.dumps(dict(mode='view',token=self.token if self.host.auto else '')))
        except Exception:
            self.host.stop()
            return
        self.host.changed()
    def message(self,raw):
        if self.host.session is not self or not isinstance(raw,str) or len(raw)>1024:
            return
        try:
            d=json.loads(raw)
            if d['k']=='bye':
                self.host.stop()
            elif d['k']=='resume' and not self.mode:
                saved=self.host.saved
                if saved and self.ip==saved[0] and time.monotonic()<saved[3] and d.get('token')==saved[1]:
                    self.approve(saved[2],resumed=True)
                else:
                    self.host.stop('expired')
            elif self.mode:
                if d['k']=='ping':
                    self.deadline=time.monotonic()+20
                    self.channel.send(raw)
                elif d['k']=='width' and d['v'] in (854,1280,1920):
                    self.width=d['v']
                elif self.controls:
                    self.controls.apply(d,self.size)
        except (ValueError,TypeError,KeyError,OverflowError):
            return

class Host:
    def __init__(self,changed,record=None):
        self.record=record or (lambda ip,mode,resumed:None)
        self.tail=None
        self.starting=False
        self.page_seen=False
        self.changed=changed
        self.runner=self.session=self.invitation=None
        self.info=''
        self.fixed=self.auto=False
        self.saved=None
        self.failures=[]
        self.renew()
    def renew(self):
        self.pin='%08d'%secrets.randbelow(100000000)
        self.saved=None
        self.expires=float("inf") if self.fixed else time.monotonic()+300
    def cancel_restore(self):
        if self.saved:
            self.saved=None
            self.info='cancelled'
            self.changed()
    def lost(self):
        s=self.session
        if s and s.mode and self.auto and self.fixed:
            self.saved=(s.ip,s.token,s.mode,time.monotonic()+60)
            self.stop('lost',True)
        else:
            self.stop(getattr(self.invitation,'failure','wan_failed') if self.invitation and s and not s.mode else None)
    def stop(self,info=None,keep=False):
        invite,self.invitation=self.invitation,None
        if invite:
            invite.cancel()
            if info is None:
                info='wan_ended'
        s,self.session=self.session,None
        if s:
            s.mode=None
            s.ready.set()
            if s.controls:
                s.controls.release()
            asyncio.create_task(s.pc.close())
        if not keep:
            self.saved=None
        if not self.fixed:
            self.renew()
        self.info=info if info is not None else ('kept' if self.fixed else 'rotated')
        self.changed()
    def allowed_peer(self,remote):
        if self.tail:
            return tail_ip(remote) and self.tail in tail_addresses()
        return bool(remote) and local(remote)

    async def offer(self,r):
        if not self.allowed_peer(r.remote) or r.host!=self.endpoint or r.headers.get('Origin')!='http://'+self.endpoint or r.content_type!='application/json':
            raise web.HTTPForbidden()
        data=await r.json()
        now=time.monotonic()
        self.failures=[t for t in self.failures if t>now-60]
        if len(self.failures)>=6:
            raise web.HTTPTooManyRequests()
        if not isinstance(data,dict) or now>=self.expires or data.get('pin')!=self.pin:
            self.failures.append(now)
            raise web.HTTPUnauthorized()
        if data.get('resume') and not self.saved and not self.session:
            raise web.HTTPGone()
        if self.session:
            raise web.HTTPConflict()
        try:
            answer=await self.answer(r.remote,data['sdp'])
            return web.json_response(dict(sdp=answer,type='answer'))
        except Exception:
            raise web.HTTPBadRequest()

    async def answer(self,peer,sdp,servers=None):
        if self.session or bool(servers)!=bool(self.invitation):
            raise ValueError('Session unavailable')
        s=self.session=Session(self,peer,servers)
        self.changed()
        try:
            await s.pc.setRemoteDescription(RTCSessionDescription(sdp,'offer'))
            s.pc.addTrack(Desktop(s))
            await s.pc.setLocalDescription(await s.pc.createAnswer())
            return s.pc.localDescription.sdp
        except BaseException:
            if self.session is s:
                self.stop('wan_failed' if servers else 'failed')
            raise

    def invite_online(self):
        if self.starting or self.runner or self.session or self.invitation:
            raise RuntimeError('Busy')
        invite=self.invitation=Invitation()
        self.fixed=self.auto=False
        self.saved=None
        self.info=''
        invite.task=asyncio.create_task(invite.run(self))
        self.changed()

    async def start(self,ip,port=48620,*,tail=False):
        if self.starting or self.runner or self.invitation or self.session:
            raise RuntimeError('Busy')
        if tail:
            if ip not in tail_addresses():
                raise OSError('Tailscale adapter unavailable')
            self.auto=self.fixed=False
        elif not local(ip):
            raise OSError('Private LAN address required')
        self.starting=True
        try:
            await self._listen(ip,port,tail)
        finally:
            self.starting=False

    async def _listen(self,ip,port,tail):
        async def page(r):
            if not self.allowed_peer(r.remote) or r.host!=self.endpoint:
                raise web.HTTPForbidden()
            self.page_seen=True
            return web.Response(text=client_page(tail=tail),
                content_type='text/html',headers={'Cache-Control':'no-store','X-Frame-Options':'DENY','Referrer-Policy':'no-referrer'})
        app=web.Application(client_max_size=65536)
        app.router.add_get('/',page)
        app.router.add_post('/offer',self.offer)
        runner=web.AppRunner(app,access_log=None)
        await runner.setup()
        try:
            await web.TCPSite(runner,ip,port).start()
        except OSError:
            await runner.cleanup()
            raise
        self.tail=ip if tail else None
        self.endpoint=f'{ip}:{port}'
        self.runner=runner
        self.page_seen=False
        self.renew()
        self.info=''
        self.changed()
    async def shutdown(self):
        invite=self.invitation
        self.tail=None
        runner,self.runner=self.runner,None
        self.stop('')
        if invite and invite.task:
            await asyncio.gather(invite.task,return_exceptions=True)
        if runner:
            await runner.cleanup()
    def tick(self):
        now=time.monotonic()
        if self.saved and now>=self.saved[3]:
            self.saved=None
            self.info='timeout'
            self.changed()
        if self.session and now>self.session.deadline:
            self.lost()
        elif self.invitation:
            if not self.session and now>=self.invitation.until:
                self.stop('wan_expired')
        elif not self.session and now>=self.expires:
            self.renew()
            self.changed()
