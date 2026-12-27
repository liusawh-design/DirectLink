"""Local catalogs shared by the Windows host and browser."""
import json
import locale
import os
import sys
from pathlib import Path

LANGUAGES = {'zh-CN': '简体中文', 'zh-TW': '繁體中文', 'en': 'English',
             'ja': '日本語', 'ko': '한국어'}
CATALOGS = {
    code: json.loads((Path(__file__).parent / 'locales' / f'{code}.json').read_text('utf-8'))
    for code in LANGUAGES
}


def match_language(tag):
    parts = (tag or '').lower().replace('_', '-').split('.')[0].split('-')
    if parts[0] == 'zh':
        if 'hans' in parts:
            return 'zh-CN'
        return 'zh-TW' if set(parts) & {'tw', 'hk', 'mo', 'hant'} else 'zh-CN'
    return parts[0] if parts[0] in LANGUAGES else 'en'


def system_language():
    if sys.platform == 'win32':
        import ctypes
        lang_id = ctypes.windll.kernel32.GetUserDefaultUILanguage()
        tag = locale.windows_locale.get(lang_id)
        if tag:
            return match_language(tag)
    return match_language(locale.getlocale()[0])


def preference_path():
    return Path(os.environ.get('LOCALAPPDATA') or Path.home() / '.config') / 'DirectLink' / 'language.txt'


def load_language():
    try:
        saved = preference_path().read_text('utf-8').strip()
        if saved in LANGUAGES:
            return saved
    except (OSError, UnicodeError):
        pass
    return system_language()


def save_language(code):
    if code in LANGUAGES:
        try:
            path = preference_path()
            path.parent.mkdir(parents=True, exist_ok=True)
            path.write_text(code, encoding='utf-8')
        except OSError:
            pass  # Language switching works even on a read-only profile.


def client_page(*,tail=False):
    data = {'names': LANGUAGES, 'messages': {k: v['web'] for k, v in CATALOGS.items()}}
    if tail:
        data['messages'] = {k: dict(v, lan='DirectLink / Tailscale', hint=v['tail_hint'])
                            for k, v in data['messages'].items()}
    payload = json.dumps(data, ensure_ascii=False).replace('<', r'\u003c')
    template = Path(__file__).with_name('client.html').read_text('utf-8')
    return template.replace('/*LANGUAGE_DATA*/', payload)
