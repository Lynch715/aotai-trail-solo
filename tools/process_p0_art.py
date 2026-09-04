#!/usr/bin/env python3
"""Build runtime-sized P0 art, deterministic labels, thumbnails and preview."""

from __future__ import annotations

from pathlib import Path
from PIL import Image, ImageDraw, ImageFont, ImageOps


ROOT = Path(__file__).resolve().parents[1]
ART = ROOT / "assets" / "art" / "p0"
MASTER = ART / "master"
RUNTIME = ART / "runtime"
THUMBS = ART / "thumbnails"
PREVIEW = ART / "preview"

FONT_REGULAR = Path("/Users/ruis/Library/Fonts/NotoSansCJKsc-Regular.otf")
FONT_MEDIUM = Path("/Users/ruis/Library/Fonts/NotoSansCJKsc-Medium.otf")
FONT_BOLD = Path("/Users/ruis/Library/Fonts/NotoSansCJKsc-Bold.otf")

SCENES = [
    "bg_d1_01_jingshipai.png",
    "bg_d1_02_huoshaopo.png",
    "bg_d1_03_yaopeng.png",
    "bg_d1_04_2900camp.png",
    "bg_shop.png",
    "bg_d4_02_shihaiwu.png",
    "cg_huangzhangpeng.png",
]

CAPTIONS = {
    "bg_d1_01_jingshipai.png": "D1 封禁警示牌夜景",
    "bg_d1_02_huoshaopo.png": "D1 火烧坡陡坡",
    "bg_d1_03_yaopeng.png": "D1 药棚营地黄昏",
    "bg_d1_04_2900camp.png": "D1 2900营地星空",
    "bg_shop.png": "户外补给店内景",
    "ui_map_labeled.png": "鳌太线手绘地图（标注版）",
    "bg_d4_02_shihaiwu.png": "D4 石海白雾",
    "cg_huangzhangpeng.png": "黄帐篷事件（远景）",
}

ROUTE_DAYS = [
    ("D1", "塘口村 → 火烧坡 → 药棚营地 → 2900营地"),
    ("D2", "盆景园 → 白起庙 → 导航架（鳌山顶） → 荞麦梁"),
    ("D3", "西跑马梁 → 药王庙 → 麦秸岭 → 水窝子营地"),
    ("D4", "遇难山友纪念碑 → 飞机梁 → 梁一二三峰 → 2800营地"),
    ("D5", "金字塔 → 塔一二三 → 西塬营地 → 太白梁 → 东塬营地"),
    ("D6", "万仙阵 → 雷公庙 → 东跑马梁 → 三官殿 → 二爷海 → 拔仙台"),
    ("D7", "大爷海 → 大文公庙 → 放羊寺 → 明星寺 → 平安寺 → 神仙洞 → 南塬村"),
]


def font(path: Path, size: int) -> ImageFont.FreeTypeFont:
    if not path.exists():
        raise FileNotFoundError(f"Missing required font: {path}")
    return ImageFont.truetype(str(path), size=size)


def fit_rgb(path: Path, size: tuple[int, int]) -> Image.Image:
    with Image.open(path) as src:
        rgb = src.convert("RGB")
        return ImageOps.fit(rgb, size, method=Image.Resampling.LANCZOS, centering=(0.5, 0.5))


def add_warning_sign_text(image: Image.Image) -> None:
    draw = ImageDraw.Draw(image, "RGBA")
    # The generated sign occupies this centered region in the normalized 1920x1080 frame.
    draw.rounded_rectangle((772, 586, 1070, 742), radius=8, fill=(98, 31, 28, 36))
    title = font(FONT_BOLD, 42)
    sub = font(FONT_MEDIUM, 24)
    draw.text((921, 612), "禁止穿越", font=title, anchor="mm", fill=(224, 224, 216, 220),
              stroke_width=1, stroke_fill=(62, 27, 24, 180))
    draw.text((921, 674), "保护区核心区 · 请立即返回", font=sub, anchor="mm",
              fill=(218, 216, 204, 210), stroke_width=1, stroke_fill=(62, 27, 24, 160))


def wrap_text(draw: ImageDraw.ImageDraw, text: str, fnt: ImageFont.FreeTypeFont, max_width: int) -> list[str]:
    lines: list[str] = []
    current = ""
    for token in text.split(" → "):
        candidate = token if not current else f"{current} → {token}"
        if draw.textlength(candidate, font=fnt) <= max_width:
            current = candidate
        else:
            if current:
                lines.append(current)
            current = token
    if current:
        lines.append(current)
    return lines


