#!/usr/bin/env python3
"""Build runtime PNGs, thumbnails and contact sheets for the P1 art batch."""

from pathlib import Path
from PIL import Image, ImageDraw, ImageFont, ImageOps


ROOT = Path(__file__).resolve().parents[1]
ART = ROOT / "assets" / "art" / "p1"
MASTER = ART / "master"
RUNTIME = ART / "runtime"
THUMBS = ART / "thumbnails"
PREVIEW = ART / "preview"
FONT = Path("/Users/ruis/Library/Fonts/NotoSansCJKsc-Medium.otf")

SCENES = [
    "bg_d2_01_penjingyuan.png",
    "bg_d2_02_baiqimiao.png",
    "bg_d2_03_daohangjia.png",
    "bg_d2_04_qiaomailiang.png",
    "bg_d3_01_xipaomaliang.png",
    "bg_d3_02_maijiling.png",
    "bg_d3_03_shuiwozi.png",
    "bg_d4_01_jinianbei.png",
    "bg_d4_03_feijiliang.png",
    "bg_d4_04_2800camp.png",
    "bg_d5_01_jinzita.png",
    "bg_d5_02_tajianrenji.png",
    "bg_d5_03_baofengxue.png",
    "bg_d5_04_dongyuan.png",
]

EVENTS = ["cg_huangzhangpeng_close.png"]

CHARACTERS = [
    "char_suwan_01_normal.png",
    "char_suwan_02_smile.png",
    "char_suwan_03_alert.png",
    "char_suwan_04_hypothermia.png",
    "char_suwan_05_farewell.png",
]

CAPTIONS = {
    "bg_d2_01_penjingyuan.png": "D2 盆景园迎客松",
    "bg_d2_02_baiqimiao.png": "D2 白起庙残垣",
    "bg_d2_03_daohangjia.png": "D2 导航架（鳌山顶）",
    "bg_d2_04_qiaomailiang.png": "D2 荞麦梁石海初现",
    "bg_d3_01_xipaomaliang.png": "D3 西跑马梁刃脊",
    "bg_d3_02_maijiling.png": "D3 麦秸岭双石地标",
    "bg_d3_03_shuiwozi.png": "D3 水窝子营地溪流",
    "bg_d4_01_jinianbei.png": "D4 遇难山友纪念碑",
    "bg_d4_03_feijiliang.png": "D4 飞机梁残骸传说地",
    "bg_d4_04_2800camp.png": "D4 2800营地雨夜",
    "bg_d5_01_jinzita.png": "D5 金字塔仰视",
    "bg_d5_02_tajianrenji.png": "D5 塔间刃脊俯拍",
    "bg_d5_03_baofengxue.png": "D5 太白梁暴风雪",
    "bg_d5_04_dongyuan.png": "D5 东塬营地雪后",
    "cg_huangzhangpeng_close.png": "黄帐篷事件（近景）",
    "char_suwan_01_normal.png": "苏晚·常态",
    "char_suwan_02_smile.png": "苏晚·微笑",
    "char_suwan_03_alert.png": "苏晚·警觉",
    "char_suwan_04_hypothermia.png": "苏晚·失温虚弱",
    "char_suwan_05_farewell.png": "苏晚·告别",
}


def load_font(size: int) -> ImageFont.FreeTypeFont:
    return ImageFont.truetype(str(FONT), size=size)


def save_png(image: Image.Image, path: Path) -> None:
    path.parent.mkdir(parents=True, exist_ok=True)
    image.save(path, "PNG", optimize=True)


def fit_scene(path: Path, size: tuple[int, int]) -> Image.Image:
    with Image.open(path) as image:
        return ImageOps.fit(image.convert("RGB"), size, Image.Resampling.LANCZOS)


def contain_rgba(path: Path, size: tuple[int, int]) -> Image.Image:
    with Image.open(path) as image:
        rgba = image.convert("RGBA")
        fitted = ImageOps.contain(rgba, size, Image.Resampling.LANCZOS)
    canvas = Image.new("RGBA", size, (0, 0, 0, 0))
    x = (size[0] - fitted.width) // 2
    y = (size[1] - fitted.height) // 2
    canvas.alpha_composite(fitted, (x, y))
    return canvas


