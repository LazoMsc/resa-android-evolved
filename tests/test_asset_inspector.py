import struct
import sys
import tempfile
import unittest
from pathlib import Path

sys.path.insert(0, str(Path(__file__).resolve().parents[1] / "tools"))
import rainbomizer_asset_inspector as inspector


class AssetInspectorTests(unittest.TestCase):
    def test_img_ver2_directory_is_indexed_without_extracting_payload(self):
        with tempfile.TemporaryDirectory() as td:
            archive = Path(td) / "gta3.img"
            record = struct.pack("<II", 1, 1) + b"infernus.dff\0".ljust(24, b"\0")
            archive.write_bytes(b"VER2" + struct.pack("<I", 1) + record + b"\0" * 4096)
            result = inspector.parse_img_v2(archive)
            self.assertEqual(result["format"], "VER2")
            self.assertEqual(result["entry_count"], 1)
            self.assertEqual(result["entries"][0]["name"], "infernus.dff")
            self.assertEqual(result["entries"][0]["category"], "model")
            self.assertTrue(result["entries"][0]["within_archive_bounds"])

    def test_ide_model_ids_are_extracted(self):
        with tempfile.TemporaryDirectory() as td:
            ide = Path(td) / "vehicles.ide"
            ide.write_text("cars\n400, landstal, landstal, car, NORMAL, 10, 0\nend\n", encoding="utf-8")
            rows = inspector.parse_ide_ids(ide)
            self.assertEqual(rows[0]["id"], 400)
            self.assertEqual(rows[0]["model"], "landstal")
            self.assertEqual(rows[0]["section"], "cars")

    def test_report_does_not_include_absolute_root_path(self):
        with tempfile.TemporaryDirectory() as td:
            root = Path(td) / "game"
            (root / "data").mkdir(parents=True)
            (root / "data" / "vehicles.ide").write_text(
                "cars\n400, landstal, landstal, car, NORMAL, 10, 0\nend\n", encoding="utf-8")
            report = inspector.inspect(root)
            self.assertEqual(report["totals"]["files"], 1)
            self.assertFalse(report["privacy"]["absolute_game_path_included"])
            self.assertNotIn(str(root), str(report))


if __name__ == "__main__":
    unittest.main()
