"""Private-network fallback. No VPN or public connection required."""
from types import SimpleNamespace
import unittest
from unittest.mock import Mock, patch

from aiohttp import web
from core import Host, local, tail_addresses, tail_ip
from i18n import client_page


def interface(name, ip):
    return SimpleNamespace(nice_name=name, ips=[SimpleNamespace(is_IPv4=True, ip=ip)])


class TailnetTests(unittest.IsolatedAsyncioTestCase):
    def setUp(self):
        self.host = Host(Mock())
        self.ip = '100.75.1.10'

    async def asyncTearDown(self):
        await self.host.shutdown()

    def test_shared_address_not_automatically_trusted(self):
        for ip in ['100.63.255.255', '100.128.0.1', '192.168.1.2', '::1', None]:
            self.assertFalse(tail_ip(ip))
        self.assertTrue(tail_ip(self.ip))
        self.assertFalse(local(self.ip))
        self.assertFalse(self.host.allowed_peer(self.ip))
        with patch('core.ifaddr.get_adapters', return_value=[
                interface('5G', self.ip), interface('Tailscale Tunnel', '10.1.2.3'),
                interface('Ethernet', '100.64.4.4'), interface('Tailscale', '100.78.3.1')]):
            self.assertEqual(tail_addresses(), ['100.78.3.1'])

    async def test_fail_closed_without_adapter(self):
        with patch('core.tail_addresses',return_value=[]):
            with self.assertRaises(OSError):
                await self.host.start(self.ip,tail=True)
            with self.assertRaises(OSError):
                await self.host.start(self.ip)
            self.assertFalse(self.host.starting)
            self.assertIsNone(self.host.runner)

    async def test_mode_isolation(self):
        h = self.host
        h.auto = h.fixed = True
        with patch('core.tail_addresses',return_value=[self.ip]), patch.object(h, '_listen') as listen:
            await h.start(self.ip,tail=True)
            listen.assert_awaited_once_with(self.ip,48620,True)
            self.assertFalse(h.auto or h.fixed)
            h.tail = self.ip
            self.assertTrue(h.allowed_peer('100.117.2.2'))
            self.assertFalse(h.allowed_peer('192.168.1.2'))
            self.assertFalse(h.allowed_peer('127.0.0.1'))
            self.assertFalse(h.allowed_peer('203.0.113.2'))
        with patch('core.tail_addresses',return_value=[]):
            self.assertFalse(h.allowed_peer('100.117.2.2'))
            with self.assertRaises(web.HTTPForbidden):
                await h.offer(SimpleNamespace(remote='100.117.2.2'))

    async def test_startup_exclusion(self):
        h = self.host
        with patch.object(h, '_listen',side_effect=lambda *args: None):
            h.starting = True
            with self.assertRaises(RuntimeError):
                h.invite_online()
            with self.assertRaises(RuntimeError):
                await h.start('127.0.0.1')

    def test_pairing_page(self):
        page = client_page(tail=True)
        self.assertIn('DirectLink / Tailscale',page)
        self.assertNotIn('<meta name="directlink-internet"',page)
        self.assertNotIn('DirectLink / Tailscale',client_page())
