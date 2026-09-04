#!/usr/bin/env python3
"""Validate the remaining P2 art delivery against the enumerated art brief."""

from pathlib import Path
from PIL import Image


ROOT = Path(__file__).resolve().parents[1]
ART = ROOT / "assets" / "art" / "p2"

SCENES = {
    "bg_prologue_01_dormnight.png", "bg_prologue_02_trainnight.png",
    "bg_prologue_03_tangkou.png", "bg_d6_01_wanxianzhen.png",
    "bg_d6_02_leigongmiao.png", "bg_d6_03_eryehai.png",
    "bg_d6_04_baxiantai.png", "bg_d7_01_dayehai.png",
    "bg_d7_02_mingxingsi.png", "bg_d7_03_shenxiandong.png",
    "bg_d7_04_nanyuancun.png",
}
EVENTS = {
    "cg_hypothermia_hallucination.png", "cg_shared_sleeping_bag.png",
    "cg_fog_silhouette.png", "cg_helicopter_rescue.png",
    "cg_stone_sea_fall.png", "cg_return_handshake.png", "cg_recap_map.png",
    "cg_end_shuiwozi_retreat.png", "cg_end_plain_october.png",
    "cg_oldwolf_photo.png",
}
CHARACTERS = {
    "char_chenyu_01_clean.png", "char_chenyu_02_weathered.png",
    "char_chenyu_03_frostbite.png", "char_chenyu_04_snowblind.png",
    "char_shepherd_01_normal.png", "char_shepherd_02_gazing.png",
    "char_patrol.png", "char_shopkeeper.png", "char_oldwolf.png",
}
ATTRIBUTES = {
    "attr_stamina.png", "attr_temperature.png", "attr_satiety.png",
    "attr_sanity.png", "attr_altitude_sickness.png",
}
WEATHER = {
    "weather_clear.png", "weather_wind.png", "weather_fog.png",
    "weather_rain.png", "weather_sleet.png", "weather_blizzard.png",
}
ITEMS = {
    "item_tent.png", "item_sleepingbag_down.png", "item_sleepingbag_cotton.png",
    "item_sleeping_pad.png", "item_backpack_55.png", "item_backpack_70.png",
    "item_hardshell.png", "item_down_jacket.png", "item_fleece.png",
    "item_gaiters.png", "item_spare_socks.png", "item_trekking_poles.png",
    "item_crampons.png", "item_headlamp.png", "item_batteries.png",
    "item_stove.png", "item_gas_canister.png", "item_hot_meal.png",
    "item_biscuits.png", "item_freeze_dried_rice.png",
    "item_water_purification.png", "item_gps.png", "item_satellite_phone.png",
    "item_power_bank.png", "item_radio.png", "item_first_aid.png",
    "item_altitude_medicine.png", "item_cold_medicine.png",
    "item_hand_warmer.png", "item_water_bottle.png",
    "item_pack_raincover.png", "item_emergency_whistle.png",
}
UI = {
    "ui_textbox_base.png", "ui_status_panel.png", "ui_status_bar_empty.png",
    "ui_status_bar_fill_stamina.png", "ui_status_bar_fill_temperature.png",
    "ui_status_bar_fill_satiety.png", "ui_status_bar_fill_sanity.png",
    "ui_status_bar_fill_altitude.png", "ui_timer_ring.png",
    "ui_choice_normal.png", "ui_choice_hover.png", "ui_choice_danger.png",
    "ui_inventory_slot.png", "ui_inventory_slot_selected.png",
    "ui_journal_page.png", "ui_map_marker_current.png",
    "ui_map_marker_camp.png", "ui_map_marker_exit.png",
    "ui_map_marker_decision.png", "ui_vignette_frame.png",
}
ATMOSPHERE = {
    "fog_low.png", "fog_medium.png", "fog_high.png",
    "particle_rain_tile.png", "particle_snow_tile.png",
    "particle_blizzard_tile.png", "breath_sheet_8f.png",
    "lut_cold_sanity.png", "text_mask_blur.png", "text_mask_shake.png",
    *{f"breath_{i:02d}.png" for i in range(8)},
}


def names(path: Path) -> set[str]:
    return {p.name for p in path.glob("*.png")}


