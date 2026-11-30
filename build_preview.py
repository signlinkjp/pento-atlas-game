#!/usr/bin/env python3
"""Build the standalone browser preview HTML from index.html and the runtime scripts.

The preview inlines every script of the shipped web app so a single file can be opened
offline and driven by the Chromium suites. `const ATLAS_PREVIEW=true;` marks it as the
development preview build (PRO can be toggled without StoreKit).
"""
from pathlib import Path
import sys

D = Path(__file__).resolve().parent
VERSION = 'v0.28.0'
SCRIPTS = ['data-expanded.js', 'locales.js', 'knowledge.js', 'heritage.js', 'clear-art.js']


def preview_html(root=D):
    """Return index.html with every <script src> replaced by the script body."""
    s = (root / 'index.html').read_text()
    for name in SCRIPTS:
        marker = f'<script src="{name}"></script>'
        assert marker in s, name
        inline = 'const ATLAS_PREVIEW=true;\n' if name == 'data-expanded.js' else ''
        s = s.replace(marker, '<script>' + inline + (root / name).read_text() + '</script>')
    assert '<script src=' not in s, 'every script must be inlined'
    return s


def build(root=D, version=VERSION):
    out = root / f'PENTO-ATLAS-{version}.html'
    out.write_text(preview_html(root))
    return out


if __name__ == '__main__':
    version = sys.argv[1] if len(sys.argv) > 1 else VERSION
    path = build(D, version)
    print('wrote', path.name, path.stat().st_size)
