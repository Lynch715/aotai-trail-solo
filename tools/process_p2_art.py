#!/usr/bin/env python3
"""Build all remaining runtime art, deterministic UI, atmosphere and previews."""

from __future__ import annotations

import math
import random
from pathlib import Path
from PIL import Image, ImageDraw, ImageFilter, ImageFont, ImageOps


ROOT = Path(__file__).resolve().parents[1]
ART = ROOT / "assets" / "art" / "p2"
MASTER = ART / "master"
RUNTIME = ART / "runtime"
THUMBS = ART / "thumbnails"
PREVIEW = ART / "preview"
FONT = Path("/Users/ruis/Library/Fonts/NotoSansCJKsc-Medium.otf")

SCENES = [
    "bg_prologue_01_dormnight.png", "bg_prologue_02_trainnight.png",
    "bg_prologue_03_tangkou.png", "bg_d6_01_wanxianzhen.png",
    "bg_d6_02_leigongmiao.png", "bg_d6_03_eryehai.png",
    "bg_d6_04_baxiantai.png", "bg_d7_01_dayehai.png",
    "bg_d7_02_mingxingsi.png", "bg_d7_03_shenxiandong.png",
    "bg_d7_04_nanyuancun.png",
]

EVENTS = [
    "cg_hypothermia_hallucination.png", "cg_shared_sleeping_bag.png",
    "cg_fog_silhouette.png", "cg_helicopter_rescue.png",
    "cg_stone_sea_fall.png", "cg_return_handshake.png",
    "cg_recap_map.png", "cg_end_shuiwozi_retreat.png",
    "cg_end_plain_october.png", "cg_oldwolf_photo.png",
]

CHARACTERS = [
    "char_chenyu_01_clean.png", "char_chenyu_02_weathered.png",
    "char_chenyu_03_frostbite.png", "char_chenyu_04_snowblind.png",
    "char_shepherd_01_normal.png", "char_shepherd_02_gazing.png",
    "char_patrol.png", "char_shopkeeper.png", "char_oldwolf.png",
]

CAPTIONS = {
    "bg_prologue_01_dormnight.png": "序章·宿舍夜",
    "bg_prologue_02_trainnight.png": "序章·绿皮火车夜",
    "bg_prologue_03_tangkou.png": "序章·塘口村清晨",
    "bg_d6_01_wanxianzhen.png": "D6 万仙阵",
    "bg_d6_02_leigongmiao.png": "D6 雷公庙雷暴",
    "bg_d6_03_eryehai.png": "D6 二爷海冰湖",
    "bg_d6_04_baxiantai.png": "D6 拔仙台云海",
    "bg_d7_01_dayehai.png": "D7 大爷海俯瞰",
    "bg_d7_02_mingxingsi.png": "D7 明星寺废墟",
    "bg_d7_03_shenxiandong.png": "D7 神仙洞林光",
    "bg_d7_04_nanyuancun.png": "D7 南塬村口",
    "cg_hypothermia_hallucination.png": "CG 失温幻觉",
    "cg_shared_sleeping_bag.png": "CG 共睡袋取暖",
    "cg_fog_silhouette.png": "CG 雾中人影",
    "cg_helicopter_rescue.png": "CG 直升机救援",
    "cg_stone_sea_fall.png": "CG 石海失衡",
    "cg_return_handshake.png": "CG 劝返握手",
    "cg_recap_map.png": "CG 复盘地图底图",
    "cg_end_shuiwozi_retreat.png": "结局 水窝子下撤",
    "cg_end_plain_october.png": "结局 平凡的十月",
    "cg_oldwolf_photo.png": "结局 老狼旧照片",
    "char_chenyu_01_clean.png": "陈屿·整洁",
    "char_chenyu_02_weathered.png": "陈屿·风尘",
    "char_chenyu_03_frostbite.png": "陈屿·冻伤憔悴",
    "char_chenyu_04_snowblind.png": "陈屿·雪盲",
    "char_shepherd_01_normal.png": "老羊倌·常态",
    "char_shepherd_02_gazing.png": "老羊倌·远眺",
    "char_patrol.png": "巡查队员",
    "char_shopkeeper.png": "老板娘",
    "char_oldwolf.png": "老狼",
}

COLORS = {
    "slate": (30, 42, 58), "fog": (217, 220, 222),
    "stone": (107, 112, 117), "red": (176, 58, 46),
    "yellow": (227, 178, 60), "green": (122, 132, 80),
}


def fnt(size: int) -> ImageFont.FreeTypeFont:
    return ImageFont.truetype(str(FONT), size)


