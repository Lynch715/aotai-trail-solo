#!/usr/bin/env python3
"""Validate V2 friend-search art, evidence, runtime exports and HTML hooks."""

from __future__ import annotations

from pathlib import Path

from PIL import Image


ROOT = Path(__file__).resolve().parents[1]
ART = ROOT / "assets" / "art" / "v2"

EVENTS = {
    "cg_xunren", "cg_riji_front", "cg_riji_last", "cg_kou_jiantou",
    "cg_shicao", "cg_shuangzhang", "cg_zhuidao",
}
CHARACTERS = {
    "char_linye_01_candid", "char_linye_02_highschool", "char_linye_03_voice",
}


def check_image(path: Path, size: tuple[int, int], mode: str, errors: list[str]) -> None:
    if not path.exists():
        errors.append(f"missing {path.relative_to(ROOT)}")
        return
    try:
        with Image.open(path) as image:
            image.verify()
        with Image.open(path) as image:
            if image.size != size:
                errors.append(f"{path.relative_to(ROOT)} size {image.size}, expected {size}")
            if image.mode != mode:
                errors.append(f"{path.relative_to(ROOT)} mode {image.mode}, expected {mode}")
    except Exception as exc:
        errors.append(f"{path.relative_to(ROOT)} decode failure: {exc}")


def names(path: Path, suffix: str) -> set[str]:
    return {item.stem for item in path.glob(f"*.{suffix}")}


def main() -> None:
    errors: list[str] = []

    for kind, expected, master_size, runtime_size, thumb_size in (
        ("events", EVENTS, (3840, 2160), (1920, 1080), (1280, 720)),
        ("characters", CHARACTERS, (2000, 3200), (1000, 1600), (500, 800)),
    ):
        for folder in ("master", "runtime", "thumbnails"):
            actual = names(ART / folder / kind, "png")
            if actual != expected:
                errors.append(f"{folder}/{kind} differs: missing={sorted(expected-actual)}, extra={sorted(actual-expected)}")
        for stem in sorted(expected):
            selected_candidates = list((ART / "source" / "candidates" / kind).glob(f"{stem}_*_SELECTED.png"))
            all_candidates = list((ART / "source" / "candidates" / kind).glob(f"{stem}_*.png"))
            if len(all_candidates) != 4 or len(selected_candidates) != 1:
                errors.append(f"{stem}: candidates={len(all_candidates)}, selected={len(selected_candidates)}, expected 4/1")
            check_image(ART / "master" / kind / f"{stem}.png", master_size, "RGB", errors)
            check_image(ART / "runtime" / kind / f"{stem}.png", runtime_size, "RGB", errors)
            check_image(ART / "thumbnails" / kind / f"{stem}.png", thumb_size, "RGB", errors)
            check_image(ROOT / "assets" / f"{stem}.webp", runtime_size, "RGB", errors)

    previews = {
        "v2_final_contact_sheet.png",
        "v2_event_candidates_contact_sheet.png",
        "v2_character_candidates_contact_sheet.png",
    }
    actual_previews = {item.name for item in (ART / "preview").glob("*.png")}
    if actual_previews != previews:
        errors.append(f"preview set differs: missing={sorted(previews-actual_previews)}, extra={sorted(actual_previews-previews)}")
    for name in previews:
        try:
            with Image.open(ART / "preview" / name) as image:
                image.verify()
        except Exception as exc:
            errors.append(f"preview decode failure {name}: {exc}")

    html = (ROOT / "index.html").read_text(encoding="utf-8")
    for stem in sorted(EVENTS | CHARACTERS):
        if stem not in html:
            errors.append(f"index.html does not reference {stem}")
    required_hooks = [
        'id="scenephoto"', 'scene("d6_lastpage"', 'const rawCg=',
        '["cg_zhuidao","cg_xunren"', 'photo:"char_linye_02_highschool"',
        'ph.style.display="none"', '.fullscreen{position:fixed',
        '#invbtn,#cluebtn,#mapbtn,#sndbtn',
    ]
    for hook in required_hooks:
        if hook not in html:
            errors.append(f"index.html missing hook {hook}")

    if errors:
        print("FAIL")
        for error in errors:
            print(f"- {error}")
        raise SystemExit(1)

    print("PASS")
    print("- 10 physical assets reconcile the brief's 7 CG headings + 3 Lin Ye photo variants")
    print("- every asset retains exactly 4 candidates and exactly 1 selected source")
    print("- 10 masters, 10 runtime PNGs, 10 thumbnails and 10 root WebPs decode at required sizes")
    print("- all 10 assets and the new last-page/photo/slideshow hooks are referenced by index.html")


if __name__ == "__main__":
    main()
