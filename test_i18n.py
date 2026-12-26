import re
import tempfile
import unittest
from pathlib import Path
from unittest.mock import patch

import i18n


class LanguageTests(unittest.TestCase):
    def test_regions(self):
        cases = {'zh_HK': 'zh-TW', 'zh-Hant': 'zh-TW', 'zh-Hans-HK': 'zh-CN',
                 'zh_CN.UTF-8': 'zh-CN', 'ja-JP': 'ja', 'ko_KR': 'ko',
                 'en-AU': 'en', 'fr-FR': 'en', None: 'en'}
        for tag, code in cases.items():
            self.assertEqual(i18n.match_language(tag), code)

    def test_catalogs(self):
        for catalog in i18n.CATALOGS.values():
            for section in ('host', 'web'):
                entries = catalog[section]
                self.assertEqual(entries.keys(), i18n.CATALOGS['en'][section].keys())
                self.assertTrue(all(value.strip() for value in entries.values()))
            self.assertIn('42', catalog['host']['remaining'].format(seconds=42))
            self.assertNotEqual(catalog['host']['view'], catalog['host']['control'])
            self.assertNotEqual(catalog['web']['active'], catalog['web']['readonly'])

    def test_preference(self):
        with tempfile.TemporaryDirectory() as folder, \
                patch('i18n.preference_path', return_value=Path(folder) / 'language.txt'), \
                patch('i18n.system_language', return_value='ja'):
            self.assertEqual(i18n.load_language(), 'ja')
            i18n.save_language('ko')
            self.assertEqual(i18n.load_language(), 'ko')
            i18n.preference_path().write_bytes(b'\xff')
            self.assertEqual(i18n.load_language(), 'ja')

    def test_page(self):
        page = i18n.client_page()
        self.assertNotIn('/*LANGUAGE_DATA*/', page)
        keys = re.findall(r'data-(?:text|placeholder|label)="(\w+)"', page)
        for code, name in i18n.LANGUAGES.items():
            self.assertIn(name, page)
            self.assertTrue(set(keys) <= i18n.CATALOGS[code]['web'].keys())
