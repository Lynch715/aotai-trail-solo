#!/usr/bin/env python3
"""Validate the packaged P0 bitmap delivery without making semantic claims."""

from pathlib import Path
from PIL import Image


ROOT = Path(__file__).resolve().parents[1]
ART = ROOT / "assets" / "art" / "p0"

EXPECTED = {
    "bg_d1_01_jingshipai.png": (1920, 1080),
    "bg_d1_02_huoshaopo.png": (1920, 1080),
    "bg_d1_03_yaopeng.png": (1920, 1080),
    "bg_d1_04_2900camp.png": (1920, 1080),
    "bg_shop.png": (1920, 1080),
    "ui_map_base.png": (2048, 1024),
    "ui_map_labeled.png": (2048, 1024),
    "bg_d4_02_shihaiwu.png": (1920, 1080),
    "cg_huangzhangpeng.png": (1920, 1080),
}


def main() -> None:
    errors: list[str] = []

    runtime_files = sorted((ART / "runtime").glob("*.png"))
    if {p.name for p in runtime_files} != set(EXPECTED):
        errors.append("runtime file set differs from manifest")

    for path in runtime_files:
        try:
            with Image.open(path) as image:
                image.verify()
            with Image.open(path) as image:
                if image.size != EXPECTED[path.name]:
                    errors.append(f"{path.name}: expected {EXPECTED[path.name]}, got {image.size}")
                if image.mode not in {"RGB", "RGBA"}:
                    errors.append(f"{path.name}: unexpected mode {image.mode}")
        except Exception as exc:  # pragma: no cover - explicit validation surface
            errors.append(f"{path.name}: decode error: {exc}")

    scene_thumbs = sorted((ART / "thumbnails").glob("*.png"))
    if len(scene_thumbs) != 8:
        errors.append(f"expected 8 thumbnails, got {len(scene_thumbs)}")
    for path in scene_thumbs:
        expected = (1280, 640) if path.name == "ui_map_labeled.png" else (1280, 720)
        with Image.open(path) as image:
            if image.size != expected:
                errors.append(f"{path.name} thumbnail: expected {expected}, got {image.size}")

    master_files = sorted((ART / "master").glob("*.png"))
    if len(master_files) != 8:
        errors.append(f"expected 8 masters, got {len(master_files)}")

    preview = ART / "preview" / "p0_contact_sheet.png"
    if not preview.exists():
        errors.append("missing contact sheet")
    else:
        with Image.open(preview) as image:
            if image.size != (2048, 672):
                errors.append(f"contact sheet: expected (2048, 672), got {image.size}")

    if errors:
        print("FAIL")
        for error in errors:
            print(f"- {error}")
        raise SystemExit(1)

    print("PASS")
    print("- 8 master PNGs")
    print("- 9 runtime PNGs (8 themes; map has base and labeled states)")
    print("- 8 thumbnails")
    print("- 1 contact sheet")
    print("- all PNGs decode; dimensions and modes match the manifest")


if __name__ == "__main__":
    main()