def draw_day_card(draw: ImageDraw.ImageDraw, xy: tuple[int, int], size: tuple[int, int], day: str, route: str) -> None:
    x, y = xy
    w, h = size
    draw.rounded_rectangle((x, y, x + w, y + h), radius=12,
                           fill=(30, 42, 58, 210), outline=(217, 220, 222, 210), width=2)
    day_font = font(FONT_BOLD, 25)
    route_font = font(FONT_REGULAR, 18)
    draw.text((x + 18, y + 14), day, font=day_font, fill=(227, 178, 60, 255))
    lines = wrap_text(draw, route, route_font, w - 88)
    for index, line in enumerate(lines[:3]):
        draw.text((x + 74, y + 14 + index * 25), line, font=route_font,
                  fill=(239, 240, 238, 255))


def build_labeled_map(base: Image.Image) -> Image.Image:
    out = base.copy()
    draw = ImageDraw.Draw(out, "RGBA")
    title_font = font(FONT_BOLD, 40)
    small_font = font(FONT_REGULAR, 18)
    draw.rounded_rectangle((34, 26, 470, 116), radius=14, fill=(30, 42, 58, 218),
                           outline=(217, 220, 222, 220), width=2)
    draw.text((58, 34), "鳌太线 · 七日路线", font=title_font, fill=(239, 240, 238, 255))
    draw.text((58, 84), "绿色虚线为下撤方向 · 路线示意非导航用途", font=small_font,
              fill=(217, 220, 222, 245))

    card_w, card_h = 475, 98
    positions = [(34 + i * 493, 130) for i in range(4)] + [(280 + i * 493, 242) for i in range(3)]
    for (day, route), pos in zip(ROUTE_DAYS, positions):
        draw_day_card(draw, pos, (card_w, card_h), day, route)
    return out


def save_png(image: Image.Image, path: Path) -> None:
    path.parent.mkdir(parents=True, exist_ok=True)
    image.save(path, format="PNG", optimize=True)


def make_contact_sheet(paths: list[Path]) -> None:
    cell_w, image_h, caption_h = 512, 288, 48
    canvas = Image.new("RGB", (cell_w * 4, (image_h + caption_h) * 2), "#111820")
    draw = ImageDraw.Draw(canvas)
    caption_font = font(FONT_MEDIUM, 23)
    for index, path in enumerate(paths):
        x = (index % 4) * cell_w
        y = (index // 4) * (image_h + caption_h)
        tile = fit_rgb(path, (cell_w, image_h))
        canvas.paste(tile, (x, y))
        draw.rectangle((x, y + image_h, x + cell_w, y + image_h + caption_h), fill="#1E2A3A")
        draw.text((x + 16, y + image_h + 10), CAPTIONS[path.name], font=caption_font, fill="#D9DCDE")
    save_png(canvas, PREVIEW / "p0_contact_sheet.png")


def main() -> None:
    RUNTIME.mkdir(parents=True, exist_ok=True)
    THUMBS.mkdir(parents=True, exist_ok=True)
    PREVIEW.mkdir(parents=True, exist_ok=True)

    for name in SCENES:
        image = fit_rgb(MASTER / name, (1920, 1080))
        if name == "bg_d1_01_jingshipai.png":
            add_warning_sign_text(image)
        save_png(image, RUNTIME / name)
        save_png(ImageOps.fit(image, (1280, 720), method=Image.Resampling.LANCZOS), THUMBS / name)

    map_base = fit_rgb(MASTER / "ui_map.png", (2048, 1024))
    save_png(map_base, RUNTIME / "ui_map_base.png")
    labeled_map = build_labeled_map(map_base)
    save_png(labeled_map, RUNTIME / "ui_map_labeled.png")
    save_png(ImageOps.fit(labeled_map, (1280, 640), method=Image.Resampling.LANCZOS),
             THUMBS / "ui_map_labeled.png")

    preview_paths = [
        RUNTIME / "bg_d1_01_jingshipai.png",
        RUNTIME / "bg_d1_02_huoshaopo.png",
        RUNTIME / "bg_d1_03_yaopeng.png",
        RUNTIME / "bg_d1_04_2900camp.png",
        RUNTIME / "bg_shop.png",
        RUNTIME / "ui_map_labeled.png",
        RUNTIME / "bg_d4_02_shihaiwu.png",
        RUNTIME / "cg_huangzhangpeng.png",
    ]
    make_contact_sheet(preview_paths)


if __name__ == "__main__":
    main()
