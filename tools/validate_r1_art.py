#!/usr/bin/env python3
"""Verify R1 dimensions, scene hook and exact packed image replacement."""
import base64
import hashlib
import io
import re
from pathlib import Path
from PIL import Image

ROOT = Path(__file__).resolve().parents[1]
ART = ROOT / 'assets/art/reworks/r1'

def main():
    paths = [ROOT / 'assets/cg_gongshuidai.png', ROOT / 'assets/cg_gongshuidai.webp',
             ART / 'runtime/cg_gongshuidai.png']
    for path in paths:
        with Image.open(path) as image:
            image.load()
            assert image.size == (1920, 1080), (path, image.size)
            assert image.mode == 'RGB', (path, image.mode)
    assert paths[0].read_bytes() == paths[2].read_bytes()
    assert hashlib.sha256(paths[1].read_bytes()).digest() != hashlib.sha256((ART / 'previous/cg_gongshuidai.webp').read_bytes()).digest()
    html = (ROOT / '穿越鳌太线_单文件版.html').read_text(encoding='utf-8')
    old = (ART / 'previous/穿越鳌太线_单文件版.html').read_text(encoding='utf-8')
    pattern = r'("cg_gongshuidai": ")data:image/webp;base64,([^"]+)(\")'
    found = re.findall(pattern, html)
    assert len(found) == 1
    assert re.sub(pattern, 'IMAGE', html) == re.sub(pattern, 'IMAGE', old), 'Non-image HTML content changed'
    actual = base64.b64decode(found[0][1])
    with Image.open(paths[1]) as image:
        resized = image.resize((1280, 720), Image.Resampling.LANCZOS)
        expected = io.BytesIO()
        resized.save(expected, 'WEBP', quality=78, method=2)
    assert actual == expected.getvalue(), 'Packed bitmap differs from new export'
    with Image.open(io.BytesIO(actual)) as image:
        image.load()
        assert image.size == (1280, 720)
    index = (ROOT / 'index.html').read_text(encoding='utf-8')
    assert re.search(r'scene\("d5_su",\{[^\n]*bg:"cg_gongshuidai"', index)
    print('PASS: 1920x1080 RGB PNG/WebP; D5 scene hook retained')
    print('PASS: packed 1280x720 bitmap exactly matches new runtime export')
    print('PASS: all other single-file HTML bytes preserved; previous image backed up')

if __name__ == '__main__':
    main()
