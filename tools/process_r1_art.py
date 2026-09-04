#!/usr/bin/env python3
"""Export the approved R1 replacement CG without changing game logic."""
from pathlib import Path
import base64
import io
import re
import shutil
from PIL import Image, ImageOps

ROOT = Path(__file__).resolve().parents[1]
ART = ROOT / 'assets/art/reworks/r1'

def main():
    with Image.open(ART / 'source/cg_gongshuidai_generated.png') as source:
        final = ImageOps.fit(source.convert('RGB'), (1920, 1080), Image.Resampling.LANCZOS)
    final.save(ART / 'runtime/cg_gongshuidai.png', optimize=True)
    final.save(ROOT / 'assets/cg_gongshuidai.png', optimize=True)
    final.save(ROOT / 'assets/cg_gongshuidai.webp', 'WEBP', quality=92, method=6)
    print('PASS: exported opaque 1920x1080 PNG + WebP')
    # Patch only the packed bitmap: preserve independent user edits in both HTML files.
    packed = ROOT / '穿越鳌太线_单文件版.html'
    original = packed.read_text(encoding='utf-8')
    pattern = r'("cg_gongshuidai": ")data:image/webp;base64,[^"]+(\")'
    if len(re.findall(pattern, original)) != 1:
        raise RuntimeError('Expected exactly one packed cg_gongshuidai entry')
    backup = ART / 'previous/穿越鳌太线_单文件版.html'
    if not backup.exists():
        shutil.copy2(packed, backup)
    with Image.open(ROOT / 'assets/cg_gongshuidai.webp') as runtime:
        embedded = runtime.resize((1280, 720), Image.Resampling.LANCZOS)
        buf = io.BytesIO()
        embedded.save(buf, 'WEBP', quality=78, method=2)
    uri = 'data:image/webp;base64,' + base64.b64encode(buf.getvalue()).decode()
    updated = re.sub(pattern, lambda match: match[1] + uri + match[2], original)
    packed.write_text(updated, encoding='utf-8')
    assert re.sub(pattern, 'PACKED_IMAGE', updated) == re.sub(pattern, 'PACKED_IMAGE', original)
    print('PASS: single-file bitmap replaced; all other HTML content preserved')

if __name__ == '__main__':
    main()
