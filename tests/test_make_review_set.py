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
        tmp = tempfile.TemporaryDirectory()
        self.addCleanup(tmp.cleanup)
        self.dir = Path(tmp.name)
        (self.dir / "set" / "shots").mkdir(parents=True)
        for n in ("home.png", "home-page.png"):
            (self.dir / "set" / "shots" / n).write_bytes(PNG)
        (self.dir / "id_rsa").write_text("SECRET")
        (self.dir / "set" / "fake.png").write_text("not an image")

    def spec(self, items):
        p = self.dir / "set" / "items.json"
        p.write_text(json.dumps(items))
        return str(p)

    def test_images_become_items_with_unique_ids(self):
        s = m.build("T", [self.dir / "set/shots/home.png", self.dir / "set/shots/home.png"])
        self.assertEqual([i["id"] for i in s["items"]], ["home", "home-2"])
        self.assertTrue(s["items"][0]["image"].startswith("data:image/png;base64,"))

    def test_spec_paths_are_relative_to_the_spec(self):
        s = m.build("T", spec=self.spec([{"id": "home", "title": "Home", "image": "shots/home.png", "url": "https://x"},
                                         {"title": "Copy", "text": "Release notes"}]))
        self.assertEqual(s["items"][0]["url"], "https://x")
        self.assertEqual(s["items"][1], {"id": "item2", "title": "Copy", "text": "Release notes"})

    def test_refuses_paths_outside_the_spec_folder(self):
        for bad in ("../id_rsa", str(self.dir / "id_rsa"), "../set/../id_rsa"):
            with self.subTest(bad=bad), self.assertRaises(SystemExit):
                m.build("T", spec=self.spec([{"image": bad}]))

    def test_refuses_files_that_are_not_images(self):
        with self.assertRaises(SystemExit):
            m.build("T", [self.dir / "id_rsa"])  # no image extension
        with self.assertRaises(SystemExit):
            m.build("T", [self.dir / "set/fake.png"])  # image extension, not image content
        with self.assertRaises(SystemExit):
            m.build("T", spec=self.spec([{"image": "fake.png"}]))

    def test_refuses_badly_shaped_specs(self):
        for bad in ({"items": []}, ["text"], [{"title": "Nothing"}]):
            with self.subTest(bad=bad), self.assertRaises(SystemExit):
                m.build("T", spec=self.spec(bad))

    def test_html_embeds_the_set_safely(self):
        spec = self.spec([{"id": "x", "title": "</script><script>alert(1)</script>", "text": "t"}])
        out = self.dir / "review.html"
        m.main(["--title", "Run", "--spec", spec, "--html", str(out)])
        html = out.read_text(encoding="utf-8")
        self.assertEqual(html.count("<script>"), 2)  # the embedded set and the page's own script, nothing injected
        self.assertIn("window.REVIEW_SET=", html)
        self.assertNotIn("alert(1)</script>", html)
        self.assertFalse((self.dir / "review.json").exists())  # --html alone writes no JSON

    def test_cli_writes_the_file(self):
        out = self.dir / "review.json"
        m.main(["--title", "Run", "--out", str(out), str(self.dir / "set/shots/home-page.png")])
        d = json.loads(out.read_text(encoding="utf-8"))
        self.assertEqual((d["title"], d["items"][0]["title"]), ("Run", "home page"))


if __name__ == "__main__":
    unittest.main()
