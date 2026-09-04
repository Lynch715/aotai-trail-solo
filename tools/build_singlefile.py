# -*- coding: utf-8 -*-
"""打包单文件版：将 assets/*.webp 以 base64 内联进一个独立 html。
用法: python3 tools/build_singlefile.py [--max-width 1280] [--quality 78]
输出: 穿越鳌太线_单文件版.html
"""
import base64, io, os, re, sys, argparse
from PIL import Image

ROOT = os.path.dirname(os.path.dirname(os.path.abspath(__file__)))
ap = argparse.ArgumentParser()
ap.add_argument("--max-width", type=int, default=1280)
ap.add_argument("--quality", type=int, default=78)
args = ap.parse_args()

html = open(os.path.join(ROOT, "index.html"), encoding="utf-8").read()

# 1. 收集并压缩所有资源
data = {}
adir = os.path.join(ROOT, "assets")
cdir = os.path.join(ROOT, "tools", "_cache")
os.makedirs(cdir, exist_ok=True)
only = os.environ.get("ONLY", "")  # 分批: ONLY=0/1 只编码一半; 空=全部并组装
files = [f for f in sorted(os.listdir(adir)) if f.endswith(".webp")]
for i, f in enumerate(files):
    if only and i % 2 != int(only) % 2:
        continue
    name = f[:-5]
    src = os.path.join(adir, f)
    ck = os.path.join(cdir, "%s_%d_%d_%d.b64" % (name, args.max_width, args.quality, os.path.getsize(src)))
    if os.path.exists(ck):
        data[name] = open(ck).read()
        continue
    im = Image.open(src)
    if im.width > args.max_width:
        im = im.resize((args.max_width, int(im.height * args.max_width / im.width)), Image.LANCZOS)
    buf = io.BytesIO()
    im.save(buf, "WEBP", quality=args.quality, method=2)
    uri = "data:image/webp;base64," + base64.b64encode(buf.getvalue()).decode()
    open(ck, "w").write(uri)
    data[name] = uri
if only:
    print("cached batch", only, "->", len(data)); sys.exit(0)

# 2. 注入资源表与取用函数
inject = "const ASSET_DATA=" + repr(data).replace("'", '"') + ";\n" \
         + 'function assetSrc(n){return ASSET_DATA[n]||("assets/"+n+".webp");}\n'
html = html.replace('const SC = {};', inject + 'const SC = {};', 1)

# 3. 改写所有取图点
pairs = [
    ('img.src="assets/"+bgName+".webp";', 'img.src=assetSrc(bgName);'),
    ('img.src="assets/"+d.bgFallback+".webp";', 'img.src=assetSrc(d.bgFallback);'),
    ('ei.src="assets/"+cgName+".webp";', 'ei.src=assetSrc(cgName);'),
    ('ei.src="assets/"+d.cgFallback+".webp";', 'ei.src=assetSrc(d.cgFallback);'),
    ('photo.src="assets/"+photoName+".webp";', 'photo.src=assetSrc(photoName);'),
    ('por.src="assets/"+porName+".webp";', 'por.src=assetSrc(porName);'),
]
for old, new in pairs:
    assert html.count(old) == 1, (old, html.count(old))
    html = html.replace(old, new)
# 商店/背包图标（HTML字符串拼接处，出现2次）
icon_old = "'assets/icon_\"+id+\".webp'"
assert html.count(icon_old) == 2, html.count(icon_old)
html = html.replace(icon_old, "'\"+assetSrc(\"icon_\"+id)+\"'")
# 静态地图标签
old = '<img src="assets/ui_map.webp" alt="" onerror="this.style.display=\'none\'">'
assert html.count(old) == 1
html = html.replace(old, '<img id="mapimg" alt="">')
html = html.replace('function toggleMap(){',
                    'function toggleMap(){\n  const mi=document.getElementById("mapimg"); if(mi&&!mi.src)mi.src=assetSrc("ui_map");', 1)

out = os.path.join(ROOT, "穿越鳌太线_单文件版.html")
open(out, "w", encoding="utf-8").write(html)
print("images:", len(data), "| output:", out, "|", round(os.path.getsize(out) / 1e6, 1), "MB")
