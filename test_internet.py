"""No public network access or screen capture in these tests."""
import asyncio
import os
import time
import unittest
from pathlib import Path
from unittest.mock import Mock, patch

from cryptography.exceptions import InvalidTag
from build_client import internet_page
from core import Host, Session
from internet import Invitation, ice_servers


class InternetTests(unittest.IsolatedAsyncioTestCase):
    def setUp(self):
        env = patch.dict(os.environ, {f'DIRECTLINK_TURN_{k}': '' for k in ('URL','USER','PASSWORD')})
        env.start()
        self.addCleanup(env.stop)
        self.host = Host(Mock())

    async def asyncTearDown(self):
        await self.host.shutdown()

    def test_static_client(self):
        page = internet_page()
        self.assertEqual(Path('docs/connect-v1.html').read_text('utf8'), page)
        self.assertIn('no-referrer', page)
        self.assertIn('directlink-internet', page)
        self.assertNotIn('/*LANGUAGE_DATA*/', page)

    def test_signaling_roundtrip(self):
        invite = Invitation()
        packet = invite.seal('offer', 'example').encode()
        self.assertEqual(invite.open('offer', packet), 'example')
        with self.assertRaises(InvalidTag):
            invite.open('answer', packet)
        with self.assertRaises(InvalidTag):
            Invitation().open('offer', packet)
        with self.assertRaises(ValueError):
            invite.open('offer', b'x'*70000)
        self.assertNotIn(invite.room, invite.link.split('#')[0])

    def test_turn_credentials_stay_local(self):
        self.assertEqual(len(ice_servers()), 1)
        with patch.dict(os.environ, DIRECTLINK_TURN_URL='turns:relay.example.org:5349?transport=tcp'):
            with self.assertRaises(ValueError):
                ice_servers()
            with patch.dict(os.environ, DIRECTLINK_TURN_USER='test', DIRECTLINK_TURN_PASSWORD='example-only'):
                current = Invitation()
                self.assertEqual(len(current.servers), 2)
                self.assertEqual(current.servers[1].credential, 'example-only')
                self.assertNotIn('example-only', current.link + internet_page())

    async def test_expiry_and_exclusive_modes(self):
        h = self.host
        h.fixed = h.auto = True
        with patch('internet.Invitation.run', new=lambda *args: asyncio.sleep(60)):
            h.invite_online()
            old = h.invitation
            self.assertFalse(h.fixed or h.auto or h.saved or h.runner)
            with self.assertRaises(RuntimeError):
                h.invite_online()
            with self.assertRaises(RuntimeError):
                await h.start('127.0.0.1')
            old.until = time.monotonic() - 1
            h.tick()
            await asyncio.sleep(0)
            self.assertIsNone(h.invitation)
            self.assertTrue(old.task.cancelled())
            self.assertEqual(h.info, 'wan_expired')
            h.invite_online()
            self.assertNotEqual(old.link, h.invitation.link)

    async def test_reject_and_late_approval(self):
        h = self.host
        with patch('internet.Invitation.run', new=lambda *args: asyncio.sleep(60)):
            h.invite_online()
            s = h.session = Session(h, 'Internet', h.invitation.servers)
            s.channel = Mock()
            s.message('{"k":"click","x":0.5,"y":0.5}')
            self.assertFalse(s.ready.is_set())
            h.stop()
            s.approve('control')
            self.assertIsNone(s.controls)
            self.assertIsNone(h.invitation)
            self.assertIsNone(h.saved)
            await s.pc.close()

    async def test_service_error_closes_invitation(self):
        with patch('internet.Invitation.receive', side_effect=TimeoutError):
            self.host.invite_online()
            await self.host.invitation.task
        self.assertEqual(self.host.info, 'wan_failed')
        self.assertIsNone(self.host.session)
        self.assertIsNone(self.host.invitation)
