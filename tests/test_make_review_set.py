import base64
import json
import sys
import tempfile
import unittest
from pathlib import Path

sys.path.insert(0, str(Path(__file__).resolve().parents[1] / "plugins/visual-review/skills/visual-review/scripts"))
import make_review_set as m  # noqa: E402

PNG = base64.b64decode("iVBORw0KGgoAAAANSUhEUgAAAAEAAAABCAYAAAAfFcSJAAAADUlEQVR42mNk+M9QDwADhgGAWjR9awAAAABJRU5ErkJggg==")


class MakeReviewSetTest(unittest.TestCase):
    def setUp(self):
        self.dir = Path(tempfile.mkdtemp())
        (self.dir / "shots").mkdir()
        for n in ("home.png", "home-page.png"):
            (self.dir / "shots" / n).write_bytes(PNG)

    def test_images_become_items_with_unique_ids(self):
        s = m.build("T", [self.dir / "shots/home.png", self.dir / "shots/home.png"])
        self.assertEqual([i["id"] for i in s["items"]], ["home", "home-2"])
        self.assertTrue(s["items"][0]["image"].startswith("data:image/png;base64,"))

    def test_spec_paths_are_relative_to_the_spec(self):
        spec = self.dir / "items.json"
        spec.write_text(json.dumps([{"id": "home", "title": "Home", "image": "shots/home.png", "url": "https://x"},
                                    {"title": "Copy", "text": "Release notes"}]))
        s = m.build("T", spec=str(spec))
        self.assertEqual(s["items"][0]["url"], "https://x")
        self.assertEqual(s["items"][1], {"id": "item2", "title": "Copy", "text": "Release notes"})

    def test_item_without_image_or_text_is_refused(self):
        spec = self.dir / "bad.json"
        spec.write_text(json.dumps([{"title": "Nothing"}]))
        with self.assertRaises(SystemExit):
            m.build("T", spec=str(spec))

    def test_cli_writes_the_file(self):
        out = self.dir / "review.json"
        m.main(["--title", "Run", "--out", str(out), str(self.dir / "shots/home-page.png")])
        d = json.loads(out.read_text(encoding="utf-8"))
        self.assertEqual((d["title"], d["items"][0]["title"]), ("Run", "home page"))


if __name__ == "__main__":
    unittest.main()