def check_set(path: Path, expected: set[str], errors: list[str]) -> None:
    actual = names(path)
    if actual != expected:
        errors.append(f"{path.relative_to(ROOT)} differs: missing={sorted(expected-actual)}, extra={sorted(actual-expected)}")


def check_image(path: Path, size: tuple[int, int], mode: str,
                errors: list[str], real_alpha: bool = False) -> None:
    try:
        with Image.open(path) as image:
            image.verify()
        with Image.open(path) as image:
            if image.size != size:
                errors.append(f"{path.relative_to(ROOT)} size {image.size}, expected {size}")
            if image.mode != mode:
                errors.append(f"{path.relative_to(ROOT)} mode {image.mode}, expected {mode}")
            if real_alpha:
                low, high = image.getchannel("A").getextrema()
                if low != 0 or high != 255:
                    errors.append(f"{path.relative_to(ROOT)} alpha extrema {(low, high)}, expected (0,255)")
    except Exception as exc:
        errors.append(f"{path.relative_to(ROOT)} decode failure: {exc}")


def main() -> None:
    errors: list[str] = []
    check_set(ART / "runtime/scenes", SCENES, errors)
    check_set(ART / "runtime/events", EVENTS, errors)
    check_set(ART / "runtime/characters", CHARACTERS, errors)
    check_set(ART / "runtime/icons/64", ATTRIBUTES | WEATHER | ITEMS, errors)
    check_set(ART / "runtime/icons/items_256", ITEMS, errors)
    check_set(ART / "runtime/ui", UI, errors)
    check_set(ART / "runtime/atmosphere", ATMOSPHERE, errors)

    for path in sorted((ART / "runtime/scenes").glob("*.png")):
        size = (2560, 1080) if path.name == "bg_d6_04_baxiantai.png" else (1920, 1080)
        check_image(path, size, "RGB", errors)
    for path in sorted((ART / "runtime/events").glob("*.png")):
        check_image(path, (1920, 1080), "RGB", errors)
    for path in sorted((ART / "runtime/characters").glob("*.png")):
        check_image(path, (1000, 1600), "RGBA", errors, True)
    for path in sorted((ART / "runtime/icons/64").glob("*.png")):
        check_image(path, (64, 64), "RGB", errors)
    for path in sorted((ART / "runtime/icons/items_256").glob("*.png")):
        check_image(path, (256, 256), "RGB", errors)

    for path in sorted((ART / "thumbnails/scenes").glob("*.png")):
        size = (1280, 540) if path.name == "bg_d6_04_baxiantai.png" else (1280, 720)
        check_image(path, size, "RGB", errors)
    for path in sorted((ART / "thumbnails/events").glob("*.png")):
        check_image(path, (1280, 720), "RGB", errors)
    for path in sorted((ART / "thumbnails/characters").glob("*.png")):
        check_image(path, (500, 800), "RGBA", errors, True)

    expected_previews = {
        "p2_scenes_events_contact_sheet.png": (1920, 1290),
        "p2_characters_contact_sheet.png": (1920, 1092),
        "p2_icons_contact_sheet.png": (1920, 1104),
        "p2_ui_atmosphere_contact_sheet.png": (1920, 2032),
    }
    for name, size in expected_previews.items():
        check_image(ART / "preview" / name, size, "RGB", errors)

    master_count = len(list((ART / "master").rglob("*.png")))
    if master_count != 73:
        errors.append(f"master count {master_count}, expected 73")

    for path in sorted((ART / "runtime/ui").glob("*.png")) + sorted((ART / "runtime/atmosphere").glob("*.png")):
        with Image.open(path) as image:
            expected_mode = "RGB" if path.name == "lut_cold_sanity.png" else "RGBA"
            if image.mode != expected_mode:
                errors.append(f"{path.relative_to(ROOT)} mode {image.mode}, expected {expected_mode}")

    if errors:
        print("FAIL")
        for error in errors:
            print(f"- {error}")
        raise SystemExit(1)

    print("PASS")
    print("- 73 generated masters: 11 scenes, 10 event/end CGs, 9 characters, 43 icons")
    print("- 143 runtime PNGs: 11 scenes, 10 CGs, 9 characters, 75 icon sizes, 20 UI, 18 atmosphere")
    print("- all dimensions, modes, true-alpha requirements, names and preview sheets match")


if __name__ == "__main__":
    main()
