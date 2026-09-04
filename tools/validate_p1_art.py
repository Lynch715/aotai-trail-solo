#!/usr/bin/env python3
"""Validate P1 art files, dimensions, decodability and real alpha."""

from pathlib import Path
from PIL import Image


ROOT = Path(__file__).resolve().parents[1]
ART = ROOT / "assets" / "art" / "p1"

SCENES = {
    "bg_d2_01_penjingyuan.png", "bg_d2_02_baiqimiao.png",
    "bg_d2_03_daohangjia.png", "bg_d2_04_qiaomailiang.png",
    "bg_d3_01_xipaomaliang.png", "bg_d3_02_maijiling.png",
    "bg_d3_03_shuiwozi.png", "bg_d4_01_jinianbei.png",
    "bg_d4_03_feijiliang.png", "bg_d4_04_2800camp.png",
    "bg_d5_01_jinzita.png", "bg_d5_02_tajianrenji.png",
    "bg_d5_03_baofengxue.png", "bg_d5_04_dongyuan.png",
}
EVENTS = {"cg_huangzhangpeng_close.png"}
CHARACTERS = {
    "char_suwan_01_normal.png", "char_suwan_02_smile.png",
    "char_suwan_03_alert.png", "char_suwan_04_hypothermia.png",
    "char_suwan_05_farewell.png",
}


def names(path: Path) -> set[str]:
    return {p.name for p in path.glob("*.png")}


def check_files(paths: list[Path], expected_size: tuple[int, int], expected_mode: str,
                require_transparency: bool, errors: list[str]) -> None:
    for path in paths:
        try:
            with Image.open(path) as image:
                image.verify()
            with Image.open(path) as image:
                if image.size != expected_size:
                    errors.append(f"{path}: expected {expected_size}, got {image.size}")
                if image.mode != expected_mode:
                    errors.append(f"{path}: expected {expected_mode}, got {image.mode}")
                if require_transparency and image.mode == "RGBA":
                    low, high = image.getchannel("A").getextrema()
                    if low != 0 or high == 0:
                        errors.append(f"{path}: invalid alpha extrema {(low, high)}")
        except Exception as exc:
            errors.append(f"{path}: decode failure: {exc}")


def main() -> None:
    errors: list[str] = []
    runtime_scenes = ART / "runtime" / "scenes"
    runtime_events = ART / "runtime" / "events"
    runtime_characters = ART / "runtime" / "characters"
    if names(runtime_scenes) != SCENES:
        errors.append("runtime scene file set differs from manifest")
    if names(runtime_events) != EVENTS:
        errors.append("runtime event file set differs from manifest")
    if names(runtime_characters) != CHARACTERS:
        errors.append("runtime character file set differs from manifest")

    check_files(sorted(runtime_scenes.glob("*.png")), (1920, 1080), "RGB", False, errors)
    check_files(sorted(runtime_events.glob("*.png")), (1920, 1080), "RGB", False, errors)
    check_files(sorted(runtime_characters.glob("*.png")), (1000, 1600), "RGBA", True, errors)

    check_files(sorted((ART / "thumbnails" / "scenes").glob("*.png")),
                (1280, 720), "RGB", False, errors)
    check_files(sorted((ART / "thumbnails" / "events").glob("*.png")),
                (1280, 720), "RGB", False, errors)
    check_files(sorted((ART / "thumbnails" / "characters").glob("*.png")),
                (500, 800), "RGBA", True, errors)

    master_count = len(list((ART / "master").rglob("*.png")))
    if master_count != 20:
        errors.append(f"expected 20 final masters, got {master_count}")

    previews = {
        "p1_scenes_contact_sheet.png": (1920, 774),
        "p1_suwan_contact_sheet.png": (1920, 546),
        "p1_contact_sheet.png": (1920, 1320),
    }
    for name, size in previews.items():
        path = ART / "preview" / name
        if not path.exists():
            errors.append(f"missing preview {name}")
        else:
            with Image.open(path) as image:
                if image.size != size:
                    errors.append(f"{name}: expected {size}, got {image.size}")

    if errors:
        print("FAIL")
        for error in errors:
            print(f"- {error}")
        raise SystemExit(1)

    print("PASS")
    print("- 20 final masters")
    print("- 14 runtime scenes + 1 runtime event CG")
    print("- 5 runtime character portraits with genuine transparent alpha")
    print("- 20 thumbnails and 3 contact sheets")
    print("- all final PNGs decode; dimensions, modes and file sets match the manifest")


if __name__ == "__main__":
    main()
