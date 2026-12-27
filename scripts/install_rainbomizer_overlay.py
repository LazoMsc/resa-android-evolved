#!/usr/bin/env python3
"""Copy the maintained Rainbomizer source overlay into a pinned sa_modern checkout.

The Android port patches (0001-0004) remain patches. Rainbomizer implementation
files are complete source files in overlays/sa_modern and are copied verbatim,
so unified-diff hunk offsets/counts are no longer part of the integration path.
"""
from __future__ import annotations

import shutil
import sys
from pathlib import Path

ROOT = Path(__file__).resolve().parents[1]
OVERLAY = ROOT / "overlays" / "sa_modern"
EXPECTED = {
    "src/Game/Control/carctrl.cpp",
    "src/Game/Control/rainbomizer_android_config.hpp",
    "src/Game/Animation/CutsceneMgr_overlay.cpp",
    "src/Game/Core/TimeCycle.cpp",
    "src/Game/ModelInfo/VehicleModelInfo.cpp",
    "src/Game/FrontEnd/hud_colour.h",
    "src/Game/FrontEnd/hud_colour.cpp",
    "src/Game/Core/Game.cpp",
    "src/Game/Renderer/Coronas.cpp",
    "src/Game/Peds/Ped.cpp",
    "src/Game/Vehicles/cargen.cpp",
    "src/Game/Vehicles/Vehicle.cpp",
    "src/Game/Control/rainbomizer_mission_vehicle_visual.hpp",
    "src/Game/Control/pickups.cpp",
}


def main() -> int:
    if len(sys.argv) != 2:
        raise SystemExit("usage: install_rainbomizer_overlay.py <sa_modern-checkout>")
    target_root = Path(sys.argv[1]).resolve()
    if not target_root.is_dir():
        raise SystemExit(f"sa_modern checkout does not exist: {target_root}")
    present = {p.relative_to(OVERLAY).as_posix() for p in OVERLAY.rglob("*") if p.is_file()}
    missing = sorted(EXPECTED - present)
    unexpected = sorted(present - EXPECTED)
    if missing or unexpected:
        raise SystemExit(f"overlay manifest mismatch; missing={missing}, unexpected={unexpected}")
    for relative in sorted(EXPECTED):
        source = OVERLAY / relative
        destination = target_root / relative
        destination.parent.mkdir(parents=True, exist_ok=True)
        shutil.copy2(source, destination)
        if destination.read_bytes() != source.read_bytes():
            raise SystemExit(f"overlay copy verification failed: {relative}")
        print(f"OVERLAY: {relative}")
    print(f"Installed and verified {len(EXPECTED)} Rainbomizer source files.")
    return 0


if __name__ == "__main__":
    raise SystemExit(main())
