import asyncio, secrets, json, time, socket, ipaddress
from pathlib import Path
import ifaddr
from aiohttp import web
from aiortc import RTCPeerConnection, RTCConfiguration, RTCSessionDescription, VideoStreamTrack
from av import VideoFrame
from PIL import ImageGrab, Image

def local(ip):
    return any(ipaddress.ip_address(ip) in ipaddress.ip_network(n) for n in
               ('10.0.0.0/8','172.16.0.0/12','192.168.0.0/16','127.0.0.0/8'))

def addresses():
    return list(dict.fromkeys([i.ip for a in ifaddr.get_adapters() for i in a.ips
                              if i.is_IPv4 and local(i.ip) and not i.ip.startswith('127.')]+['127.0.0.1']))

class Desktop(VideoStreamTrack):
    def __init__(self, session):
        super().__init__()
        self.s = session
        self.last = 0
    def grab(self):
        image = ImageGrab.grab().convert('RGB')
        self.s.size = image.size
        image.thumbnail((self.s.width, self.s.width), Image.Resampling.BILINEAR)
        w,h = image.size
        return VideoFrame.from_image(image.crop((0,0,w-w%2,h-h%2)))
    async def recv(self):
        await self.s.ready.wait()
        await asyncio.sleep(max(0,self.last + 1/15 - time.monotonic()))
        self.last = time.monotonic()
        if not self.s.mode:
            raise asyncio.CancelledError
        try:
            frame = await asyncio.to_thread(self.grab)
        except Exception:
            self.s.host.stop('屏幕采集失败，请检查录屏权限')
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
        elif k=='wheel':
            self.mouse.scroll(0,max(-5,min(5,int(d['v']))))
        elif k=='text':
            self.kb.type(''.join(c for c in str(d['v'])[:100] if c.isprintable()))
        elif k=='key':
            v=d['v']
            if v in ('enter','backspace','tab','esc','left','right','up','down','delete','space'):
                self.kb.tap(getattr(self.keys,v))
            elif v in ('c','v','a','z','s','x'):
                import sys
                with self.kb.pressed(self.keys.cmd if sys.platform=='darwin' else self.keys.ctrl):
                    self.kb.tap(v)

class Session:
    def __init__(self,host,ip):
        self.host,self.ip = host,ip
        self.pc = RTCPeerConnection(RTCConfiguration(iceServers=[]))
        self.ready = asyncio.Event()
        self.mode = self.channel = self.controls = self.size = None
        self.width = 1280
        self.token = secrets.token_urlsafe(32)
        self.code = '%06d'%secrets.randbelow(1000000)
        self.deadline = time.monotonic()+25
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
    def approve(self,mode):
        if not self.channel or self.mode or self.host.session is not self:
            return
        if mode=='control':
            self.controls = Controls()
        self.host.saved=None
        self.mode=mode
        self.deadline=time.monotonic()+20
        self.channel.send(json.dumps(dict(mode=mode, token=self.token if self.host.auto else '')))
        self.ready.set()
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
                    self.approve(saved[2])
                else:
                    self.host.stop('恢复已过期，请重新连接')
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
    def __init__(self,changed):
        self.changed=changed
        self.runner=self.session=None
        self.info=''
        self.fixed=self.auto=False
        self.saved=None
        self.failures=[]
        self.renew()
    def renew(self):
        self.pin='%08d'%secrets.randbelow(100000000)
        self.saved=None
        self.expires=float("inf") if self.fixed else time.monotonic()+300
    def lost(self):
        s=self.session
        if s and s.mode and self.auto and self.fixed:
            self.saved=(s.ip,s.token,s.mode,time.monotonic()+60)
            self.stop('短暂掉线，60 秒内可自动恢复。换码可立即取消。',True)
        else:
            self.stop()
    def stop(self,info=None,keep=False):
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
        self.info=info if info is not None else ('已断开，固定邀请码不变' if self.fixed else '已断开，邀请码已更新')
        self.changed()
    async def offer(self,r):
        if not local(r.remote) or r.host!=self.endpoint or r.headers.get('Origin')!='http://'+self.endpoint or r.content_type!='application/json':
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
        s=self.session=Session(self,r.remote)
        self.changed()
        try:
            await s.pc.setRemoteDescription(RTCSessionDescription(data['sdp'],'offer'))
            s.pc.addTrack(Desktop(s))
            await s.pc.setLocalDescription(await s.pc.createAnswer())
            return web.json_response(dict(sdp=s.pc.localDescription.sdp,type='answer'))
        except Exception:
            if self.session is s:
                self.stop('连接失败，请重新扫码')
            raise web.HTTPBadRequest()
    async def start(self,ip,port=48620):
        async def page(r):
            if not local(r.remote) or r.host!=self.endpoint:
                raise web.HTTPForbidden()
            return web.Response(text=Path(__file__).with_name('client.html').read_text(encoding='utf8'),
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
        self.endpoint=f'{ip}:{port}'
        self.runner=runner
        self.renew()
        self.info=''
        self.changed()
    async def shutdown(self):
        runner,self.runner=self.runner,None
        self.stop('')
        if runner:
            await runner.cleanup()
    def tick(self):
        now=time.monotonic()
        if self.saved and now>=self.saved[3]:
            self.saved=None
            self.info='自动恢复已过期'
            self.changed()
        if self.session and now>self.session.deadline:
            self.lost()
        elif not self.session and now>=self.expires:
            self.renew()
            self.changed()
