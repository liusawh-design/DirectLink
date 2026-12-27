"""Render the desktop UI with sample data, without sharing a screen or binding a port."""
import asyncio
import time
import tkinter as tk
from types import SimpleNamespace
from unittest.mock import Mock, patch

from main import App, LANGUAGES


def buttons(parent):
    for widget in parent.winfo_children():
        if isinstance(widget, tk.Button):
            yield widget
        yield from buttons(widget)


async def check():
    ip = '192.168.1.23'
    with patch('main.addresses', return_value=[ip]), \
            patch('main.adapters', return_value={ip: 'Wi-Fi'}), \
            patch('main.socket.gethostname', return_value='Studio-PC'), \
            patch('main.save_language'):
        app = App()
        root = app.root
        root.attributes('-alpha', 0)
        host = app.host
        root.geometry('%dx%d' % root.minsize())
        root.update()
        errors = []
        root.report_callback_exception = lambda kind, err, tb: errors.append(str(err))

        def verify(page):
            app.draw()
            root.update()
            for btn in buttons(root):
                if not btn.winfo_ismapped() or btn.winfo_width() + 2 < btn.winfo_reqwidth():
                    errors.append((app.lang, page, btn['text'], btn.winfo_width(), btn.winfo_reqwidth()))

        try:
            for i, code in enumerate(LANGUAGES):
                app.selector.current(i)
                app.select_language(None)
                assert app.lang == code
                app.addr.set(ip)
                for index in (1, 2, 3, 0):
                    list(buttons(app.menu))[index].invoke()
                    assert app.tab == index
                    verify(index)
                assert app.addr.get() == ip
                app.auto.set(True)
                app.link_options()
                assert app.fixed.get()
                app.auto.set(False)
                app.link_options()
                assert not app.fixed.get()
                host.runner = True
                host.endpoint = ip + ':48620'
                host.renew()
                pin = host.pin
                verify('invite')
                app.show_help()
                assert host.pin == pin and app.help_open
                verify('help')
                host.session = SimpleNamespace(ip=ip, code='386124', channel=Mock(), mode=None,
                    controls=None, resumed=False, deadline=time.monotonic() + 60, revoke=Mock())
                for mode in (None, 'control', 'view'):
                    host.session.mode = mode
                    host.session.controls = mode == 'control'
                    verify(mode)
                    assert all(b['state'] == 'disabled' for b in list(buttons(app.menu))[1:])
                host.session = None
                host.tail = '100.70.1.2'
                host.endpoint = host.tail + ':48620'
                verify('tail')
                host.tail = host.runner = None
                app.switch(0)
                app.record(ip, 'view', True)
                verify('home')
            assert not errors, errors
            print('Desktop UI passed at minimum size in', len(LANGUAGES), 'languages.')
        finally:
            root.destroy()


if __name__ == '__main__':
    asyncio.run(check())