def save(image: Image.Image, path: Path) -> None:
    path.parent.mkdir(parents=True, exist_ok=True)
    image.save(path, "PNG", optimize=True)


def fit_rgb(path: Path, size: tuple[int, int]) -> Image.Image:
    with Image.open(path) as im:
        return ImageOps.fit(im.convert("RGB"), size, Image.Resampling.LANCZOS)


def contain_rgba(path: Path, size: tuple[int, int]) -> Image.Image:
    with Image.open(path) as im:
        sub = ImageOps.contain(im.convert("RGBA"), size, Image.Resampling.LANCZOS)
    canvas = Image.new("RGBA", size, (0, 0, 0, 0))
    canvas.alpha_composite(sub, ((size[0] - sub.width) // 2, (size[1] - sub.height) // 2))
    return canvas


def rounded(size: tuple[int, int], fill: tuple[int, int, int, int], outline=None,
            radius: int = 18, width: int = 2) -> Image.Image:
    im = Image.new("RGBA", size, (0, 0, 0, 0))
    draw = ImageDraw.Draw(im)
    draw.rounded_rectangle((1, 1, size[0] - 2, size[1] - 2), radius=radius,
                           fill=fill, outline=outline, width=width)
    return im


def build_ui() -> None:
    ui = RUNTIME / "ui"
    fog = COLORS["fog"]
    slate = COLORS["slate"]
    red = COLORS["red"]
    yellow = COLORS["yellow"]
    green = COLORS["green"]

    save(rounded((1920, 324), (*slate, 217), (*fog, 220), 0, 2), ui / "ui_textbox_base.png")
    save(rounded((320, 1080), (*slate, 225), (*fog, 160), 18, 2), ui / "ui_status_panel.png")
    save(rounded((48, 512), (18, 25, 34, 210), (*fog, 150), 20, 2), ui / "ui_status_bar_empty.png")
    for name, color in [
        ("stamina", green), ("temperature", (94, 151, 189)),
        ("satiety", yellow), ("sanity", (154, 139, 187)),
        ("altitude", red),
    ]:
        bar = rounded((48, 512), (*color, 230), (*fog, 150), 20, 2)
        if name == "temperature":
            d = ImageDraw.Draw(bar, "RGBA")
            for y in range(12, 500, 26):
                d.line((8, y, 40, y + 12), fill=(225, 238, 244, 100), width=3)
        save(bar, ui / f"ui_status_bar_fill_{name}.png")

    timer = Image.new("RGBA", (256, 256), (0, 0, 0, 0))
    d = ImageDraw.Draw(timer)
    d.arc((18, 18, 238, 238), -90, 245, fill=(*red, 255), width=18)
    d.arc((36, 36, 220, 220), -90, 270, fill=(*red, 80), width=4)
    save(timer, ui / "ui_timer_ring.png")

    for name, fill, outline in [
        ("normal", (*slate, 225), (*fog, 190)),
        ("hover", (55, 72, 92, 238), (*yellow, 230)),
        ("danger", (90, 35, 36, 235), (*red, 255)),
    ]:
        save(rounded((1200, 96), fill, outline, 14, 3), ui / f"ui_choice_{name}.png")
    save(rounded((128, 128), (20, 30, 42, 230), (*fog, 150), 12, 2), ui / "ui_inventory_slot.png")
    save(rounded((128, 128), (35, 47, 62, 240), (*yellow, 255), 12, 4), ui / "ui_inventory_slot_selected.png")

    journal = rounded((1600, 900), (224, 220, 205, 245), (90, 83, 73, 220), 10, 3)
    jd = ImageDraw.Draw(journal, "RGBA")
    jd.line((800, 32, 800, 868), fill=(96, 88, 76, 90), width=3)
    for y in range(110, 830, 54):
        jd.line((80, y, 750, y), fill=(96, 88, 76, 45), width=2)
        jd.line((850, y, 1520, y), fill=(96, 88, 76, 45), width=2)
    save(journal, ui / "ui_journal_page.png")

    def marker(color, kind: str) -> Image.Image:
        im = Image.new("RGBA", (64, 64), (0, 0, 0, 0)); d = ImageDraw.Draw(im)
        if kind == "pin":
            d.ellipse((12, 6, 52, 46), fill=(*color, 245), outline=(*fog, 240), width=3)
            d.polygon([(24, 40), (40, 40), (32, 60)], fill=(*color, 245))
            d.ellipse((26, 20, 38, 32), fill=(235, 238, 238, 255))
        elif kind == "camp":
            d.polygon([(6, 52), (32, 10), (58, 52)], fill=(*color, 230), outline=(*fog, 230))
            d.line((32, 10, 32, 52), fill=(*fog, 220), width=3)
        elif kind == "exit":
            d.polygon([(6, 32), (38, 8), (38, 22), (58, 22), (58, 42), (38, 42), (38, 56)], fill=(*color, 245))
        else:
            d.ellipse((8, 8, 56, 56), fill=(*color, 230), outline=(*fog, 240), width=3)
            d.line((32, 18, 32, 38), fill=(245, 245, 240, 255), width=5)
            d.ellipse((29, 44, 35, 50), fill=(245, 245, 240, 255))
        return im
    save(marker(red, "pin"), ui / "ui_map_marker_current.png")
    save(marker(yellow, "camp"), ui / "ui_map_marker_camp.png")
    save(marker(green, "exit"), ui / "ui_map_marker_exit.png")
    save(marker(red, "decision"), ui / "ui_map_marker_decision.png")

    vignette = Image.new("RGBA", (1920, 1080), (0, 0, 0, 0))
    pix = vignette.load()
    cx, cy = 960, 540
    for y in range(1080):
        for x in range(1920):
            d = math.sqrt(((x - cx) / cx) ** 2 + ((y - cy) / cy) ** 2)
            a = int(max(0, min(190, (d - 0.52) * 260)))
            pix[x, y] = (10, 18, 28, a)
    save(vignette, ui / "ui_vignette_frame.png")


def build_atmosphere() -> None:
    out = RUNTIME / "atmosphere"
    rng = random.Random(20260902)
    for name, count, opacity, blur in [
        ("low", 28, 28, 70), ("medium", 45, 45, 85), ("high", 70, 65, 100),
    ]:
        layer = Image.new("RGBA", (1920, 1080), (0, 0, 0, 0)); d = ImageDraw.Draw(layer)
        for _ in range(count):
            x = rng.randint(-300, 1800); y = rng.randint(-150, 1000)
            w = rng.randint(280, 850); h = rng.randint(90, 330)
            d.ellipse((x, y, x + w, y + h), fill=(217, 220, 222, opacity))
        save(layer.filter(ImageFilter.GaussianBlur(blur)), out / f"fog_{name}.png")

    rain = Image.new("RGBA", (64, 64), (0, 0, 0, 0)); d = ImageDraw.Draw(rain)
    for _ in range(22):
        x = rng.randint(-10, 70); y = rng.randint(-10, 70)
        d.line((x, y, x - 9, y + 22), fill=(205, 220, 230, rng.randint(80, 170)), width=1)
    save(rain, out / "particle_rain_tile.png")
    snow = Image.new("RGBA", (64, 64), (0, 0, 0, 0)); d = ImageDraw.Draw(snow)
    for _ in range(30):
        x = rng.randrange(64); y = rng.randrange(64); r = rng.choice([1, 1, 2])
        d.ellipse((x - r, y - r, x + r, y + r), fill=(235, 240, 244, rng.randint(110, 230)))
    save(snow, out / "particle_snow_tile.png")
    blizzard = Image.new("RGBA", (64, 64), (0, 0, 0, 0)); d = ImageDraw.Draw(blizzard)
    for _ in range(34):
        x = rng.randint(-16, 64); y = rng.randrange(64); length = rng.randint(12, 34)
        d.line((x, y, x + length, y - 3), fill=(238, 242, 245, rng.randint(90, 210)), width=rng.choice([1, 2]))
    save(blizzard, out / "particle_blizzard_tile.png")

    frames = []
    for i in range(8):
        frame = Image.new("RGBA", (256, 256), (0, 0, 0, 0)); d = ImageDraw.Draw(frame)
        t = i / 7
        cx = 70 + int(95 * t); cy = 145 - int(42 * t)
        w = 30 + int(85 * t); h = 16 + int(35 * t); a = int(150 * (1 - t) + 15)
        d.ellipse((cx - w, cy - h, cx + w, cy + h), fill=(224, 232, 236, a))
        frame = frame.filter(ImageFilter.GaussianBlur(8 + i * 2))
        save(frame, out / f"breath_{i:02d}.png"); frames.append(frame)
    sheet = Image.new("RGBA", (256 * 8, 256), (0, 0, 0, 0))
    for i, frame in enumerate(frames): sheet.alpha_composite(frame, (i * 256, 0))
    save(sheet, out / "breath_sheet_8f.png")

    lut = Image.new("RGB", (256, 16))
    p = lut.load()
    for x in range(256):
        for y in range(16):
            p[x, y] = (int(x * 0.72), int(x * 0.82), min(255, int(x * 0.98 + 5)))
    save(lut, out / "lut_cold_sanity.png")
    for name, blur in [("text_mask_shake", 1), ("text_mask_blur", 9)]:
        mask = Image.new("L", (1024, 256), 0); d = ImageDraw.Draw(mask)
        for _ in range(80):
            x = rng.randint(0, 1024); y = rng.randint(0, 256)
            d.rectangle((x, y, x + rng.randint(12, 90), y + rng.randint(2, 10)), fill=rng.randint(80, 210))
        mask = mask.filter(ImageFilter.GaussianBlur(blur))
        save(mask.convert("RGBA"), out / f"{name}.png")


def contact_sheet(paths: list[Path], captions: dict[str, str], cols: int, cell_w: int,
                  image_h: int, caption_h: int, alpha: bool = False) -> Image.Image:
    rows = math.ceil(len(paths) / cols)
    sheet = Image.new("RGB", (cols * cell_w, rows * (image_h + caption_h)), "#111820")
    d = ImageDraw.Draw(sheet); font = fnt(max(15, min(22, caption_h - 12)))
    for i, path in enumerate(paths):
        x = (i % cols) * cell_w; y = (i // cols) * (image_h + caption_h)
        if alpha:
            bg = Image.new("RGB", (cell_w, image_h), "#273545")
            bd = ImageDraw.Draw(bg)
            for yy in range(0, image_h, 20):
                for xx in range(0, cell_w, 20):
                    if (xx // 20 + yy // 20) % 2: bd.rectangle((xx, yy, xx + 19, yy + 19), fill="#1E2A3A")
            tile = contain_rgba(path, (cell_w - 24, image_h))
            bg.paste(tile, (12, 0), tile); sheet.paste(bg, (x, y))
        else:
            sheet.paste(fit_rgb(path, (cell_w, image_h)), (x, y))
        d.rectangle((x, y + image_h, x + cell_w, y + image_h + caption_h), fill="#1E2A3A")
        d.text((x + 10, y + image_h + 7), captions.get(path.name, path.stem), font=font, fill="#D9DCDE")
    return sheet


def main() -> None:
    for name in SCENES:
        size = (2560, 1080) if name == "bg_d6_04_baxiantai.png" else (1920, 1080)
        thumb = (1280, 540) if size[0] == 2560 else (1280, 720)
        runtime = fit_rgb(MASTER / "scenes" / name, size)
        save(runtime, RUNTIME / "scenes" / name)
        save(ImageOps.fit(runtime, thumb, Image.Resampling.LANCZOS), THUMBS / "scenes" / name)
    for name in EVENTS:
        runtime = fit_rgb(MASTER / "events" / name, (1920, 1080))
        save(runtime, RUNTIME / "events" / name)
        save(ImageOps.fit(runtime, (1280, 720), Image.Resampling.LANCZOS), THUMBS / "events" / name)
    for name in CHARACTERS:
        runtime = contain_rgba(MASTER / "characters" / name, (1000, 1600))
        save(runtime, RUNTIME / "characters" / name)
        save(contain_rgba(RUNTIME / "characters" / name, (500, 800)), THUMBS / "characters" / name)

    for category in ("attributes", "weather", "items"):
        for path in sorted((MASTER / "icons" / category).glob("*.png")):
            icon64 = fit_rgb(path, (64, 64))
            save(icon64, RUNTIME / "icons" / "64" / path.name)
            if category == "items": save(fit_rgb(path, (256, 256)), RUNTIME / "icons" / "items_256" / path.name)

    build_ui(); build_atmosphere()

    scene_paths = [RUNTIME / "scenes" / n for n in SCENES] + [RUNTIME / "events" / n for n in EVENTS]
    char_paths = [RUNTIME / "characters" / n for n in CHARACTERS]
    icon_paths = sorted((RUNTIME / "icons" / "64").glob("*.png"))
    ui_paths = sorted((RUNTIME / "ui").glob("*.png")) + sorted((RUNTIME / "atmosphere").glob("*.png"))
    save(contact_sheet(scene_paths, CAPTIONS, 5, 384, 216, 42), PREVIEW / "p2_scenes_events_contact_sheet.png")
    save(contact_sheet(char_paths, CAPTIONS, 5, 384, 500, 46, True), PREVIEW / "p2_characters_contact_sheet.png")
    save(contact_sheet(icon_paths, {}, 8, 240, 150, 34), PREVIEW / "p2_icons_contact_sheet.png")
    save(contact_sheet(ui_paths, {}, 5, 384, 216, 38, True), PREVIEW / "p2_ui_atmosphere_contact_sheet.png")


if __name__ == "__main__": main()
