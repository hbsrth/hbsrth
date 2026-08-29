import hashlib
import tempfile
import unittest
from pathlib import Path

from PIL import Image, ImageChops, ImageStat

from tools.profile_experience import ANIMATION_SPECS, build_assets, build_readme


class ProfileExperienceTests(unittest.TestCase):
    def test_build_assets_creates_five_distinct_looping_cinematic_animations(self) -> None:
        with tempfile.TemporaryDirectory() as directory:
            output = Path(directory)
            build_assets(output)

            hashes: set[str] = set()
            for filename, (size, minimum_frames) in ANIMATION_SPECS.items():
                path = output / filename
                self.assertTrue(path.is_file(), filename)
                with Image.open(path) as animation:
                    self.assertEqual(animation.size, size, filename)
                    self.assertGreaterEqual(animation.n_frames, minimum_frames, filename)
                    self.assertEqual(animation.info.get("loop"), 0, filename)
                    first = animation.convert("RGB")
                    animation.seek(animation.n_frames - 1)
                    last = animation.convert("RGB")
                    seam = ImageStat.Stat(ImageChops.difference(first, last)).mean
                    self.assertLess(sum(seam) / len(seam), 2.0, filename)
                self.assertLess(path.stat().st_size, 9_000_000, filename)
                hashes.add(hashlib.sha256(path.read_bytes()).hexdigest())

            self.assertEqual(len(hashes), len(ANIMATION_SPECS))
            self.assertLess(sum((output / name).stat().st_size for name in ANIMATION_SPECS), 28_000_000)

    def test_build_readme_composes_a_sales_focused_animated_microsite(self) -> None:
        readme = build_readme()

        for filename in ANIMATION_SPECS:
            self.assertIn(f"assets/{filename}", readme)
        self.assertGreaterEqual(readme.count("<details>"), 3)
        self.assertGreaterEqual(readme.count("https://surth.dev"), 5)
        self.assertIn("From invisible to impossible to ignore", readme)
        self.assertIn("Choose what your business needs", readme)
        self.assertIn("ENTER SURTH.DEV", readme)
        self.assertNotIn("Currently curating", readme)

    def test_committed_profile_matches_the_generator_and_passes_asset_contracts(self) -> None:
        root = Path(__file__).resolve().parents[1]
        self.assertEqual((root / "README.md").read_text(encoding="utf-8"), build_readme())

        total_size = 0
        hashes: set[str] = set()
        for filename, (size, minimum_frames) in ANIMATION_SPECS.items():
            path = root / "assets" / filename
            with Image.open(path) as animation:
                self.assertEqual(animation.size, size, filename)
                self.assertGreaterEqual(animation.n_frames, minimum_frames, filename)
                self.assertEqual(animation.info.get("loop"), 0, filename)
            total_size += path.stat().st_size
            hashes.add(hashlib.sha256(path.read_bytes()).hexdigest())
        self.assertEqual(len(hashes), len(ANIMATION_SPECS))
        self.assertLess(total_size, 28_000_000)


if __name__ == "__main__":
    unittest.main()
