#!/usr/bin/env python3
"""Build the V2 friend-search art package from selected ImageGen candidates."""

from __future__ import annotations

from pathlib import Path

from PIL import Image, ImageDraw, ImageFilter, ImageFont, ImageOps


ROOT = Path(__file__).resolve().parents[1]
ART = ROOT / "assets" / "art" / "v2"
CANDIDATES = ART / "source" / "candidates"
MASTER = ART / "master"
RUNTIME = ART / "runtime"
THUMBS = ART / "thumbnails"
PREVIEW = ART / "preview"

EVENTS = {
    "cg_xunren.png": "cg_xunren_02_SELECTED.png",
    "cg_riji_front.png": "cg_riji_front_01_SELECTED.png",
    "cg_riji_last.png": "cg_riji_last_01_SELECTED.png",
    "cg_kou_jiantou.png": "cg_kou_jiantou_01_SELECTED.png",
    "cg_shicao.png": "cg_shicao_01_SELECTED.png",
    "cg_shuangzhang.png": "cg_shuangzhang_02_SELECTED.png",
    "cg_zhuidao.png": "cg_zhuidao_04_SELECTED.png",
}

CHARACTERS = {
    "char_linye_01_candid.png": "char_linye_01_candid_02_SELECTED.png",
    "char_linye_02_highschool.png": "char_linye_02_highschool_04_SELECTED.png",
    "char_linye_03_voice.png": "char_linye_03_voice_02_SELECTED.png",
}

CAPTIONS = {
    "cg_xunren.png": "寻人启事",
    "cg_riji_front.png": "日记前半",
    "cg_riji_last.png": "日记最后一页",
    "cg_kou_jiantou.png": "红漆箭头与登山扣",
    "cg_shicao.png": "第七条石槽",
    "cg_shuangzhang.png": "拔仙台双杖",
    "cg_zhuidao.png": "追悼会",
    "char_linye_01_candid.png": "林野·登山抓拍",
    "char_linye_02_highschool.png": "林野·高中合照",
    "char_linye_03_voice.png": "林野·语音头像",
}


def font(size: int) -> ImageFont.FreeTypeFont | ImageFont.ImageFont:
    choices = [
        Path("/System/Library/Fonts/PingFang.ttc"),
        Path("/Users/ruis/Library/Fonts/NotoSansCJKsc-Medium.otf"),
    ]
    for path in choices:
        if path.exists():
            return ImageFont.truetype(str(path), size)
    return ImageFont.load_default()


def fit(path: Path, size: tuple[int, int]) -> Image.Image:
    with Image.open(path) as source:
        return ImageOps.fit(source.convert("RGB"), size, Image.Resampling.LANCZOS)


def save_png(image: Image.Image, path: Path) -> None:
    path.parent.mkdir(parents=True, exist_ok=True)
    image.save(path, "PNG", optimize=True)


def export_set(kind: str, mapping: dict[str, str], master_size: tuple[int, int],
               runtime_size: tuple[int, int], thumb_size: tuple[int, int]) -> None:
    for output_name, selected_name in mapping.items():
        source = CANDIDATES / kind / selected_name
        master = fit(source, master_size).filter(ImageFilter.UnsharpMask(radius=1.2, percent=70, threshold=3))
        runtime = master.resize(runtime_size, Image.Resampling.LANCZOS)
        thumb = runtime.resize(thumb_size, Image.Resampling.LANCZOS)
        save_png(master, MASTER / kind / output_name)
        save_png(runtime, RUNTIME / kind / output_name)
        save_png(thumb, THUMBS / kind / output_name)
        webp_name = Path(output_name).with_suffix(".webp")
        runtime.save(ROOT / "assets" / webp_name, "WEBP", quality=90, method=6)


def contact_sheet(items: list[tuple[Path, str]], output: Path, columns: int,
                  cell: tuple[int, int], image_box: tuple[int, int]) -> None:
    margin, caption_h = 28, 52
    rows = (len(items) + columns - 1) // columns
    width = margin + columns * (cell[0] + margin)
    height = margin + rows * (cell[1] + margin)
    sheet = Image.new("RGB", (width, height), (18, 26, 36))
    draw = ImageDraw.Draw(sheet)
    label_font = font(18 if columns >= 4 else 24)
    for index, (path, label) in enumerate(items):
        row, col = divmod(index, columns)
        x = margin + col * (cell[0] + margin)
        y = margin + row * (cell[1] + margin)
        image = fit(path, image_box)
        ix = x + (cell[0] - image.width) // 2
        sheet.paste(image, (ix, y))
        draw.rectangle((x, y, x + cell[0], y + image_box[1]), outline=(95, 112, 130), width=2)
        draw.text((x + 8, y + image_box[1] + 10), label, fill=(225, 229, 232), font=label_font)
    output.parent.mkdir(parents=True, exist_ok=True)
    sheet.save(output, "PNG", optimize=True)


def build_previews() -> None:
    final_items: list[tuple[Path, str]] = []
    for kind, mapping in (("events", EVENTS), ("characters", CHARACTERS)):
        for name in mapping:
            final_items.append((RUNTIME / kind / name, CAPTIONS[name]))
    contact_sheet(final_items, PREVIEW / "v2_final_contact_sheet.png", 2, (820, 500), (820, 440))

    event_candidates = [
        (path, path.stem.removeprefix("cg_").replace("_SELECTED", " ★中选"))
        for path in sorted((CANDIDATES / "events").glob("*.png"))
    ]
    character_candidates = [
        (path, path.stem.removeprefix("char_linye_").replace("_SELECTED", " ★中选"))
        for path in sorted((CANDIDATES / "characters").glob("*.png"))
    ]
    contact_sheet(event_candidates, PREVIEW / "v2_event_candidates_contact_sheet.png", 4, (400, 292), (400, 225))
    contact_sheet(character_candidates, PREVIEW / "v2_character_candidates_contact_sheet.png", 4, (300, 500), (300, 430))


def main() -> None:
    export_set("events", EVENTS, (3840, 2160), (1920, 1080), (1280, 720))
    export_set("characters", CHARACTERS, (2000, 3200), (1000, 1600), (500, 800))
    build_previews()
    print("PASS")
    print("- 10 selected masters: 7 CGs + 3 Lin Ye photo variants")
    print("- 10 runtime PNGs, 10 root WebPs, 10 thumbnails")
    print("- 40 candidate originals and 3 contact sheets retained")


if __name__ == "__main__":
    main()
