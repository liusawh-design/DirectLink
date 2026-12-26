"""Local drawing and reusable, keyboard-operable Tk controls for DirectLink."""
import math
import tkinter as tk
from tkinter import ttk
from PIL import Image, ImageDraw, ImageTk

BG = '#f2f5fc'
NAV = '#101c39'
INK = '#142447'
BLUE = '#3154e8'
GRAY = '#536682'
LIGHT = '#edf2ff'
WHITE = '#ffffff'
GREEN = '#087960'
RED = '#bd334d'
LINE = '#dfe6f1'


def artwork(name, width, height, color=BLUE):
    """Render the app's line icons and device illustrations at the current DPI."""
    s = 4
    large = name in ('devices', 'history_art', 'sharing')
    n = width*s / (184 if large else 24)
    im = Image.new('RGBA', (width*s, height*s))
    pen = ImageDraw.Draw(im)

    def coords(values):
        return tuple(round(i*n) for i in values)

    def line(*points, c=color, w=1.8):
        pen.line(coords(points), fill=c, width=max(1, round(w*n)), joint='curve')

    def rect(x,y,r,b,rad=2,c=None,edge=None,w=1.7):
        pen.rounded_rectangle(coords((x,y,r,b)), round(rad*n), fill=c, outline=edge,
                              width=max(1,round(w*n)))

    def dot(x,y,r,c=color):
        pen.ellipse(coords((x-r,y-r,x+r,y+r)),fill=c)

    def arc(x,y,r,a,b,c=color,w=1.8):
        pen.arc(coords((x-r,y-r,x+r,y+r)),a,b,fill=c,width=round(w*n))

    if name=='brand':
        for y in range(im.height):
            t=y/im.height
            pen.line((0,y,im.width,y),fill=(round(62+4*t),round(133-83*t),248))
        mask=Image.new('L',im.size)
        ImageDraw.Draw(mask).rounded_rectangle((0,0,im.width-1,im.height-1),round(7*n),fill=255)
        im.putalpha(mask)
        for sign in (1,-1):
            points=[]
            for k in range(26):
                angle=math.radians(225+180*k/25)
                points.extend((12+sign*(4+3.35*math.cos(angle)),12+sign*(-4+3.35*math.sin(angle))))
            points.extend((12+sign*.8,12+sign*3.9,12-sign*1.2,12+sign*3.9,12-sign*2.4,12+sign*2.8))
            line(12+sign*0.1,12-sign*4.9,*points,c=WHITE,w=2.1)
    elif large:
        for r,c in ((49,'#edf3ff'),(39,'#dce8ff')):
            dot(95,53,r,c)
        for x,y in [(16,55),(37,19),(160,23),(168,70),(28,88)]:
            dot(x,y,2.4,'#93b5ff')
        if name=='history_art':
            rect(48,17,132,92,10,'#c2d4ff')
            rect(40,10,124,85,9,WHITE,'#7093ff')
            for y,w in ((27,36),(43,48),(59,32)):
                dot(54,y,2.7)
                line(64,y,64+w,y,c='#94acff',w=3)
            dot(122,68,26,BLUE)
            arc(122,68,17,0,360,WHITE,2)
            line(122,57,122,68,129,72,c=WHITE,w=2)
        else:
            rect(35,21,143,87,7,'#1c3160')
            rect(39,25,139,82,4,'#91beff')
            pen.polygon(coords((39,68,75,34,114,46,139,27,139,82,39,82)),fill='#5287ff')
            pen.polygon(coords((39,79,84,52,105,60,139,42,139,82,39,82)),fill='#3458e8')
            rect(26,84,152,90,3,'#a6baf3')
            line(76,86,97,86,c='#6583cb',w=2)
            rect(59,37,115,70,5,WHITE)
            if name=='sharing':
                dot(87,54,10,'#d0f7ec')
                dot(87,54,5,GREEN)
            else:
                for i in range(6):
                    dot(71+6*i+(3 if i>2 else 0),54,1.8)
            rect(121,40,156,99,7,'#1c3160')
            rect(124,43,153,96,5,'#f8fbff')
            line(134,46,143,46,c='#1c3160',w=2)
            dot(138.5,70,9,BLUE)
            line(134,70,137,73,143,66,c=WHITE,w=1.8)
    elif name=='home':
        rect(2.5,3.5,21.5,17,2,edge=color)
        line(12,17,12,21)
        line(7,21,17,21)
    elif name=='assist':
        line(3,8,20,8,15,3)
        line(21,16,4,16,9,21)
    elif name=='history':
        arc(12,12,10,198,511)
        line(2,4,2,10,8,10)
        line(12,6,12,12,16,15)
    elif name=='language':
        arc(12,12,10,0,360,w=1.6)
        pen.ellipse(coords((8,2,16,22)),outline=color,width=round(1.4*n))
        line(3,12,21,12,w=1.5)
    elif name=='refresh':
        arc(12,12,9,50,327,w=2)
        line(20,3,20,9,14,9)
    elif name=='shield':
        line(12,2,21,5,20,14,17,19,12,22,7,19,4,14,3,5,12,2)
        line(8,11,11,14,16,9)
    elif name=='clock':
        arc(12,12,10,0,360)
        line(12,6,12,12,16,15)
    elif name=='view':
        line(1,12,5,7,9,5,15,5,19,7,23,12,19,17,15,19,9,19,5,17,1,12)
        arc(12,12,4,0,360)
    elif name=='control':
        line(4,2,20,12,13,13,18,20,15,22,10,15,6,20,4,2)
    elif name=='help':
        arc(12,12,10,0,360)
        arc(12,10,4,183,450)
        dot(12,17,1.15)
    elif name=='stop':
        arc(12,12,10,0,360)
        rect(8,8,16,16,1,color)
    elif name=='dot':
        dot(12,12,6)
    elif name=='close':
        line(5,5,19,19,w=2)
        line(19,5,5,19,w=2)
    elif name=='qr':
        for x,y in [(3,3),(14,3),(3,14)]:
            rect(x,y,x+7,y+7,1,edge=color)
            dot(x+3.5,y+3.5,1.2)
        line(14,13,14,17,18,17,18,21,22,21)
        dot(21,14,1.3)
        dot(14,21,1.3)
    elif name in ('on','off'):
        rect(0,0,23.8,13.4,6.7,color)
        dot(17 if name=='on' else 6.7,6.7,4.8,WHITE)
    return im.resize((width,height),Image.Resampling.LANCZOS)


