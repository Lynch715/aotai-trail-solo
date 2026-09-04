#!/usr/bin/env python3
"""Validate the six gap-list assets and their game wiring."""

from __future__ import annotations

from pathlib import Path

from PIL import Image


ROOT = Path(__file__).resolve().parents[1]
ART = ROOT / "assets" / "art" / "gaps"
ASSETS = {
    "char_hunter": ('scene("p4",', 'scene("p4b",', 'scene("p4c",'),
    "char_majianguo": ('scene("d3_3",', 'scene("d3_3c",', 'scene("d3_3b",'),
    "char_laozhou": ('scene("d7_3",', 'scene("end_laozhou",'),
    "char_suwan_06_crying": ('scene("d4_truth",',),
    "char_linye_mom": ('scene("d7_4",',),
    "char_dog": ('scene("end_laozhou",',),
}


def check_image(path: Path, size: tuple[int, int], errors: list[str]) -> None:
    if not path.exists():
        errors.append(f"missing {path.relative_to(ROOT)}")
        return
    try:
        with Image.open(path) as image:
            image.verify()
        with Image.open(path) as image:
            if image.size != size:
                errors.append(f"{path.relative_to(ROOT)} size {image.size}, expected {size}")
            rgba = image.convert("RGBA")
            lo, hi = rgba.getchannel("A").getextrema()
            if lo != 0 or hi < 250:
                errors.append(f"{path.relative_to(ROOT)} alpha extrema {(lo, hi)}, expected transparent and opaque pixels")
            corners = [rgba.getpixel((0, 0))[3], rgba.getpixel((rgba.width - 1, 0))[3],
                       rgba.getpixel((0, rgba.height - 1))[3], rgba.getpixel((rgba.width - 1, rgba.height - 1))[3]]
            if any(corners):
                errors.append(f"{path.relative_to(ROOT)} has nontransparent canvas corner(s): {corners}")
    except Exception as exc:
        errors.append(f"{path.relative_to(ROOT)} decode failure: {exc}")


def scene_block(html: str, marker: str) -> str:
    start = html.find(marker)
    if start < 0:
        return ""
    end = html.find("\nscene(\"", start + len(marker))
    return html[start:] if end < 0 else html[start:end]


def main() -> None:
    errors: list[str] = []
    html = (ROOT / "index.html").read_text(encoding="utf-8")
    for stem, scenes in ASSETS.items():
        for folder in ("master/characters", "runtime/characters"):
            check_image(ART / folder / f"{stem}.png", (1000, 1600), errors)
        check_image(ROOT / "assets" / f"{stem}.png", (1000, 1600), errors)
        check_image(ROOT / "assets" / f"{stem}.webp", (1000, 1600), errors)
        check_image(ART / "thumbnails" / "characters" / f"{stem}.png", (500, 800), errors)
        for marker in scenes:
            block = scene_block(html, marker)
            if not block:
                errors.append(f"missing scene marker {marker}")
            elif stem not in block:
                errors.append(f"{marker} does not reference {stem}")

    source_names = {path.stem for path in (ART / "source" / "selected").glob("*.png")}
    if source_names != set(ASSETS):
        errors.append(f"selected source set differs: missing={sorted(set(ASSETS)-source_names)}, extra={sorted(source_names-set(ASSETS))}")
    preview = ART / "preview" / "gap_characters_contact_sheet.png"
    if not preview.exists():
        errors.append("missing transparency contact sheet")

    if errors:
        print("FAIL")
        for error in errors:
            print(f"- {error}")
        raise SystemExit(1)
    print("PASS")
    print("- 6 selected sources, 6 exact-size RGBA masters/runtime PNGs, 6 root WebPs")
    print("- all six assets have transparent canvas corners and opaque subject pixels")
    print("- all requested scene hooks reference the intended asset names")


if __name__ == "__main__":
    main()
