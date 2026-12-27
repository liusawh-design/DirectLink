"""Generate the standalone GitHub Pages internet client from the LAN UI and catalogs."""
from pathlib import Path
from i18n import client_page


def internet_page():
    meta = """<meta name="directlink-internet" content="1">
<meta name="referrer" content="no-referrer">
<meta name="robots" content="noindex,nofollow">
<meta http-equiv="Content-Security-Policy" content="default-src 'none'; connect-src https://ppng.io; script-src 'unsafe-inline'; style-src 'unsafe-inline'; img-src data:; media-src blob:; base-uri 'none'; form-action 'none'">"""
    return client_page().replace('<meta name="viewport"', meta + '\n<meta name="viewport"', 1)


if __name__ == '__main__':
    Path(__file__).with_name('docs').joinpath('connect-v1.html').write_bytes(internet_page().encode())
