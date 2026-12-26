import sys, asyncio, socket, webbrowser, ipaddress, time, tkinter as tk
from tkinter import ttk,messagebox
from PIL import ImageTk
import qrcode
from i18n import CATALOGS, LANGUAGES, load_language, save_language
from core import Host,addresses,adapters,local,Controls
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
    w=tk.Label(p,text=t,font=(font,n,'bold' if b else 'normal'),bg=p['bg'],fg=c,anchor='w',justify='left',wraplength=560,**kw)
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
        self.lang=load_language()
        r.configure(bg=bg)
        r.protocol('WM_DELETE_WINDOW',self.quit)
        self.done=False
        self.host=Host(self.draw,self.record)
        self.tab=0
        self.ip=tk.StringVar(value=addresses()[0])
        self.addr=tk.StringVar()
        self.fixed=tk.BooleanVar()
        self.auto=tk.BooleanVar()
        self.fixed_before_auto=False
        self.log=[]
        self.status=tk.StringVar()
        self.bar=box(r,nav,padx=16,pady=24)
        self.bar.pack(side='left',fill='y')
        label(self.bar,' ◈  DirectLink ',15,white,True)
        self.heading=label(self.bar,'',9,'#94a7ca')
        self.heading.pack_configure(pady=(38,8))
        self.menu=[]
        for i,name in enumerate(('home','assist','history')):
            w=btn(self.bar,name,lambda i=i:self.switch(i),nav,'#c2cdeb','top')
            w.pack_configure(fill='x')
            self.menu.append(w)
        label(self.bar,'  LAN   /   v0.3.0',9,'#93a7cd').pack_configure(side='bottom')
        self.selector=ttk.Combobox(self.bar,values=list(LANGUAGES.values()),state='readonly',width=14,font=(font,11))
        self.selector.set(LANGUAGES[self.lang])
        self.selector.pack(side='bottom',fill='x',pady=8)
        self.selector.bind('<<ComboboxSelected>>',self.select_language)
        self.lang_label=label(self.bar,'',9,'#c2cdeb')
        self.lang_label.pack_configure(side='bottom')
        self.main=box(r,bg,padx=30,pady=22,width=670,height=520)
        self.main.pack(side='left',fill='both',expand=True)
        self.draw()
    def t(self,key):
        return CATALOGS[self.lang]['host'][key]
    def select_language(self,event):
        self.lang=list(LANGUAGES)[self.selector.current()]
        save_language(self.lang)
        self.draw()
    def record(self,ip,mode,resumed):
        self.log.insert(0,(time.strftime('%H:%M:%S'),ip,mode,resumed))
        del self.log[8:]
    def link_options(self):
        if self.auto.get():
            self.fixed_before_auto=self.fixed.get()
            self.fixed.set(True)
        else:
            self.fixed.set(self.fixed_before_auto)
        self.draw()
    def help_key(self):
        ip=self.host.endpoint.split(':')[0]
        if ip.startswith('127.'):
            return 'help_local'
        if ip not in addresses():
            return 'help_changed'
        return 'help_seen' if self.host.page_seen else 'help_waiting'
    def show_help(self):
        messagebox.showinfo(self.t('help'),self.t(self.help_key()))
    def update_status(self):
        h=self.host
        value=(self.t('restore' if h.auto else 'until') if h.fixed else
               self.t('remaining').format(seconds=max(0,int(h.expires-time.monotonic()))))
        if h.session and not h.session.mode:
            value=self.t('confirm_left').format(seconds=max(0,int(h.session.deadline-time.monotonic())))
        elif h.saved:
            value=self.t('recovering').format(mode=self.t(h.saved[2]),seconds=max(0,int(h.saved[3]-time.monotonic())))
        if value!=self.status.get():
            self.status.set(value)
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
        self.root.title(self.t('title'))
        self.heading.configure(text='  '+self.t('devices'))
        self.lang_label.configure(text=self.t('language'))
        for button,icon,key in zip(self.menu,'▣↗≡',('home','assist','history')):
            button.configure(text=icon+'   '+self.t(key))
        self.update_status()
        self.draw_content()
        self.root.update_idletasks()
        self.root.minsize(max(840,self.root.winfo_reqwidth()),max(540,self.root.winfo_reqheight()))
    def draw_content(self):
        h=self.host
        s=h.session
        if s:
            self.tab=0
        for i,w in enumerate(self.menu):
            w.configure(bg=blue if self.tab==i else nav,state='disabled' if s and i else 'normal')
        for w in self.main.winfo_children():
            w.destroy()
        label(self.main,[self.t('home'),self.t('assist'),self.t('history')][self.tab],18,ink,True)
        if self.tab==1:
            label(self.main,self.t('other'))
            a=self.card()
            label(a,self.t('enter_ip'),13,b=True)
            tk.Entry(a,textvariable=self.addr,font=(font,15),relief='solid',bd=1).pack(fill='x',pady=16,ipady=8)
            btn(row(a),self.t('open_page'),self.connect)
            label(a,self.t('scan_help'),10,dim)
            return
        if self.tab==2:
            label(self.main,self.t('history_hint'),10,dim)
            a=self.card()
            if not self.log:
                label(a,self.t('empty'),11)
            for stamp,ip,mode,resumed in self.log:
                event=(self.t('resumed')+' · ' if resumed else '')+self.t(mode)
                label(a,f'{stamp}     {ip}     {event}',10)
            return
        top=row(self.main)
        label(top,self.t('pc')+socket.gethostname()[:30],11,dim)
        a=self.card()
        if s:
            label(a,'●  '+s.ip,12,blue,True)
            if s.mode:
                if s.resumed:
                    label(a,self.t('resumed'),10,'#008567',True)
                label(a,self.t('sharing'),19,b=True)
                label(a,self.t('can_control') if s.controls else self.t('only_view'),12)
                label(a,self.t('private'),10,dim)
            elif s.channel:
                label(a,self.t('compare'),14,b=True)
                label(a,s.code[:3]+'  '+s.code[3:],26,blue,True)
                label(a,self.t('approve_hint'),10,dim)
                label(a,'',10,dim,textvariable=self.status)
            else:
                label(a,self.t('connecting'),15)
            w=row(a)
            if s.channel and not s.mode:
                btn(w,self.t('view'),lambda:self.allow(s,'view'))
                btn(w,self.t('control'),lambda:self.allow(s,'control'),nav)
            if s.mode=='control':
                btn(w,self.t('revoke'),s.revoke,nav)
            btn(w,self.t('disconnect') if s.mode else self.t('reject'),h.stop,'#cf354b')
            self.root.deiconify()
            self.root.lift()
            return
        if not h.runner:
            label(a,self.t('invite'),17,b=True)
            label(a,self.t('wifi'),11,dim)
            label(a,self.t('address'),10,dim).pack_configure(pady=(24,4))
            choices=adapters()
            ips=list(choices)
            if self.ip.get() not in choices:
                self.ip.set(ips[0])
            items=[]
            for idx,(ip,name) in enumerate(choices.items()):
                prefix=self.t('preferred')+' · ' if idx==0 and name else ''
                items.append(f'{prefix}{ip}  /  {name or self.t("local_test")}')
            network=row(a)
            selector=ttk.Combobox(network,values=items,state='readonly',font=(font,11),width=43)
            selector.current(ips.index(self.ip.get()))
            selector.pack(side='left',ipady=5,fill='x',expand=True,padx=(0,8))
            selector.bind('<<ComboboxSelected>>',lambda e:self.ip.set(ips[selector.current()]))
            def refresh():
                self.ip.set(addresses()[0])
                self.draw()
            btn(network,self.t('refresh'),refresh,nav)
            label(a,self.t('loopback' if len(ips)>1 else 'no_lan'),9,dim)
            def checkbox(title,var,**options):
                tk.Checkbutton(a,text=title,variable=var,bg=white,fg=ink,font=(font,10),anchor='w',wraplength=530,justify='left',**options).pack(anchor='w')
            checkbox(self.t('fixed'),self.fixed,state='disabled' if self.auto.get() else 'normal')
            checkbox(self.t('auto'),self.auto,command=self.link_options)
            btn(row(a),self.t('start'),lambda:asyncio.create_task(self.start()))
            label(a,self.t('default'),10,dim)
        else:
            url='http://'+h.endpoint
            code=qrcode.QRCode(box_size=5,border=4)
            code.add_data(url+'/#'+h.pin)
            self.qr=ImageTk.PhotoImage(code.make_image(fill_color=nav,back_color=white).convert('RGB'))
            testing=h.endpoint.startswith('127.')
            if not testing:
                tk.Label(a,image=self.qr,bg=white).pack(side='right',padx=8)
            label(a,self.t('local_test' if testing else 'waiting'),12,'#008567',True)
            if not testing:
                label(a,self.t('scan'),10,dim)
            label(a,url,12,ink,True)
            label(a,self.t('fixed_code') if h.fixed else self.t('single_code'),10,dim)
            label(a,h.pin[:4]+' '+h.pin[4:],21,blue,True)
            label(a,'',10,dim,textvariable=self.status)
            b=row(a)
            if h.saved:
                btn(b,self.t('cancel_restore'),h.cancel_restore,nav)
            btn(b,self.t('renew'),self.change_code)
            btn(b,self.t('close'),lambda:asyncio.create_task(h.shutdown()),nav)
            tk.Button(a,text=self.t('help'),bg=white,fg=blue,relief='flat',cursor='hand2',
                      command=self.show_help,font=(font,10)).pack(anchor='w')
        label(self.main,self.t(h.info) if h.info else self.t('boundary'),9,dim)
    def change_code(self):
        self.host.renew()
        self.host.info='renewed'
        self.draw()
    def connect(self):
        try:
            ip=str(ipaddress.IPv4Address(self.addr.get().strip()))
            if not local(ip):
                raise ValueError
            webbrowser.open('http://'+ip+':48620/')
        except ValueError:
            messagebox.showerror(self.t('bad_address'),self.t('example'))
    async def start(self):
        try:
            if self.host.runner:
                return
            self.host.auto=self.auto.get()
            self.host.fixed=self.fixed.get() or self.host.auto
            await self.host.start(self.ip.get())
        except OSError as e:
            messagebox.showerror(self.t('start_error'),self.t('port')+'\n'+str(e))
    def allow(self,s,m):
        try:
            s.approve(m)
        except Exception as e:
            messagebox.showerror(self.t('denied'),str(e))
            self.host.stop()
    async def run(self):
        while not self.done:
            self.host.tick()
            self.update_status()
            self.root.update()
            await asyncio.sleep(.018)
        await self.host.shutdown()
        self.root.destroy()

if __name__=='__main__':
    async def launch():
        app=App()
        if '--check' in sys.argv:
            app.root.withdraw()
            from i18n import client_page
            page = client_page()
            for code, name in LANGUAGES.items():
                if name not in page:
                    raise RuntimeError(code)
                app.lang = code
                app.draw()
            await app.host.start('127.0.0.1')
            Controls()
            app.root.update_idletasks()
            await app.host.shutdown()
            app.root.destroy()
        else:
            await app.run()
    asyncio.run(launch())
