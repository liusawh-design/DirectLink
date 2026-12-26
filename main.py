import sys, asyncio, socket, webbrowser, ipaddress, time, tkinter as tk
from tkinter import ttk,messagebox
from PIL import ImageTk
import qrcode
from core import Host,addresses,local,Controls
if sys.platform=='win32':
    import ctypes
    ctypes.windll.user32.SetProcessDPIAware()

bg='#f3f6fb'
nav='#15203b'
blue='#355df5'
ink='#142443'
dim='#66758e'
white='#ffffff'
font='Microsoft YaHei UI' if sys.platform=='win32' else 'sans-serif'
def box(p,c=white,**kw):
    return tk.Frame(p,bg=c,**kw)
def label(p,t,n=10,c=ink,b=False,**kw):
    w=tk.Label(p,text=t,font=(font,n,'bold' if b else 'normal'),bg=p['bg'],fg=c,anchor='w',**kw)
    w.pack(anchor='w',pady=4)
    return w
def btn(p,t,fn,c=blue,f=white,side='left'):
    w=tk.Button(p,text=t,command=fn,font=(font,10,'bold'),bg=c,fg=f,relief='flat',bd=0,
                activebackground='#dae4ff',activeforeground=blue,cursor='hand2',padx=17,pady=10)
    w.pack(side=side,padx=(0,9),pady=6)
    return w
def row(p,c=None):
    w=box(p,c or p['bg'])
    w.pack(fill='x')
    return w

