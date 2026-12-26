"""Local regression tests. No screen capture, OS input or listening sockets."""
import asyncio, json, time, unittest
from unittest.mock import Mock, patch
from core import Host, Session

class SessionTests(unittest.IsolatedAsyncioTestCase):
    def setUp(self):
        self.h = Host(lambda: None)

    def open(self, ip='127.0.0.1'):
        self.h.session = s = Session(self.h, ip)
        s.channel = Mock()
        return s

    async def asyncTearDown(self):
        await self.h.shutdown()
        await asyncio.sleep(.05)

    async def test_invites(self):
        self.h.renew()
        pin = self.h.pin
        self.h.expires = time.monotonic()-1
        self.h.tick()
        self.assertNotEqual(pin, self.h.pin)
        self.h.fixed = True
        self.h.renew()
        pin = self.h.pin
        self.open()
        self.h.stop()
        self.assertEqual(pin, self.h.pin)

    async def test_permissions(self):
        s = self.open()
        click = '{"k":"click","x":0.5,"y":0.5}'
        s.message(click)
        self.assertFalse(s.ready.is_set())
        s.approve('view')
        s.approve('control')
        s.message(click)
        self.assertIsNone(s.controls)
        self.h.stop()
        with patch('core.Controls') as fake:
            s = self.open()
            s.approve('control')
            s.message(click)
            self.h.stop()
            s.message(click)
            fake.return_value.apply.assert_called_once()
            fake.return_value.release.assert_called_once()

    async def test_reconnect(self):
        self.h.auto = self.h.fixed = True
        for case in ['wrong_token','expired','wrong_ip','manual','valid']:
            s = self.open()
            s.approve('view')
            if case == 'manual':
                self.h.stop()
            else:
                self.h.lost()
            if case == 'expired':
                with patch('core.time.monotonic',return_value=time.monotonic()+65):
                    self.h.tick()
            second = self.open('127.0.0.2' if case=='wrong_ip' else s.ip)
            second.message(json.dumps(dict(k='resume', token='bad' if case=='wrong_token' else s.token)))
            self.assertEqual(second.mode,'view' if case=='valid' else None)
            self.h.stop()

if __name__=='__main__':
    unittest.main()
