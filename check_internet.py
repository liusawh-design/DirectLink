"""Test a one-time internet invite using Edge, synthetic frames and mock input.
By default signaling stays local. --public exercises the configured Piping and STUN services.
"""
import asyncio
import sys
from unittest.mock import patch
from aiohttp import web
from PIL import Image
from playwright.async_api import async_playwright
from aiortc import RTCIceServer

import internet
from build_client import internet_page
from core import Host
from i18n import CATALOGS


async def run(public):
    transfers = {}
    async def pipe(request):
        future = transfers.setdefault(request.path, asyncio.get_running_loop().create_future())
        if request.method == 'POST':
            data = await request.read()
            assert b'v=0' not in data and b'candidate:' not in data
            future.set_result(data)
            return web.Response(text='OK')
        return web.Response(body=await asyncio.wait_for(future, 15))

    app = web.Application()
    app.router.add_route('*', '/{room}', pipe)
    runner = web.AppRunner(app, access_log=None)
    await runner.setup()
    await web.TCPSite(runner, '127.0.0.1', 0).start()
    local = 'http://127.0.0.1:%d/' % runner.addresses[0][1]
    html = internet_page()
    if not public:
        html = html.replace('https://ppng.io', local.rstrip('/')).replace(internet.STUN, 'stun:127.0.0.1:9')
    try:
        async with async_playwright() as pw:
            browser = await pw.chromium.launch(channel='msedge', headless=True)
            page = await browser.new_page(locale='zh-CN', viewport={'width':390,'height':844},
                                          has_touch=True, is_mobile=True)
            page.set_default_timeout(60000)
            errors = []
            page.on('pageerror', lambda exc: errors.append(str(exc)))
            page.on('console', lambda msg: print('Browser error', msg.type) if msg.type=='error' else None)
            address = internet.PAGE if public else local + 'connect-v1.html'
            if '--live' not in sys.argv:
                await page.route(address+'*', lambda route: route.fulfill(body=html,content_type='text/html;charset=utf-8'))
            await page.goto(address)
            assert await page.is_hidden('#join') and await page.is_hidden('#pin')
            with patch('internet.PIPE', internet.PIPE if public else local), \
                    patch('core.ImageGrab.grab', return_value=Image.new('RGB',(640,360),'blue')) as grab, \
                    patch('core.Controls') as controls, patch.dict('os.environ', {
                        'DIRECTLINK_TURN_URL':'','DIRECTLINK_TURN_USER':'','DIRECTLINK_TURN_PASSWORD':''}):
                host = Host(lambda: None)
                host.fixed = host.auto = True
                host.invite_online()
                if not public:
                    host.invitation.servers = [RTCIceServer('stun:127.0.0.1:9')]
                try:
                    assert not host.auto and not host.fixed and host.runner is None
                    await page.goto('about:blank')
                    await page.goto(address + host.invitation.link[len(internet.PAGE):])
                    await page.wait_for_selector('#join')
                    assert '#' not in page.url
                    for lang in CATALOGS:
                        await page.select_option('#home .language',lang)
                        assert await page.inner_text('#msg') == CATALOGS[lang]['web']['wan_prompt']
                        assert await page.evaluate("document.documentElement.scrollWidth<=innerWidth")
                    await page.locator('#join').tap()
                    for _ in range(580):
                        if host.session and host.session.channel:
                            break
                        if not host.invitation or await page.is_hidden('#cancel'):
                            raise AssertionError((host.info, await page.inner_text('#msg'), errors))
                        await asyncio.sleep(.1)
                    await page.locator('#code span').wait_for(timeout=5000)
                    s = host.session
                    assert s and s.channel and not s.mode and not s.ready.is_set()
                    assert await page.inner_text('#code') == s.code
                    assert not controls.called and not grab.called
                    print('Matched code, no capture or input before approval')
                    s.approve('control')
                    await page.locator('#pad').wait_for(timeout=14000)
                    assert grab.called and not await page.evaluate('token')
                    await page.touchscreen.tap(195,422)
                    async with asyncio.timeout(5):
                        while not controls.return_value.apply.called:
                            await asyncio.sleep(.05)
                    s.revoke()
                    await page.locator('#pad').wait_for(state='hidden', timeout=5000)
                    assert not s.controls and s.mode=='view'
                    await page.locator('#end').tap()
                    async with asyncio.timeout(5):
                        while host.invitation:
                            await asyncio.sleep(.05)
                    assert not host.session and not host.saved and not errors, errors
                    assert await page.is_hidden('#join')
                    print('One-time session, synthetic frame, mock input, revoke and close passed')
                finally:
                    await host.shutdown()
                    await browser.close()
    finally:
        await runner.cleanup()


if __name__ == '__main__':
    asyncio.run(run('--public' in sys.argv))
