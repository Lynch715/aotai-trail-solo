#!/usr/bin/env python3
"""Normalize the six gap-list character assets and build runtime previews."""

from __future__ import annotations

from pathlib import Path

from PIL import Image, ImageDraw, ImageFont, ImageOps


ROOT = Path(__file__).resolve().parents[1]
ART = ROOT / "assets" / "art" / "gaps"
SOURCE = ART / "source" / "selected"
MASTER = ART / "master" / "characters"
RUNTIME = ART / "runtime" / "characters"
THUMBS = ART / "thumbnails" / "characters"
PREVIEW = ART / "preview"

ASSETS = {
    "char_hunter.png": "老猎户（火车老人）",
    "char_majianguo.png": "马建国（胡子驴友）",
    "char_laozhou.png": "老周（救援队长）",
    "char_suwan_06_crying.png": "苏晚·摊牌痛哭",
    "char_linye_mom.png": "林野妈妈（背影）",
    "char_dog.png": "土狗·雪中奔跑",
}


def font(size: int) -> ImageFont.FreeTypeFont | ImageFont.ImageFont:
    for path in (
        Path("/System/Library/Fonts/PingFang.ttc"),
        Path("/Users/ruis/Library/Fonts/NotoSansCJKsc-Medium.otf"),
    ):
        if path.exists():
            return ImageFont.truetype(str(path), size)
    return ImageFont.load_default()


def contain_rgba(path: Path, size: tuple[int, int]) -> Image.Image:
    with Image.open(path) as source:
        subject = ImageOps.contain(source.convert("RGBA"), size, Image.Resampling.LANCZOS)
    canvas = Image.new("RGBA", size, (0, 0, 0, 0))
    canvas.alpha_composite(subject, ((size[0] - subject.width) // 2, (size[1] - subject.height) // 2))
    return canvas


def save_png(image: Image.Image, path: Path) -> None:
    path.parent.mkdir(parents=True, exist_ok=True)
    image.save(path, "PNG", optimize=True)


def checker(size: tuple[int, int], step: int = 24) -> Image.Image:
    image = Image.new("RGB", size, "#182332")
    draw = ImageDraw.Draw(image)
    for y in range(0, size[1], step):
        for x in range(0, size[0], step):
            if (x // step + y // step) % 2:
                draw.rectangle((x, y, x + step - 1, y + step - 1), fill="#253448")
    return image


def build_contact_sheet() -> None:
    cell_w, image_h, caption_h, columns = 420, 672, 54, 3
    rows = 2
    sheet = Image.new("RGB", (cell_w * columns, (image_h + caption_h) * rows), "#111820")
    draw = ImageDraw.Draw(sheet)
    label_font = font(21)
    for index, (name, caption) in enumerate(ASSETS.items()):
        x = (index % columns) * cell_w
        y = (index // columns) * (image_h + caption_h)
        bg = checker((cell_w, image_h))
        portrait = contain_rgba(RUNTIME / name, (400, 640))
        bg.paste(portrait, ((cell_w - portrait.width) // 2, 16), portrait)
        sheet.paste(bg, (x, y))
        draw.rectangle((x, y + image_h, x + cell_w, y + image_h + caption_h), fill="#1E2A3A")
        draw.text((x + 14, y + image_h + 12), caption, font=label_font, fill="#E2E6EA")
    PREVIEW.mkdir(parents=True, exist_ok=True)
    sheet.save(PREVIEW / "gap_characters_contact_sheet.png", "PNG", optimize=True)


def main() -> None:
    for name in ASSETS:
        image = contain_rgba(SOURCE / name, (1000, 1600))
        save_png(image, MASTER / name)
        save_png(image, RUNTIME / name)
        save_png(image, ROOT / "assets" / name)
        save_png(image.resize((500, 800), Image.Resampling.LANCZOS), THUMBS / name)
        image.save(ROOT / "assets" / Path(name).with_suffix(".webp"), "WEBP", quality=92, method=6)
    build_contact_sheet()
    print("PASS")
    print("- 6 RGBA PNG masters/runtime exports at 1000x1600")
    print("- 6 root PNGs + 6 transparent WebPs + 6 thumbnails")
    print("- transparency inspection contact sheet built")


if __name__ == "__main__":
    main()
