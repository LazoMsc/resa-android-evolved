#!/usr/bin/env python3
"""Read-only metadata inspector for a locally installed GTA San Andreas copy."""
from __future__ import annotations
import argparse, csv, json, os, struct, sys
from collections import Counter
from pathlib import Path
from typing import Iterable

SECTOR_SIZE = 2048
MAX_IMG_ENTRIES = 2_000_000
MAX_TEXT_FILE = 16 * 1024 * 1024
KEY_PATHS = (
    "models/gta3.img", "models/gta_int.img", "models/player.img", "models/cutscene.img",
    "data/gta.dat", "data/default.ide", "data/vehicles.ide", "data/peds.ide",
    "data/handling.cfg", "data/timecyc.dat", "data/script/main.scm",
    "data/script/script.img", "anim/ped.ifp", "anim/anim.img", "text/american.gxt",
)

def classify_name(name: str) -> str:
    ext = Path(name).suffix.lower()
    if ext == ".dff": return "model"
    if ext == ".txd": return "texture_dictionary"
    if ext == ".ifp": return "animation"
    if ext == ".col": return "collision"
    if ext == ".img": return "archive"
    if ext in {".wav", ".adf", ".ras"}: return "audio_or_sound_data"
    return "other"

def find_case_insensitive(root: Path, relative: str) -> Path | None:
    current = root
    for part in relative.split("/"):
        if not current.is_dir(): return None
        try:
            match = next((p for p in current.iterdir() if p.name.casefold() == part.casefold()), None)
        except PermissionError:
            return None
        if match is None: return None
        current = match
    return current

def parse_img_v2(path: Path) -> dict:
    """Read IMG VER2 directory records only; never reads asset payloads."""
    result = {"format": "unknown", "entry_count": 0, "entries": [], "error": None}
    try:
        size = path.stat().st_size
        with path.open("rb") as f:
            header = f.read(8)
            if len(header) < 8 or header[:4] != b"VER2":
                result["format"] = header[:4].decode("ascii", "replace") if header else "empty"
                return result
            count = struct.unpack_from("<I", header, 4)[0]
            if count > MAX_IMG_ENTRIES or 8 + count * 32 > size:
                result["error"] = "invalid_or_truncated_directory"
                return result
            result["format"] = "VER2"
            result["entry_count"] = count
            for _ in range(count):
                record = f.read(32)
                if len(record) != 32:
                    result["error"] = "truncated_record"
                    break
                offset_sectors, size_sectors = struct.unpack_from("<II", record, 0)
                name = record[8:32].split(b"\0", 1)[0].decode("latin-1", "replace")
                offset, stored_size = offset_sectors * SECTOR_SIZE, size_sectors * SECTOR_SIZE
                result["entries"].append({
                    "name": name, "category": classify_name(name),
                    "offset_bytes": offset, "stored_size_bytes": stored_size,
                    "within_archive_bounds": offset <= size and stored_size <= max(0, size - offset),
                })
    except (OSError, struct.error) as exc:
        result["error"] = f"{type(exc).__name__}: {exc}"
    return result

def parse_ide_ids(path: Path) -> list[dict]:
    """Extract numeric IDs, model names and section labels from text IDEs."""
    rows, section = [], ""
    try:
        if path.stat().st_size > MAX_TEXT_FILE: return rows
        for raw in path.read_text(encoding="latin-1", errors="replace").splitlines():
            line = raw.split("#", 1)[0].strip()
            if not line: continue
            low = line.casefold()
            if low == "end":
                section = ""
                continue
            if low in {"objs", "tobj", "hier", "cars", "peds", "weap", "2dfx", "txdp"}:
                section = low
                continue
            if not section or section == "txdp": continue
            fields = [x.strip().strip('"') for x in line.split(",")]
            if len(fields) >= 2 and fields[0].lstrip("+-").isdigit():
                rows.append({"id": int(fields[0]), "model": fields[1], "section": section, "source": path.name})
    except (OSError, UnicodeError):
        pass
    return rows

def walk_files(root: Path) -> Iterable[Path]:
    for base, dirs, files in os.walk(root, followlinks=False):
        dirs[:] = [d for d in dirs if d not in {".git", "cache", "shader_cache"}]
        for name in files: yield Path(base) / name

