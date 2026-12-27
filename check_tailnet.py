"""Loopback simulation of the Tailscale invitation flow. No real VPN is used."""
import asyncio
from unittest.mock import patch

from PIL import Image
from playwright.async_api import async_playwright

from core import Host


async def run():
    host = Host(lambda: None)
    host.fixed = host.auto = True
    with patch('core.tail_addresses', return_value=['127.0.0.1']), \
            patch('core.tail_ip', side_effect=lambda ip: ip == '127.0.0.1'), \
            patch('core.ImageGrab.grab', return_value=Image.new('RGB', (640, 360))) as grab, \
            patch('core.Controls') as controls:
        await host.start('127.0.0.1', 48738, tail=True)
        try:
            async with async_playwright() as pw:
                browser = await pw.chromium.launch(channel='msedge', headless=True)
                page = await browser.new_page(locale='zh-CN', viewport={'width':390,'height':844})
                page.set_default_timeout(12000)
                external = []
                page.on('request', lambda req: external.append(True) if not req.url.startswith(
                    'http://127.0.0.1:48738/') else None)
                await page.goto('http://' + host.endpoint + '/#' + host.pin)
                await page.locator('#code span').wait_for()
                assert 'Tailscale' in await page.locator('small').first.inner_text()
                assert host.session.code == await page.locator('#code').text_content()
                assert not grab.called and not controls.called and not host.auto and not host.fixed
                host.session.approve('view')
                await page.wait_for_function('ready')
                assert grab.called and not controls.called and not external
                assert await page.evaluate('pc.getConfiguration().iceServers.length===0')
                await page.locator('#end').click()
                async with asyncio.timeout(4):
                    while host.session:
                        await asyncio.sleep(.05)
                assert not host.saved
                await browser.close()
        finally:
            await host.shutdown()
    print('Simulated adapter, private pairing, no external signaling, approval, view and close OK')


if __name__ == '__main__':
    asyncio.run(run())
