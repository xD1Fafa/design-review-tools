"""Build a review set (review.json) for the Review page, with every screenshot embedded as a data URL.

Usage:
  python make_review_set.py --title "Release 2.4" --out review.json shots/home.png shots/pricing.png
  python make_review_set.py --title "Release 2.4" --out review.json --spec items.json

A spec is a JSON list of items: {"id", "title", "image" (a file path), "url", "text", "group"}; only "image" or "text" is needed.
Image paths in a spec are relative to the spec file. Without a spec, each image becomes one item named after its file.
"""
import argparse
import base64
import json
import mimetypes
import sys
from pathlib import Path

LIMIT = 4_500_000  # the page keeps about 5 MB in the browser; larger sets work but must be exported before closing


def data_url(path):
    mime = mimetypes.guess_type(path.name)[0] or "image/png"
    if not mime.startswith("image/"):
        sys.exit(f"Not an image: {path}")
    return f"data:{mime};base64," + base64.b64encode(path.read_bytes()).decode("ascii")


def build(title, images=(), spec=None):
    items = []
    if spec:
        base = Path(spec).parent
        for i, raw in enumerate(json.loads(Path(spec).read_text(encoding="utf-8"))):
            item = {k: str(raw[k]) for k in ("id", "title", "url", "text", "group") if raw.get(k)}
            item.setdefault("id", f"item{i + 1}")
            if raw.get("image"):
                item["image"] = data_url(base / raw["image"])
            if "image" not in item and "text" not in item:
                sys.exit(f"Item {item['id']} has neither image nor text")
            items.append(item)
    seen = {it["id"] for it in items}
    for img in images:
        p = Path(img)
        sid, n = p.stem, 2
        while sid in seen:  # keep ids unique: verdicts are matched by id
            sid, n = f"{p.stem}-{n}", n + 1
        seen.add(sid)
        items.append({"id": sid, "title": p.stem.replace("-", " ").replace("_", " "), "image": data_url(p)})
    if not items:
        sys.exit("No items: give image files or --spec")
    return {"title": title, "items": items}


def main(argv=None):
    ap = argparse.ArgumentParser(description=__doc__, formatter_class=argparse.RawDescriptionHelpFormatter)
    ap.add_argument("images", nargs="*")
    ap.add_argument("--title", default="Review")
    ap.add_argument("--spec")
    ap.add_argument("--out", default="review.json")
    a = ap.parse_args(argv)
    text = json.dumps(build(a.title, a.images, a.spec), ensure_ascii=False)
    Path(a.out).write_text(text, encoding="utf-8")
    size = len(text.encode("utf-8"))
    print(f"Wrote {a.out}: {len(json.loads(text)['items'])} items, {size / 1e6:.1f} MB")
    if size > LIMIT:
        print("Warning: larger than the browser can keep. The review works, but export it before closing the page.")


if __name__ == "__main__":
    main()