def checkerboard(size: tuple[int, int], cell: int = 20) -> Image.Image:
    board = Image.new("RGB", size, "#273545")
    draw = ImageDraw.Draw(board)
    for y in range(0, size[1], cell):
        for x in range(0, size[0], cell):
            if (x // cell + y // cell) % 2:
                draw.rectangle((x, y, x + cell - 1, y + cell - 1), fill="#1E2A3A")
    return board


def build_scene_sheet(paths: list[Path]) -> Image.Image:
    cell_w, image_h, caption_h = 384, 216, 42
    sheet = Image.new("RGB", (cell_w * 5, (image_h + caption_h) * 3), "#111820")
    draw = ImageDraw.Draw(sheet)
    fnt = load_font(20)
    for i, path in enumerate(paths):
        x = (i % 5) * cell_w
        y = (i // 5) * (image_h + caption_h)
        tile = fit_scene(path, (cell_w, image_h))
        sheet.paste(tile, (x, y))
        draw.rectangle((x, y + image_h, x + cell_w, y + image_h + caption_h), fill="#1E2A3A")
        draw.text((x + 12, y + image_h + 8), CAPTIONS[path.name], font=fnt, fill="#D9DCDE")
    return sheet


def build_character_sheet(paths: list[Path]) -> Image.Image:
    cell_w, image_h, caption_h = 384, 500, 46
    sheet = Image.new("RGB", (cell_w * 5, image_h + caption_h), "#111820")
    draw = ImageDraw.Draw(sheet)
    fnt = load_font(22)
    for i, path in enumerate(paths):
        x = i * cell_w
        rgba = contain_rgba(path, (320, image_h))
        tile = checkerboard((cell_w, image_h), 20)
        tile.paste(rgba, ((cell_w - 320) // 2, 0), rgba)
        sheet.paste(tile, (x, 0))
        draw.rectangle((x, image_h, x + cell_w, image_h + caption_h), fill="#1E2A3A")
        draw.text((x + 14, image_h + 9), CAPTIONS[path.name], font=fnt, fill="#D9DCDE")
    return sheet


def main() -> None:
    for name in SCENES:
        runtime = fit_scene(MASTER / "scenes" / name, (1920, 1080))
        save_png(runtime, RUNTIME / "scenes" / name)
        save_png(ImageOps.fit(runtime, (1280, 720), Image.Resampling.LANCZOS),
                 THUMBS / "scenes" / name)

    for name in EVENTS:
        runtime = fit_scene(MASTER / "events" / name, (1920, 1080))
        save_png(runtime, RUNTIME / "events" / name)
        save_png(ImageOps.fit(runtime, (1280, 720), Image.Resampling.LANCZOS),
                 THUMBS / "events" / name)

    for name in CHARACTERS:
        runtime = contain_rgba(MASTER / "characters" / name, (1000, 1600))
        save_png(runtime, RUNTIME / "characters" / name)
        save_png(contain_rgba(RUNTIME / "characters" / name, (500, 800)),
                 THUMBS / "characters" / name)

    scene_paths = [RUNTIME / "scenes" / name for name in SCENES]
    scene_paths += [RUNTIME / "events" / name for name in EVENTS]
    char_paths = [RUNTIME / "characters" / name for name in CHARACTERS]
    scene_sheet = build_scene_sheet(scene_paths)
    character_sheet = build_character_sheet(char_paths)
    save_png(scene_sheet, PREVIEW / "p1_scenes_contact_sheet.png")
    save_png(character_sheet, PREVIEW / "p1_suwan_contact_sheet.png")
    combined = Image.new("RGB", (1920, scene_sheet.height + character_sheet.height), "#111820")
    combined.paste(scene_sheet, (0, 0))
    combined.paste(character_sheet, (0, scene_sheet.height))
    save_png(combined, PREVIEW / "p1_contact_sheet.png")


if __name__ == "__main__":
    main()
