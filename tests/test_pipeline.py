import copy
import json
import shutil
import tempfile
import unittest
from pathlib import Path

from PIL import Image, ImageDraw

from bdmaker.core import ROOT, build_packet, check_page, load, safe_path, sha256, validate_repository
from bdmaker.render import font, letter, render_page


class PipelineTests(unittest.TestCase):
    def setUp(self):
        self.tmp = tempfile.TemporaryDirectory()
        self.addCleanup(self.tmp.cleanup)
        self.root = Path(self.tmp.name)
        for directory in ("schemas", "characters", "stories", "vendor"):
            shutil.copytree(ROOT / directory, self.root / directory)
        self.char_path = self.root / "characters/tito/v1.json"
        self.page_path = self.root / "stories/the-fine-print/pages/001.json"
        self.char = load(self.char_path)
        self.page = load(self.page_path)
        # CI uses synthetic local fixtures, never downloads personal photographs.
        for ref in self.char["references"]:
            self.make_asset(ref)
        for panel in self.page["panels"]:
            self.make_asset(panel["art"])
        self.save_character()
        self.save_page()

    def make_asset(self, ref):
        p = self.root / ref["path"]
        p.parent.mkdir(parents=True, exist_ok=True)
        Image.new("RGB", (32, 32), "#607677").save(p, format="PNG")
        ref["sha256"] = sha256(p)

    def save_character(self):
        self.char_path.write_text(json.dumps(self.char))
        self.page["cast"][0]["sha256"] = sha256(self.char_path)

    def save_page(self):
        self.page_path.write_text(json.dumps(self.page))

    def test_repository_valid(self):
        self.assertEqual(len(validate_repository(self.root, True)), 2)

    def test_character_lock_detects_edits(self):
        self.char_path.write_text(self.char_path.read_text() + " ")
        with self.assertRaisesRegex(ValueError, "lock changed"):
            check_page(self.page, self.root)

    def test_asset_checksum_detects_changes(self):
        (self.root / self.char["references"][0]["path"]).write_bytes(b"changed")
        with self.assertRaisesRegex(ValueError, "checksum"):
            check_page(self.page, self.root)

    def test_missing_assets_allowed_for_metadata_only(self):
        (self.root / self.char["references"][0]["path"]).unlink()
        check_page(self.page, self.root)
        with self.assertRaisesRegex(ValueError, "Missing asset"):
            build_packet(self.page, self.root, allow_draft=True)

    def test_draft_cannot_silently_publish(self):
        with self.assertRaisesRegex(ValueError, "Draft character"):
            build_packet(self.page, self.root)

    def test_unapproved_page_rejected(self):
        self.char.update(status="approved", approved_by="Test reviewer")
        self.save_character()
        with self.assertRaisesRegex(ValueError, "Page is not approved"):
            build_packet(self.page, self.root)

    def test_packet_contains_same_reference_files_each_time(self):
        packet = build_packet(self.page, self.root, allow_draft=True)
        self.assertEqual(len(packet["panels"]), 5)
        for panel in packet["panels"]:
            self.assertEqual(len(panel["reference_images"]), 2)
            self.assertIn("LEFT wrist", panel["prompt"])
            self.assertIn("No panels within it", panel["prompt"])

    def test_packet_before_art_generation(self):
        for panel in self.page["panels"]:
            (self.root / panel["art"]["path"]).unlink()
            panel["art"]["sha256"] = None
        self.assertEqual(len(build_packet(self.page, self.root, allow_draft=True)["panels"]), 5)

    def test_unknown_character(self):
        self.page["panels"][0]["characters"] = ["stranger"]
        with self.assertRaisesRegex(ValueError, "unpinned"):
            check_page(self.page, self.root)

    def test_unknown_costume(self):
        self.page["panels"][0]["costumes"]["tito"] = "cape"
        with self.assertRaisesRegex(ValueError, "Unknown costume"):
            check_page(self.page, self.root)

    def test_duplicate_panel(self):
        self.page["panels"][1]["id"] = "panel-01"
        with self.assertRaisesRegex(ValueError, "Duplicate panel"):
            check_page(self.page, self.root)

    def test_panel_overlap(self):
        self.page["panels"][1]["box"][1] = 300
        with self.assertRaisesRegex(ValueError, "Overlapping"):
            check_page(self.page, self.root)

    def test_outside_canvas(self):
        self.page["panels"][0]["box"][2] = 4000
        with self.assertRaisesRegex(ValueError, "outside canvas"):
            check_page(self.page, self.root)

    def test_outside_panel_lettering(self):
        self.page["panels"][0]["lettering"][0]["box"][0] = 1700
        with self.assertRaisesRegex(ValueError, "Lettering outside"):
            check_page(self.page, self.root)

    def test_path_traversal(self):
        with self.assertRaisesRegex(ValueError, "escapes"):
            safe_path(self.root, "../private")

    def test_absolute_path_outside_repo(self):
        with self.assertRaisesRegex(ValueError, "escapes"):
            safe_path(self.root, "/etc/passwd")

    def test_text_overflow(self):
        layer = copy.deepcopy(self.page["panels"][0]["lettering"][0])
        layer["text"] = "Very much too long. " * 100
        with self.assertRaisesRegex(ValueError, "overflows"):
            letter(ImageDraw.Draw(Image.new("RGB", (1800, 2546))), layer, (0, 0), self.root)

    def test_schema_rejects_unknown_fields(self):
        self.page["typo"] = True
        with self.assertRaises(ValueError):
            check_page(self.page, self.root)

    def test_approval_requires_review_checks(self):
        self.page["review"].update(status="approved", approved_by="Reviewer")
        with self.assertRaisesRegex(ValueError, "all review checks"):
            check_page(self.page, self.root)

    def test_render_three_formats_and_dimensions(self):
        dest = self.root / "exports/page"
        render_page(self.page, dest, self.root, allow_draft=True)
        for extension in (".png", ".jpg", ".pdf"):
            self.assertTrue(dest.with_suffix(extension).is_file())
        with Image.open(dest.with_suffix(".png")) as image:
            self.assertEqual(image.size, (1800, 2546))
        self.assertTrue(dest.with_suffix(".pdf").read_bytes().startswith(b"%PDF"))


if __name__ == "__main__":
    unittest.main()
