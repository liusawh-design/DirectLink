"""Optional end-to-end check: local Edge + Playwright, synthetic frames and input."""
import asyncio
import os
from unittest.mock import patch

from PIL import Image, ImageDraw
from playwright.async_api import async_playwright

from core import Host
from i18n import CATALOGS


async def run():
    sample = Image.new('RGB', (1920, 1080), '#192d58')
    draw = ImageDraw.Draw(sample)
    for x in range(0, 1920, 120):
        for y in range(0, 1080, 120):
            draw.rectangle((x, y, x + 119, y + 119), outline='#426196')
            draw.text((x + 10, y + 10), f'{x//120},{y//120}', font_size=24)
    draw.rectangle((720, 440, 1200, 640), fill='#3957f5')
    draw.text((770, 510), 'TEST 1920 x 1080', font_size=42)
    async with async_playwright() as pw:
        browser = await pw.chromium.launch(channel='msedge', headless=True)
        page = await browser.new_page(locale='zh-CN', viewport={'width':390,'height':844},
                                      has_touch=True, is_mobile=True)
        errors = []
        page.on('pageerror', lambda e: errors.append(str(e)))
        page.set_default_timeout(14000)
        host = Host(lambda: None)
        host.fixed = host.auto = True
        await host.start('127.0.0.1', 48735)
        try:
            with patch('core.ImageGrab.grab', side_effect=sample.copy), patch('core.Controls') as fake:
                await page.goto('http://' + host.endpoint + '/#' + host.pin)
                await page.wait_for_function("document.getElementById('code').textContent.length===6")
                assert await page.locator('#code').text_content() == host.session.code
                host.session.approve('control')
                await page.wait_for_function('ready')
                await exercise(page, host, fake)
                assert not errors, errors
        finally:
            await host.shutdown()
            await browser.close()


async def exercise(page, host, fake):
    async def shot(name):
        if os.environ.get('DIRECTLINK_SCREENSHOTS'):
            await page.screenshot(path=os.path.join(os.environ['DIRECTLINK_SCREENSHOTS'],name+'.jpg'), quality=94)

    def events():
        return [item.args[0] for item in fake.return_value.apply.call_args_list]

    async def wait_for(condition):
        async with asyncio.timeout(12):
            while not condition():
                await asyncio.sleep(.05)

    async def tap(selector):
        await page.locator(selector).tap()

    await shot('session')
    await tap('#zoom')
    assert await page.evaluate("""()=>{
        const b=v.getBoundingClientRect(),s=surface.getBoundingClientRect()
        return Math.abs(b.x+b.width/2-s.x-s.width/2)<1 &&
               Math.abs(b.y+b.height/2-s.y-s.height/2)<1 && Math.abs(b.width-780)<1
    }""")
    await shot('zoom')
    await tap('#zoom')
    for loc in CATALOGS:
        await tap('#more')
        await page.select_option('#settings .language', loc)
        await tap('#more')
        assert await page.locator('#state').text_content() == CATALOGS[loc]['web']['active']
        for width,height in ((320,680),(390,844),(844,390)):
            await page.set_viewport_size({'width':width,'height':height})
            assert await page.evaluate("document.querySelector('nav').scrollWidth<=innerWidth")
            assert await page.evaluate("document.querySelector('footer').scrollWidth<=innerWidth"),loc
        await page.set_viewport_size({'width':390,'height':844})
    await tap('#more')
    await page.select_option('#settings .language', 'zh-CN')
    await page.select_option('#width', 'auto')
    await tap('#more')
    print('First frame, centered zoom and five languages OK')
    cdp = await page.context.new_cdp_session(page)
    async def touch(kind, *points):
        await cdp.send('Input.dispatchTouchEvent', dict(type='touch' + kind,
                       touchPoints=[dict(id=i+1,x=x,y=y) for i,(x,y) in enumerate(points)]))
    for i in range(100):
        y=340+i%80
        x1,x2=(65,315) if i%2 else (290,80)
        await touch('Start',(x1,y))
        await touch('Move',(x2,y+38))
        await touch('End')
    await touch('Start',(140,414),(250,414))
    await touch('Move',(85,414),(305,414))
    await touch('End')
    await page.wait_for_timeout(300)
    assert not events(), events()[:4]
    assert await page.evaluate('zoom>1.5')
    await tap('#zoom')
    print('100 swipes and pinch without a click OK')
    await page.touchscreen.tap(195,422)
    await wait_for(lambda: events())
    assert events()[-1]['k']=='click'
    await tap('#pad')
    await touch('Start',(80,420))
    for x in range(90,210,10):
        await touch('Move',(x,420))
        await page.wait_for_timeout(45)
    await touch('End')
    await wait_for(lambda: host.session.width==854)
    assert events()[-1]['k']=='move' and events()[-1]['x']>.5
    await wait_for(lambda: host.session.width==1280)
    await touch('Start',(90,410),(240,410))
    await touch('Move',(90,480),(240,480))
    await touch('End')
    await wait_for(lambda: events()[-1]['k']=='wheel')
    await tap('#pad')
    await tap('#mouse')
    await tap('#drag')
    await touch('Start',(160,370))
    await touch('Cancel')
    await wait_for(lambda: events()[-1]['k']=='release')
    await tap('#mouse')
    print('Trackpad, two-finger scroll, automatic quality and drag release OK')
    await tap('#type')
    await page.fill('#txt','字'*101)
    assert await page.is_disabled('#send')
    assert len(await page.input_value('#txt'))==101
    await page.fill('#txt','文字 테스트')
    await tap('#send')
    await wait_for(lambda: events()[-1].get('v')=='文字 테스트')
    await tap('#media')
    await shot('remote')
    await tap('#playpause')
    await wait_for(lambda: events()[-1].get('v')=='play_pause')
    await tap('[data-key=page_down]')
    await wait_for(lambda: events()[-1].get('v')=='page_down')
    host.session.revoke()
    await page.wait_for_function('!control')
    assert await page.is_hidden('#remote') and await page.is_hidden('#media')
    count=len(events())
    await page.touchscreen.tap(195,422)
    await page.wait_for_timeout(200)
    assert len(events())==count
    host.lost()
    await page.wait_for_function("!$('home').hidden")
    await page.wait_for_function("ready && !$('stage').hidden")
    assert host.session.mode=='view' and host.session.resumed
    print('Text, media, revoke, view-only recovery OK')
    await tap('#end')
    await wait_for(lambda: host.session is None)
    await page.goto('http://' + host.endpoint + '/#' + host.pin)
    await page.wait_for_function("$('code').textContent.length===6")
    host.session.approve('control')
    await page.wait_for_function('ready')
    await page.focus('#end')
    await page.keyboard.press('Enter')
    await wait_for(lambda: host.session is None)
    assert len(events())==count and not host.saved
    print('Keyboard disconnect without passing Enter to host OK')


if __name__=='__main__':
    asyncio.run(run())
