#!/usr/bin/env python3
"""Check that every local asset / internal link referenced in generated HTML exists."""
import re
from pathlib import Path
from urllib.parse import urlparse, unquote

ROOT = Path(__file__).resolve().parent
SITE = ROOT / 'site'

PATTERN = re.compile(r'(?:src|href)="([^"]+)"')

def resolve(url, page):
    """Return a filesystem path for a local URL, or None to skip."""
    if not url or url.startswith(('#', 'mailto:', 'tel:', 'javascript:', 'data:')):
        return None
    if url.startswith(('http://', 'https://', '//')):
        return None
    path = urlparse(url).path
    path = unquote(path)
    if not path.startswith('/'):
        # relative to the page's directory
        path = '/' + str((page.parent / path).as_posix()).lstrip('/')
    target = SITE / path.lstrip('/')
    # a trailing slash => directory index
    if path.endswith('/'):
        target = target / 'index.html'
    return target

missing = {}
checked = 0
for page in sorted(SITE.rglob('*.html')):
    text = page.read_text(encoding='utf-8')
    for url in PATTERN.findall(text):
        target = resolve(url, page)
        if target is None:
            continue
        checked += 1
        if not target.exists():
            missing.setdefault(str(target.relative_to(SITE)), []).append(
                str(page.relative_to(SITE)) + ' -> ' + url)

print('checked', checked, 'local references across', len(list(SITE.rglob('*.html'))), 'pages')
if missing:
    print('MISSING', len(missing), 'targets:')
    for target, refs in sorted(missing.items()):
        print('  ', target, ' referenced', len(refs), 'x e.g.', refs[0])
else:
    print('OK: all local references resolve.')