class App:
    def __init__(self):
        self.root=r=tk.Tk()
        r.title('DirectLink  ·  直连')
        r.configure(bg=bg)
        r.protocol('WM_DELETE_WINDOW',self.quit)
        self.done=False
        self.host=Host(self.draw)
        self.tab=0
        self.ip=tk.StringVar(value=addresses()[0])
        self.addr=tk.StringVar()
        self.fixed=tk.BooleanVar()
        self.auto=tk.BooleanVar()
        self.log=[]
        self.status=tk.StringVar()
        self.bar=box(r,nav,padx=16,pady=24)
        self.bar.pack(side='left',fill='y')
        label(self.bar,' ◈  DirectLink ',15,white,True)
        label(self.bar,'  设备管理',9,'#94a7ca').pack_configure(pady=(38,8))
        self.menu=[]
        for i,name in enumerate(['▣    我的设备','↗    远程协助','≡    连接记录']):
            w=btn(self.bar,name,lambda i=i:self.switch(i),nav,'#c2cdeb','top')
            w.pack_configure(fill='x')
            self.menu.append(w)
        label(self.bar,'  LAN   /   v0.1',9,'#93a7cd').pack_configure(side='bottom')
        self.main=box(r,bg,padx=30,pady=22,width=670,height=520)
        self.main.pack(side='left',fill='both',expand=True)
        self.draw()
        r.update_idletasks()
        r.minsize(max(840,r.winfo_reqwidth()),max(540,r.winfo_reqheight()))
    def quit(self):
        self.done=True
    def switch(self,i):
        self.tab=i
        self.draw()
    def card(self):
        w=box(self.main,padx=22,pady=16)
        w.pack(fill='both',pady=(14,0),expand=True)
        return w
    def draw(self):
        h=self.host
        s=h.session
        if s:
            self.tab=0
        for i,w in enumerate(self.menu):
            w.configure(bg=blue if self.tab==i else nav,state='disabled' if s and i else 'normal')
        for w in self.main.winfo_children():
            w.destroy()
        label(self.main,['我的设备','远程协助','连接记录'][self.tab],18,ink,True)
        if self.tab==1:
            label(self.main,'控制另一台运行 DirectLink 的电脑')
            a=self.card()
            label(a,'输入对方电脑显示的局域网 IP',13,b=True)
            tk.Entry(a,textvariable=self.addr,font=(font,15),relief='solid',bd=1).pack(fill='x',pady=16,ipady=8)
            btn(row(a),'打开连接页  →',self.connect)
            label(a,'手机也可以用系统相机扫描对方的二维码，在浏览器中打开。',10,dim)
            return
        if self.tab==2:
            label(self.main,'仅保留本次运行最近 8 次授权记录，退出即清空。',10,dim)
            a=self.card()
            for t in self.log or ['暂无连接记录']:
                label(a,t,11)
            return
        top=row(self.main)
        label(top,'此电脑   /   '+socket.gethostname()[:30],11,dim)
        a=self.card()
        if s:
            label(a,'●  '+s.ip,12,blue,True)
            if s.mode:
                label(a,'正在共享主屏幕',19,b=True)
                label(a,'对方可以操作鼠标和键盘' if s.controls else '对方只能观看',12)
                label(a,'请勿打开敏感内容。关闭本窗口也会结束共享。',10,dim)
            elif s.channel:
                label(a,'请核对双方屏幕上的确认码',14,b=True)
                label(a,s.code[:3]+'  '+s.code[3:],26,blue,True)
                label(a,'仅在确认对方身份且号码一致时授权。允许控制将开放鼠标和键盘。',10,dim)
            else:
                label(a,'正在建立直连…',15)
            w=row(a)
            if s.channel and not s.mode:
                btn(w,'仅观看',lambda:self.allow(s,'view'))
                btn(w,'允许控制',lambda:self.allow(s,'control'),nav)
            btn(w,'立即断开' if s.mode else '拒绝',h.stop,'#cf354b')
            self.root.deiconify()
            self.root.lift()
            return
        if not h.runner:
            label(a,'让手机或电脑连接本机',17,b=True)
            label(a,'在同一个可信 Wi-Fi 下扫码连接，无需账号。',11,dim)
            label(a,'选择本机的局域网地址',10,dim).pack_configure(pady=(24,4))
            ttk.Combobox(a,values=addresses(),textvariable=self.ip,state='readonly',font=(font,13)).pack(anchor='w',ipady=5)
            label(a,'127.0.0.1 仅供本机测试。多网卡时请选择与手机同网段的地址。',9,dim)
            def checkbox(title,var):
                tk.Checkbutton(a,text=title,variable=var,bg=white,fg=ink,font=(font,10),anchor='w').pack(anchor='w')
            checkbox('固定邀请码 · 断开后不变，关闭邀请后失效',self.fixed)
            checkbox('掉线自动重连 · 同一页面 60 秒内恢复原权限（同时启用固定码）',self.auto)
            btn(row(a),'开启邀请  →',lambda:asyncio.create_task(self.start()))
            label(a,'默认关闭共享，每次连接都需要你在此确认。',10,dim)
        else:
            url='http://'+h.endpoint
            code=qrcode.QRCode(box_size=5,border=3)
            code.add_data(url+'/#'+h.pin)
            self.qr=ImageTk.PhotoImage(code.make_image(fill_color=nav,back_color=white).convert('RGB'))
            tk.Label(a,image=self.qr,bg=white).pack(side='right',padx=8)
            label(a,'●  等待扫码连接',12,'#008567',True)
            label(a,'手机扫码，或在浏览器输入',10,dim)
            label(a,url,12,ink,True)
            label(a,'固定邀请码' if h.fixed else '一次性邀请码',10,dim)
            label(a,h.pin[:4]+' '+h.pin[4:],21,blue,True)
            label(a,'',10,dim,textvariable=self.status)
            b=row(a)
            btn(b,'换码',self.change_code)
            btn(b,'关闭邀请',lambda:asyncio.create_task(h.shutdown()),nav)
        label(self.main,h.info or '仅限可信局域网  ·  配对页面使用 HTTP，屏幕通道使用 WebRTC 加密',9,dim)
    def change_code(self):
        self.host.renew()
        self.host.info='邀请码已更新，原码已失效'
        self.draw()
    def connect(self):
        try:
            ip=str(ipaddress.IPv4Address(self.addr.get().strip()))
            if not local(ip):
                raise ValueError
            webbrowser.open('http://'+ip+':48620/')
        except ValueError:
            messagebox.showerror('地址错误','请输入局域网 IPv4 地址，例如 192.168.1.23')
    async def start(self):
        try:
            if self.host.runner:
                return
            self.host.auto=self.auto.get()
            self.host.fixed=self.fixed.get() or self.host.auto
            await self.host.start(self.ip.get())
        except OSError as e:
            messagebox.showerror('无法开启邀请','检查地址和端口 48620 是否可用。\n'+str(e))
    def allow(self,s,m):
        try:
            s.approve(m)
            self.log.insert(0,time.strftime('%H:%M:%S')+'     '+s.ip+'     '+('仅观看' if m=='view' else '允许控制'))
            self.log=self.log[:8]
        except Exception as e:
            messagebox.showerror('无法授权',str(e))
            self.host.stop()
    async def run(self):
        while not self.done:
            self.host.tick()
            self.status.set(('掉线自动恢复 · 60 秒' if self.host.auto else '关闭邀请或换码后失效') if self.host.fixed else '邀请码剩余 %d 秒'%max(0,self.host.expires-time.monotonic()))
            self.root.update()
            await asyncio.sleep(.018)
        await self.host.shutdown()
        self.root.destroy()

if __name__=='__main__':
    async def launch():
        app=App()
        if '--check' in sys.argv:
            app.root.withdraw()
            await app.host.start('127.0.0.1')
            Controls()
            app.root.update_idletasks()
            await app.host.shutdown()
            app.root.destroy()
        else:
            await app.run()
    asyncio.run(launch())
