#!/usr/bin/env python3
"""Losslessly recompress the bundled clear-art PNGs (identical pixels, smaller data URLs)."""
import base64
import io
import json
from pathlib import Path
from PIL import Image, ImageFile

ImageFile.LOAD_TRUNCATED_IMAGES = False
D = Path(__file__).resolve().parent
p = D / 'clear-art.js'
head, body = p.read_text().split('=', 1)
art = json.loads(body.strip().rstrip(';'))
before = after = 0
out = {}
for code, (w, h, src) in art.items():
    raw = base64.b64decode(src.split(',', 1)[1])
    im = Image.open(io.BytesIO(raw))
    im.load()
    pixels = im.tobytes()
    mode, size = im.mode, im.size
    buf = io.BytesIO()
    im.save(buf, 'PNG', optimize=True)
    packed = buf.getvalue()
    check = Image.open(io.BytesIO(packed))
    check.load()
    assert check.mode == mode and check.size == size and check.tobytes() == pixels, code
    assert Image.open(io.BytesIO(raw)).size == (w, h), code
    before += len(raw)
    after += len(packed)
    out[code] = [w, h, 'data:image/png;base64,' + base64.b64encode(packed).decode()]
p.write_text(head + '=' + json.dumps(out, ensure_ascii=False, separators=(',', ':')) + ';\n')
print(f'clear-art.js: {len(art)} images, {before/1024/1024:.2f} MB -> {after/1024/1024:.2f} MB ({(1-after/before)*100:.1f}% smaller, pixels identical)')
