"""Host regressions using local fakes only. No desktop capture or real input."""
import asyncio
import json
import unittest
from types import SimpleNamespace
from unittest.mock import Mock, call, patch

from core import Controls, Host, Session, adapters


class InputTests(unittest.TestCase):
    def test_remote_whitelist_and_release(self):
        controls = Controls.__new__(Controls)
        controls.mouse = Mock()
        controls.kb = Mock()
        controls.keys = Mock()
        controls.buttons = Mock()
        controls.held = False
        expected = []
        for key in ('play_pause', 'volume_up', 'volume_down', 'volume_mute'):
            controls.apply({'k': 'media', 'v': key}, None)
            expected.append(call(getattr(controls.keys, 'media_' + key)))
        for key in ('page_up', 'page_down'):
            controls.apply({'k': 'key', 'v': key}, None)
            expected.append(call(getattr(controls.keys, key)))
        for action in ('media', 'key'):
            controls.apply({'k': action, 'v': 'unsupported'}, None)
        self.assertEqual(controls.kb.tap.call_args_list, expected)
        controls.apply({'k': 'down', 'x': .2, 'y': .3}, (120, 90))
        controls.apply({'k': 'release'}, None)
        controls.apply({'k': 'release'}, None)
        controls.mouse.release.assert_called_once_with(controls.buttons.left)
        self.assertFalse(controls.held)

    def test_prefer_lan_and_keep_manual_options(self):
        def entry(name, ip):
            return SimpleNamespace(nice_name=name, ips=[SimpleNamespace(is_IPv4=True, ip=ip)])

        items = [entry('VPN', '10.0.0.2'), entry('Ethernet', '192.168.7.4'),
                 entry('Duplicate', '192.168.7.4'), entry('Test', '192.0.2.1')]
        with patch('core.ifaddr.get_adapters', return_value=items):
            self.assertEqual(list(adapters()), ['192.168.7.4', '10.0.0.2', '127.0.0.1'])
            self.assertEqual(adapters()['192.168.7.4'], 'Ethernet')
        with patch('core.ifaddr.get_adapters', return_value=[]):
            self.assertEqual(list(adapters()), ['127.0.0.1'])


class PermissionTests(unittest.IsolatedAsyncioTestCase):
    def setUp(self):
        self.log = Mock()
        self.host = Host(lambda: None, self.log)
        self.host.fixed = self.host.auto = True

    def connect(self):
        self.host.session = session = Session(self.host, '127.0.0.1')
        session.channel = Mock()
        return session

    async def asyncTearDown(self):
        await self.host.shutdown()
        await asyncio.sleep(.05)

    async def test_revoke_survives_reconnect(self):
        with patch('core.Controls') as fake:
            s = self.connect()
            s.approve('control')
            s.revoke()
            s.revoke()
            self.assertEqual(json.loads(s.channel.send.call_args.args[0]),
                             {'mode': 'view', 'token': s.token})
            s.message('{"k":"media","v":"play_pause"}')
            s.approve('control')
            self.assertIsNone(s.controls)
            self.host.lost()
            self.assertEqual(self.host.saved[2], 'view')
            resumed = self.connect()
            resumed.message(json.dumps({'k': 'resume', 'token': s.token}))
            resumed.message('{"k":"key","v":"page_down"}')
            self.assertTrue(resumed.resumed)
            self.assertEqual(resumed.mode, 'view')
            self.assertIsNone(resumed.controls)
            fake.return_value.release.assert_called_once()
            fake.return_value.apply.assert_not_called()
            self.assertEqual(self.log.call_args_list,
                             [call(s.ip, 'control', False), call(s.ip, 'revoked', False),
                              call(s.ip, 'view', True)])

    async def test_revoke_channel_failure_ends_session(self):
        with patch('core.Controls') as fake:
            s = self.connect()
            s.approve('control')
            s.channel.send.side_effect = RuntimeError('channel closed')
            s.revoke()
            fake.return_value.release.assert_called_once()
            self.assertIsNone(self.host.session)
            self.assertIsNone(self.host.saved)

    async def test_cancel_recovery_preserves_invite_but_requires_new_approval(self):
        pin = self.host.pin
        session = self.connect()
        session.approve('view')
        self.host.lost()
        self.host.cancel_restore()
        self.assertIsNone(self.host.saved)
        self.assertEqual(self.host.pin, pin)
        retry = self.connect()
        retry.message(json.dumps({'k': 'resume', 'token': session.token}))
        self.assertIsNone(retry.mode)
        self.assertIsNone(self.host.session)