def inspect(root: Path) -> dict:
    if not root.exists() or not root.is_dir():
        raise ValueError(f"Game directory does not exist or is not a directory: {root}")
    ext_counts, ext_bytes, categories = Counter(), Counter(), Counter()
    largest, archives, ide_models = [], [], []
    total_files = total_bytes = unreadable = 0
    for path in walk_files(root):
        try:
            st = path.stat()
            if not path.is_file(): continue
            size, rel = st.st_size, path.relative_to(root).as_posix()
        except OSError:
            unreadable += 1
            continue
        total_files += 1
        total_bytes += size
        ext = path.suffix.lower() or "[no extension]"
        ext_counts[ext] += 1
        ext_bytes[ext] += size
        categories[classify_name(path.name)] += 1
        if ext == ".ide": ide_models.extend(parse_ide_ids(path))
        if ext == ".img":
            parsed = parse_img_v2(path)
            archives.append({"path": rel, **{k:v for k,v in parsed.items() if k != "entries"}, "entries": parsed["entries"]})
        largest.append({"path": rel, "size_bytes": size, "extension": ext})
    largest.sort(key=lambda x: x["size_bytes"], reverse=True)
    key_files = {}
    for rel in KEY_PATHS:
        p = find_case_insensitive(root, rel)
        if p is None: key_files[rel] = {"present": False}
        else:
            try: key_files[rel] = {"present": True, "size_bytes": p.stat().st_size}
            except OSError: key_files[rel] = {"present": True, "stat_error": True}
    archive_summary = []
    for archive in archives:
        counts = Counter(e["category"] for e in archive["entries"])
        archive_summary.append({"path": archive["path"], "format": archive["format"],
            "entry_count": archive["entry_count"], "error": archive["error"],
            "category_counts": dict(sorted(counts.items()))})
    return {
        "tool": "Rainbomizer Asset Inspector", "version": "0.1.0",
        "scan_mode": "metadata_only_no_asset_extraction", "game_root_name": root.name,
        "totals": {"files": total_files, "bytes": total_bytes, "unreadable_files": unreadable},
        "file_counts_by_extension": dict(sorted(ext_counts.items())),
        "bytes_by_extension": dict(sorted(ext_bytes.items())),
        "asset_category_counts": dict(sorted(categories.items())),
        "key_files": key_files, "img_archives": archive_summary,
        "ide_model_definitions": ide_models, "largest_files": largest[:100],
        "notes": [
            "IMG VER2 entries are indexed by name and byte range; payloads are not extracted or decoded.",
            "DFF/TXD names do not prove model or skeleton compatibility.",
            "IDE parsing is best-effort and reports only IDs, model names and section labels.",
            "No game asset bytes, textures, audio, geometry or executable contents are copied into the report.",
        ],
        "privacy": {"absolute_game_path_included": False, "file_hashes_generated": False, "asset_payloads_exported": False},
    }

def write_reports(report: dict, output: Path) -> tuple[Path, Path]:
    output.mkdir(parents=True, exist_ok=True)
    json_path, csv_path = output / "rainbomizer_asset_inventory.json", output / "rainbomizer_model_index.csv"
    json_path.write_text(json.dumps(report, ensure_ascii=False, indent=2) + "\n", encoding="utf-8")
    with csv_path.open("w", newline="", encoding="utf-8") as f:
        writer = csv.DictWriter(f, fieldnames=["id", "model", "section", "source"])
        writer.writeheader()
        writer.writerows(report.get("ide_model_definitions", []))
    return json_path, csv_path

def main(argv: list[str] | None = None) -> int:
    ap = argparse.ArgumentParser(description="Inventory GTA SA metadata without extracting game assets.")
    ap.add_argument("game_dir", help="Path to the GTA San Andreas data/files directory")
    ap.add_argument("--out", default="rainbomizer-inspector-report", help="Output directory")
    args = ap.parse_args(argv)
    try:
        report = inspect(Path(args.game_dir).expanduser().resolve())
        json_path, csv_path = write_reports(report, Path(args.out).expanduser())
    except (OSError, ValueError) as exc:
        print(f"ERROR: {exc}", file=sys.stderr)
        return 2
    print(f"Scan complete: {report['totals']['files']} files, {report['totals']['bytes']} bytes")
    print(f"IMG archives indexed: {len(report['img_archives'])}; IDE model definitions: {len(report['ide_model_definitions'])}")
    print(f"JSON: {json_path}\nCSV:  {csv_path}")
    print("Original game files were not modified, extracted, hashed or uploaded.")
    return 0

if __name__ == "__main__":
    raise SystemExit(main())
