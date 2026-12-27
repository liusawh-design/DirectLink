import sys, asyncio, socket, webbrowser, ipaddress, time, tkinter as tk
from tkinter import ttk,messagebox
from PIL import ImageTk
import qrcode
from i18n import CATALOGS, LANGUAGES, load_language, save_language
from core import tail_addresses,Host,addresses,adapters,local,Controls
if sys.platform=='win32':
    import ctypes
    ctypes.windll.user32.SetProcessDPIAware()

from desktop_ui import BG, NAV, INK, BLUE, GRAY, GREEN, LIGHT, WHITE, LINE, Style


class App:
    def __init__(self):
        self.root=r=tk.Tk()
        self.ui=u=Style(r)
        self.lang=load_language()
        r.configure(bg=BG)
        r.protocol('WM_DELETE_WINDOW',self.quit)
        r.iconphoto(True,u.image('brand',64))
        r.geometry(f'{u.p(1000)}x{u.p(628)}')
        r.minsize(u.p(896),u.p(538))
        self.done=False
        self.host=Host(self.draw,self.record)
        self.tab=0
        self.ip=tk.StringVar(value=addresses()[0])
        self.addr=tk.StringVar()
        self.fixed=tk.BooleanVar()
        self.auto=tk.BooleanVar()
        self.fixed_before_auto=False
        self.log=[]
        self.help_open=False
        self.status=tk.StringVar()
        self.bar=tk.Frame(r,bg=NAV,width=u.p(216))
        self.bar.pack(side='left',fill='y')
        self.bar.pack_propagate(False)
        logo=tk.Frame(self.bar,bg=NAV)
        logo.pack(fill='x',padx=u.p(20),pady=(u.p(28),u.p(44)))
        u.label(logo,'DirectLink',22,WHITE,True,'brand',36,face='Segoe UI')
        self.heading=u.label(self.bar,'',12,'#99adce',True,padx=u.p(25))
        self.menu=tk.Frame(self.bar,bg=NAV)
        self.menu.pack(fill='x',padx=u.p(12),pady=u.p(10))
        u.label(self.bar,'WebRTC  /  v0.6.0',13,'#9caed2',face='Consolas',side='bottom',
                padx=u.p(24),pady=(u.p(20),u.p(24)))
        self.selector=ttk.Combobox(self.bar,values=list(LANGUAGES.values()),state='readonly',
                                   width=12,font=u.font(14),style='Lang.TCombobox')
        self.selector.set(LANGUAGES[self.lang])
        self.selector.pack(side='bottom',fill='x',padx=u.p(20))
        self.selector.bind('<<ComboboxSelected>>',self.select_language)
        self.lang_label=u.label(self.bar,'',13,'#cad6ef',icon='language',icon_size=17,
                                side='bottom',padx=u.p(21),pady=u.p(10))
        self.scroll=ttk.Scrollbar(r,orient='vertical')
        self.viewport=tk.Canvas(r,bg=BG,bd=0,highlightthickness=0,yscrollcommand=self.scroll.set)
        self.viewport.pack(side='left',fill='both',expand=True)
        self.scroll.configure(command=self.viewport.yview)
        self.main=tk.Frame(self.viewport,bg=BG)
        self.window=self.viewport.create_window(0,0,window=self.main,anchor='nw')
        self.viewport.bind('<Configure>',self.resize)
        self.main.bind('<Configure>',self.resize)
        r.bind_all('<MouseWheel>',self.wheel,add='+')
        r.bind_all('<FocusIn>',self.reveal,add='+')
        self.menu_state=None
        self.draw()

    def resize(self,event=None):
        width=self.viewport.winfo_width()
        height=self.viewport.winfo_height()
        if width<2:return
        self.viewport.itemconfigure(self.window,width=width)
        needed=self.main.winfo_reqheight()
        self.viewport.configure(scrollregion=(0,0,width,max(height,needed)))
        if needed>height and not self.scroll.winfo_manager():
            self.scroll.pack(side='right',fill='y')
        elif needed<=height and self.scroll.winfo_manager():
            self.scroll.pack_forget()

    def wheel(self,e):
        if self.scroll.winfo_manager() and not isinstance(e.widget,ttk.Combobox):
            self.viewport.yview_scroll(-1 if e.delta>0 else 1,'units')

    def reveal(self,e):
        w=e.widget
        if not self.scroll.winfo_manager() or not str(w).startswith(str(self.main)):return
        y=w.winfo_rooty()-self.main.winfo_rooty()
        height=self.viewport.winfo_height()
        top=self.viewport.canvasy(0)
        if y<top or y+w.winfo_height()>top+height:
            self.viewport.yview_moveto(max(0,y-20)/max(1,self.main.winfo_height()))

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
        if self.host.tail:
            return 'tail_help'
        if ip.startswith('127.'):
            return 'help_local'
        if ip not in addresses():
            return 'help_changed'
        return 'help_seen' if self.host.page_seen else 'help_waiting'
    def update_status(self):
        h=self.host
        value=(self.t('restore' if h.auto else 'until') if h.fixed else
               self.t('remaining').format(seconds=max(0,int(h.expires-time.monotonic()))))
        if h.invitation:
            value=self.t('wan_time').format(seconds=max(0,int(h.invitation.until-time.monotonic())))
        if h.session and not h.session.mode:
            value=self.t('confirm_left').format(seconds=max(0,int(h.session.deadline-time.monotonic())))
        elif h.saved:
            value=self.t('recovering').format(mode=self.t(h.saved[2]),seconds=max(0,int(h.saved[3]-time.monotonic())))
        if value!=self.status.get():
            self.status.set(value)
    def quit(self):
        self.done=True
    def switch(self,i):
        self.help_open=False
        self.tab=i
        self.draw()
    def show_help(self):
        self.help_open=not self.help_open
        self.draw()
        if self.help_open:
            self.viewport.yview_moveto(1)

    def draw(self):
        h=self.host
        u=self.ui
        p=u.p
        if h.invitation or h.tail:
            self.tab=3
        elif h.session:
            self.tab=0
        if h.session or not h.runner:
            self.help_open=False
        self.root.title(self.t('title'))
        self.heading.configure(text=self.t('devices'))
        self.lang_label.configure(text='  '+self.t('language'))
        state=(self.tab,self.lang,bool(h.session),bool(h.invitation),bool(h.runner),bool(h.tail))
        if state!=self.menu_state:
            self.menu_state=state
            for child in self.menu.winfo_children():child.destroy()
            for i,key in enumerate(('home','assist','history','wan')):
                u.button(self.menu,self.t(key),lambda i=i:self.switch(i),'language' if i==3 else key,
                         'selected' if i==self.tab else 'menu','top',bool((h.session or h.invitation or h.tail) and i!=self.tab or i==3 and h.runner and not h.tail),True)
        self.update_status()
        for child in self.main.winfo_children():child.destroy()
        page=tk.Frame(self.main,bg=BG)
        page.pack(fill='x',padx=p(30),pady=(p(26),p(18)))
        header=u.row(page,pady=(0,p(22)))
        u.label(header,self.t(('home','assist','history','wan')[self.tab]),26,INK,True,side='left')
        if self.tab in (0,3):
            key='offline'
            if h.session:
                key='active_'+h.session.mode if h.session.mode else 'pending'
            elif h.runner or h.invitation:
                key='inviting'
            tone,fg={'offline':('#e2e9f6','#425677'),'active_control':('#ffead9','#9a4818'),
                     'active_view':('#d9f4ed',GREEN)}.get(key,('#e0eaff','#2149bd'))
            status=u.block(header,tone,16,12,6,side='right')
            u.label(status,self.t(key),13,fg,True,'dot',12)
            u.label(header,socket.gethostname()[:24],14,GRAY,icon='home',side='right',padx=p(16))
        if self.tab==1:self.assist_page(page)
        elif self.tab==2:self.history_page(page)
        elif h.session:self.session_page(page,h.session)
        elif h.runner:self.invite_page(page)
        elif self.tab==3:self.online_page(page)
        else:self.home_page(page)
        if self.tab==3:
            note=h.info if h.info.startswith('wan_') or h.info=='capture_error' else 'wan_privacy'
            if h.tail:
                note='tail_help'
            u.label(page,self.t(note),13,GRAY if note in ('wan_privacy','tail_help') else INK,
                    icon='shield',icon_size=17,wrap=551,pady=(p(17),0),padx=p(4))
        if not self.tab:
            note=h.info if h.info and not h.info.startswith('wan_') and not h.session and not h.saved else 'boundary'
            u.label(page,self.t(note),13,GRAY,icon='shield',icon_size=17,wrap=575,
                    pady=(p(17),0),padx=p(4))
        self.root.update_idletasks()
        self.resize()
        self.viewport.yview_moveto(0)

    def hero(self,page,title,caption,art='devices'):
        u=self.ui
        band=u.block(page,'#e3ecff',18,24,12,fill='x',pady=(0,u.p(16)))
        u.label(band,icon=art,icon_size=166,side='right')
        copy=tk.Frame(band,bg=band['bg'])
        copy.pack(side='left',expand=True,fill='x')
        u.label(copy,title,21,INK,True,wrap=374)
        u.label(copy,caption,14,'#40577f',wrap=360,pady=(u.p(7),0))

    def card(self,page):
        return self.ui.block(page,WHITE,18,24,21,LINE,fill='x')

    def option(self,card,title,description,var,action=None,locked=False):
        u=self.ui
        wrap=u.row(card,pady=(0,u.p(12)))
        bg=card['bg']
        toggle=tk.Checkbutton(wrap,indicatoron=False,variable=var,bd=0,highlightthickness=1,
            highlightcolor=BLUE,highlightbackground=bg,bg=bg,activebackground=bg,selectcolor=bg,
            disabledforeground=bg,state='disabled' if locked else 'normal',relief='flat',offrelief='flat',
            image=u.image('off',38,'#899ab7'),selectimage=u.image('on',38,'#8ca4ec' if locked else BLUE),
            command=action,cursor='arrow' if locked else 'hand2',takefocus=not locked)
        toggle.pack(side='right',padx=u.p(4))
        copy=tk.Frame(wrap,bg=bg)
        copy.pack(fill='x',expand=True)
        heading=u.label(copy,self.t(title),15,INK,True)
        sub=u.label(copy,self.t(description),13,GRAY,wrap=480,pady=(u.p(2),0))
        if not locked:
            for widget in (heading,sub):
                widget.configure(cursor='hand2')
                widget.bind('<Button-1>',lambda event:toggle.invoke())
            toggle.bind('<Return>',lambda event:toggle.invoke())

    def home_page(self,page):
        u=self.ui
        p=u.p
        self.hero(page,self.t('invite_title'),self.t('wifi'))
        card=self.card(page)
        u.label(card,self.t('address'),15,INK,True)
        choices=adapters()
        ips=list(choices)
        if self.ip.get() not in choices:self.ip.set(ips[0])
        items=[]
        for i,(ip,name) in enumerate(choices.items()):
            prefix=self.t('preferred')+' · ' if i==0 and name else ''
            items.append(f'{prefix}{ip}  /  {name or self.t("local_test")}')
        network=u.row(card,pady=(p(9),p(5)))
        def refresh():
            self.ip.set(addresses()[0])
            self.draw()
        u.button(network,self.t('refresh'),refresh,'refresh','quiet','right')
        selector=ttk.Combobox(network,values=items,state='readonly',style='Network.TCombobox',
                              font=u.font(15),width=24)
        selector.current(ips.index(self.ip.get()))
        selector.pack(side='left',fill='x',expand=True,padx=(0,p(12)))
        selector.bind('<<ComboboxSelected>>',lambda e:self.ip.set(ips[selector.current()]))
        u.label(card,self.t('loopback' if len(ips)>1 else 'no_lan'),13,GRAY,wrap=535)
        u.rule(card)
        self.option(card,'fixed_title','fixed_desc',self.fixed,locked=self.auto.get())
        self.option(card,'auto_title','auto_desc',self.auto,self.link_options)
        actions=u.row(card,pady=(p(7),0))
        u.button(actions,self.t('start_label'),lambda:asyncio.create_task(self.start()),'qr',side='right')
        u.label(actions,self.t('default'),13,GRAY,wrap=330,side='left')

    def invite_page(self,page):
        h=self.host
        u=self.ui
        p=u.p
        url='http://'+h.endpoint
        testing=h.endpoint.startswith('127.')
        card=self.card(page)
        content=u.row(card,pady=(p(6),p(10)))
        if not testing:
            qrbox=u.block(content,WHITE,14,6,6,LINE,side='right')
            code=qrcode.QRCode(box_size=max(4,p(6)),border=4)
            code.add_data(url+'/#'+h.pin)
            self.qr=ImageTk.PhotoImage(code.make_image(fill_color=NAV,back_color=WHITE).convert('RGB'))
            tk.Label(qrbox,image=self.qr,bg=WHITE,bd=0).pack()
        copy=tk.Frame(content,bg=WHITE)
        copy.pack(side='left',fill='x',expand=True)
        u.label(copy,'Tailscale' if h.tail else self.t('local_test' if testing else 'standby'),21,INK,True,wrap=300)
        if not testing:
            u.label(copy,self.t('scan'),14,GRAY,wrap=305,pady=(p(8),0))
        u.label(copy,url,16,BLUE,True,face='Consolas',pady=(p(5),p(21)))
        u.label(copy,self.t('fixed_code' if h.fixed else 'single_code'),14,GRAY)
        u.label(copy,h.pin[:4]+' '+h.pin[4:],36,INK,True,face='Consolas')
        u.label(copy,'',13,GREEN,True,'clock',16,wrap=286,var=self.status)
        if h.saved:
            recovery=u.block(card,LIGHT,11,14,10,fill='x')
            u.button(recovery,self.t('cancel_restore'),h.cancel_restore,'close','quiet','right')
            u.label(recovery,self.t('lost'),13,INK,wrap=340,side='left')
        u.rule(card)
        actions=u.row(card)
        u.button(actions,self.t('close'),lambda:asyncio.create_task(h.shutdown()),'stop','danger','right')
        u.button(actions,self.t('renew'),self.change_code,'refresh','quiet',gap=8)
        if h.tail:
            def copy_link():
                if self.host.runner and self.host.tail and not self.host.session:
                    try:
                        self.root.clipboard_clear()
                        self.root.clipboard_append(url+'/#'+h.pin)
                        copied.configure(text=self.t('wan_copied'))
                    except tk.TclError:
                        copied.configure(text=self.t('wan_clip'))
            u.button(actions,self.t('wan_copy'),copy_link,'assist','link')
            copied=u.label(card,'',14,GRAY,wrap=510,pady=(p(10),0))
        else:
            u.button(actions,self.t('help_close' if self.help_open else 'help'),self.show_help,'help','link')
        if self.help_open:
            panel=u.block(card,LIGHT,10,14,12,fill='x',pady=(p(14),0))
            u.label(panel,self.t(self.help_key()),14,INK,wrap=515)

    def online_page(self,page):
        u=self.ui
        p=u.p
        invite=self.host.invitation
        if not invite:
            self.hero(page,self.t('wan_title'),self.t('wan_intro'))
            card=self.card(page)
            for i,key in enumerate(('wan_share','wan_approve','wan_limits'),1):
                u.label(card,str(i)+'   '+self.t(key),15,INK,wrap=532,pady=(0,p(13)))
            u.rule(card)
            actions=u.row(card)
            u.button(actions,self.t('wan_start'),self.start_online,'language',side='right')
            u.button(actions,self.t('tail_start'),lambda:asyncio.create_task(self.start_tail()),'assist','quiet')
            u.label(card,self.t('tail_note'),13,GRAY,wrap=540,pady=(p(12),0))
            return
        card=self.card(page)
        row=u.row(card)
        qr=qrcode.QRCode(box_size=max(3,p(4)),border=4)
        qr.add_data(invite.link)
        self.qr=ImageTk.PhotoImage(qr.make_image(fill_color=NAV,back_color=WHITE).convert('RGB'))
        tk.Label(row,image=self.qr,bg=WHITE,bd=0).pack(side='right')
        copy=tk.Frame(row,bg=WHITE)
        copy.pack(side='left',expand=True,fill='x')
        u.label(copy,self.t('wan_ready'),20,INK,True,wrap=311)
        u.label(copy,self.t('wan_share'),14,GRAY,wrap=307,pady=p(11))
        u.label(copy,'',14,GREEN,True,'clock',16,wrap=298,var=self.status)
        u.rule(card)
        actions=u.row(card)
        u.button(actions,self.t('close'),self.host.stop,'stop','danger',side='right')
        def copy_link():
            if self.host.invitation is invite and time.monotonic()<invite.until:
                try:
                    self.root.clipboard_clear()
                    self.root.clipboard_append(invite.link)
                    result.configure(text=self.t('wan_copied'))
                except tk.TclError:
                    result.configure(text=self.t('wan_clip'))
        u.button(actions,self.t('wan_copy'),copy_link,'assist')
        result=u.label(card,'',14,GRAY,wrap=540,pady=(p(10),0))

    async def start_tail(self):
        ips=tail_addresses()
        if len(ips)!=1:
            if messagebox.askyesno('Tailscale',self.t('tail_missing')):
                webbrowser.open('https://tailscale.com/download')
            return
        try:
            await self.host.start(ips[0],tail=True)
        except (OSError, RuntimeError):
            messagebox.showerror(self.t('start_error'),self.t('tail_help'))

    def start_online(self):
        try:
            self.host.invite_online()
        except (RuntimeError,ValueError):
            messagebox.showerror(self.t('start_error'),self.t('wan_config'))

    def session_page(self,page,s):
        u=self.ui
        p=u.p
        h=self.host
        if s.mode:
            self.hero(page,self.t('sharing'),self.t('can_control' if s.controls else 'only_view'),'sharing')
        card=self.card(page)
        info=u.row(card)
        u.label(info,self.t('linked'),14,GRAY,icon='home',side='left')
        u.label(info,self.t('wan') if h.invitation else s.ip,17,INK,True,face=None if h.invitation else 'Consolas',side='left',padx=p(12))
        if s.resumed:
            u.label(info,self.t('resumed'),14,GREEN,True,side='right')
        u.rule(card)
        if s.mode:
            u.label(card,self.t('private'),15,INK,icon='shield',wrap=500)
        elif s.channel:
            u.label(card,self.t('code_title'),21,INK,True,anchor='center')
            code=u.block(card,LIGHT,15,22,12,pady=p(14),anchor='center')
            u.label(code,s.code[:3]+' '+s.code[3:],43,BLUE,True,face='Consolas')
            u.label(card,'',14,GRAY,var=self.status,anchor='center')
            u.label(card,self.t('approve_hint'),14,GRAY,wrap=530,anchor='center',pady=(p(18),0)).configure(justify='center')
        else:
            u.label(card,self.t('wan_linking' if h.invitation else 'connecting'),19,BLUE,True,icon='assist',pady=p(22))
        actions=u.row(card,pady=(p(24),0))
        if s.channel and not s.mode:
            u.button(actions,self.t('view'),lambda:self.allow(s,'view'),'view',gap=10)
            u.button(actions,self.t('control'),lambda:self.allow(s,'control'),'control','quiet')
        if s.mode=='control':
            u.button(actions,self.t('revoke'),s.revoke,'view','quiet')
        u.button(actions,self.t('disconnect') if s.mode else self.t('reject'),h.stop,
                 'stop' if s.mode else 'close','stop' if s.mode else 'danger','right')
        self.root.deiconify()
        self.root.lift()

    def assist_page(self,page):
        u=self.ui
        p=u.p
        self.hero(page,self.t('target_title'),self.t('other'))
        card=self.card(page)
        u.label(card,self.t('enter_ip'),16,INK,True,wrap=530)
        border=u.block(card,'#f6f8fd',10,14,11,'#bac9e3',fill='x',pady=p(14))
        entry=tk.Entry(border,textvariable=self.addr,bd=0,highlightthickness=0,fg=INK,bg=border['bg'],
                       font=u.font(20,face='Consolas'),insertbackground=BLUE)
        entry.pack(fill='x')
        def outline(color):
            border.master.edge=color
            border.master.paint()
        entry.bind('<FocusIn>',lambda e:outline(BLUE))
        entry.bind('<FocusOut>',lambda e:outline('#bac9e3'))
        entry.bind('<Return>',lambda e:self.connect())
        u.label(card,self.t('example'),13,GRAY,wrap=530)
        actions=u.row(card,pady=(p(22),0))
        u.button(actions,self.t('open_label'),self.connect,'assist',side='right')
        u.label(page,self.t('scan_help'),14,GRAY,icon='qr',wrap=545,pady=p(18))

    def history_page(self,page):
        u=self.ui
        p=u.p
        card=self.card(page)
        if not self.log:
            u.label(card,icon='history_art',icon_size=190,anchor='center',pady=(p(44),p(15)))
            u.label(card,self.t('empty'),20,INK,True,anchor='center',pady=(0,p(45)))
        else:
            heading=u.block(card,'#f3f6fc',10,10,9,fill='x',pady=(0,p(6)))
            def line(row,cols,head=False):
                for i,title in enumerate(cols):
                    row.columnconfigure(i,weight=(2,3,5)[i],uniform='column')
                    color=GRAY if head else INK
                    if i==2 and not head:color=BLUE if title.endswith(self.t('control')) else GREEN
                    tk.Label(row,bg=row['bg'],fg=color,font=u.font(13 if head else 14,i==2),
                             text=title,justify='left',anchor='w',wraplength=p(225),width=1,
                             bd=0).grid(row=0,column=i,sticky='ew')
            line(heading,[self.t(k) for k in ('event_time','linked','event_type')],True)
            for stamp,ip,mode,resumed in self.log:
                row=u.row(card,padx=p(10),pady=p(10))
                line(row,[stamp,ip,(self.t('resumed')+' · ' if resumed else '')+self.t(mode)])
                tk.Frame(card,bg=LINE,height=1).pack(fill='x')
        u.label(page,self.t('history_hint'),14,GRAY,icon='clock',wrap=540,pady=p(17))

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
        except (OSError,RuntimeError) as e:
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
                app.switch(3)
                app.switch(0)
            await app.host.start('127.0.0.1')
            Controls()
            app.root.update_idletasks()
            await app.host.shutdown()
            app.root.destroy()
        else:
            await app.run()
    asyncio.run(launch())