class Surface(tk.Canvas):
    """Rounded background with a normal Tk frame for its contents."""
    def __init__(self,parent,bg,rad,padx,pady,edge=None):
        super().__init__(parent,bg=parent['bg'],highlightthickness=0,bd=0,width=1,height=1)
        self.fill,self.rad,self.edge=bg,rad,edge
        self.px,self.py=padx,pady
        self.body=tk.Frame(self,bg=bg)
        self.body.pack(fill='both',expand=True,padx=padx,pady=pady)
        self.bind('<Configure>', self.paint)

    def paint(self,event=None):
        w,h=self.winfo_width()-1,self.winfo_height()-1
        if min(w,h)<2:return
        r=min(self.rad,w/2,h/2)
        self.delete('shape')
        self.create_polygon(r,0,w-r,0,w,0,w,r,w,h-r,w,h,w-r,h,r,h,0,h,0,h-r,0,r,0,0,
                            smooth=True,splinesteps=20,fill=self.fill,outline=self.edge or self.fill,tags='shape')


class Style:
    def __init__(self,root):
        self.root=root
        self.scale=max(.82,min(root.winfo_fpixels('1i')/96,root.winfo_screenwidth()/1010,
                               root.winfo_screenheight()/710,2.5))
        self.images={}
        self.font_name='Microsoft YaHei UI' if root.tk.call('tk','windowingsystem')=='win32' else 'sans-serif'
        self.ttk=ttk.Style(root)
        self.ttk.theme_use('clam')
        for name,bg,fg,border in [('Network',WHITE,INK,'#ced9ed'),('Lang','#1d2e51',WHITE,'#354869')]:
            key=name+'.TCombobox'
            self.ttk.configure(key,arrowsize=self.p(14),arrowcolor=fg,padding=self.p(8),
                               bordercolor=border,lightcolor=bg,darkcolor=bg)
            for prop,val in [('foreground',fg),('fieldbackground',bg),('background',bg),
                             ('selectforeground',fg),('selectbackground',bg)]:
                self.ttk.map(key,**{prop:[('readonly',val)]})
            self.ttk.map(key,bordercolor=[('focus','#6c92ff'),('active','#84a4f5')])
        root.option_add('*TCombobox*Listbox.font',self.font(14))
        root.option_add('*TCombobox*Listbox.selectBackground',BLUE)
        root.option_add('*TCombobox*Listbox.selectForeground',WHITE)

    def p(self,n):
        return round(n*self.scale)

    def font(self,n,bold=False,face=None):
        return (face or self.font_name,-self.p(n),'bold' if bold else 'normal')

    def image(self,name,w=20,c=BLUE):
        key=(name,w,c)
        if key not in self.images:
            ratio=106/184 if name in ('devices','history_art','sharing') else 14/24 if name in ('on','off') else 1
            self.images[key]=ImageTk.PhotoImage(artwork(name,self.p(w),self.p(w*ratio),c),master=self.root)
        return self.images[key]

    def block(self,parent,bg=WHITE,rad=14,x=18,y=14,edge=None,**pack):
        surface=Surface(parent,bg,self.p(rad),self.p(x),self.p(y),edge)
        surface.pack(**pack)
        return surface.body

    def row(self,parent,**pack):
        frame=tk.Frame(parent,bg=parent['bg'])
        frame.pack(fill='x',**pack)
        return frame

    def label(self,parent,text='',size=14,color=INK,bold=False,icon=None,icon_size=18,
              wrap=0,var=None,face=None,**pack):
        label=tk.Label(parent,text=text,font=self.font(size,bold,face),bg=parent['bg'],fg=color,
                       anchor='w',justify='left',bd=0,padx=0,pady=0,wraplength=self.p(wrap),
                       textvariable=var or '')
        if icon:
            label.configure(image=self.image(icon,icon_size,color),compound='left',
                            text=('  '+text) if text else '')
        label.pack(**({'anchor':'w'}|pack))
        return label

    def rule(self,parent):
        tk.Frame(parent,bg=LINE,height=1).pack(fill='x',pady=self.p(16))

    def button(self,parent,text,action,icon=None,kind='primary',side='left',disabled=False,
               full=False,gap=0):
        colors={'primary':(BLUE,WHITE,'#2343c8'),'quiet':(LIGHT,'#284bac','#dce6fe'),
                'danger':('#fff0f1',RED,'#ffdee3'),'stop':(RED,WHITE,'#a72242'),
                'menu':(NAV,'#c4d1ed','#203358'),'selected':('#294dbf',WHITE,'#3158ce'),
                'link':(WHITE,BLUE,LIGHT)}
        base,fg,hover=colors[kind]
        menu=kind in ('menu','selected')
        shell=Surface(parent,base,self.p(10),self.p(11),self.p(5))
        shell.pack(side=side,fill='x' if full else 'none',padx=(0,self.p(gap)),pady=self.p(3) if menu else 0)
        button=tk.Button(shell.body,command=action,text=('  ' if icon else '')+text,bg=base,fg=fg,
                         activebackground=hover,activeforeground=fg,disabledforeground='#8292b1',
                         font=self.font(15 if menu else 14,True),
                         anchor='w' if menu else 'center',bd=0,relief='flat',highlightthickness=0,
                         padx=self.p(4),pady=self.p(6),takefocus=not disabled,
                         state='disabled' if disabled else 'normal',cursor='arrow' if disabled else 'hand2')
        if icon:
            button.configure(image=self.image(icon,20 if menu else 17,fg if not disabled else '#8292b1'),compound='left')
        button.pack(fill='both',expand=True)
        def paint(active):
            shell.fill=hover if active else base
            shell.edge='#7c9aff' if str(button.tk.call('focus'))==str(button) else None
            shell.body.configure(bg=shell.fill)
            button.configure(bg=shell.fill)
            shell.paint()
        if not disabled:
            shell.bind('<Enter>',lambda e:paint(True))
            shell.bind('<Leave>',lambda e:paint(False))
            shell.bind('<ButtonRelease-1>',lambda e:button.invoke())
            button.bind('<FocusIn>',lambda e:paint(True))
            button.bind('<FocusOut>',lambda e:paint(False))
            button.bind('<Return>',lambda e:button.invoke())
        return button
