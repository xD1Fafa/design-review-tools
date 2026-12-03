"""Build a review set (review.json) for the Review page, with every screenshot embedded as a data URL.

Usage:
  python make_review_set.py --title "Release 2.4" --out review.json shots/home.png shots/pricing.png
  python make_review_set.py --title "Release 2.4" --out review.json --spec items.json
  python make_review_set.py --title "Release 2.4" --html review.html --spec items.json

--html writes the Review page itself with the set built in: open that one file in a browser, nothing to drop.

A spec is a JSON list of items: {"id", "title", "image" (a file path), "url", "text", "group"}; only "image" or "text" is needed.
Image paths in a spec are relative to the spec file and must stay inside its folder. Without a spec, each image becomes one
item named after its file. Only PNG, JPEG, WebP and GIF files are accepted, checked by extension and by content.
"""
import argparse
import base64
import json
import sys
from pathlib import Path

LIMIT = 4_500_000  # the page keeps about 5 MB in the browser; larger sets work but must be exported before closing
MAX_IMAGE = 20_000_000
TEMPLATE = Path(__file__).resolve().parent.parent / "assets" / "review.html"
TYPES = {".png": "image/png", ".jpg": "image/jpeg", ".jpeg": "image/jpeg", ".webp": "image/webp", ".gif": "image/gif"}


def is_image(head, mime):
    return {"image/png": head.startswith(b"\x89PNG\r\n\x1a\n"),
            "image/jpeg": head.startswith(b"\xff\xd8\xff"),
            "image/gif": head[:6] in (b"GIF87a", b"GIF89a"),
            "image/webp": head[:4] == b"RIFF" and head[8:12] == b"WEBP"}[mime]


def data_url(path, inside=None):
    path = Path(path).resolve()
    if inside is not None and not path.is_relative_to(Path(inside).resolve()):
        sys.exit(f"Refused: {path} is outside the spec's folder")
    mime = TYPES.get(path.suffix.lower())
    if not mime:
        sys.exit(f"Refused: {path.name} is not a PNG, JPEG, WebP or GIF file")
    if not path.is_file():
        sys.exit(f"Not found: {path}")
    if path.stat().st_size > MAX_IMAGE:
        sys.exit(f"Refused: {path.name} is larger than {MAX_IMAGE // 1_000_000} MB")
    data = path.read_bytes()
    if not is_image(data[:12], mime):
        sys.exit(f"Refused: {path.name} does not contain {mime} data")
    return f"data:{mime};base64," + base64.b64encode(data).decode("ascii")


def build(title, images=(), spec=None):
    items = []
    if spec:
        base = Path(spec).parent
        try:
            raw_items = json.loads(Path(spec).read_text(encoding="utf-8"))
        except (OSError, ValueError) as e:
            sys.exit(f"Cannot read spec {spec}: {e}")
        if not isinstance(raw_items, list) or not all(isinstance(r, dict) for r in raw_items):
            sys.exit("A spec must be a JSON list of objects")
        for i, raw in enumerate(raw_items):
            item = {k: str(raw[k]) for k in ("id", "title", "url", "text", "group") if raw.get(k)}
            item.setdefault("id", f"item{i + 1}")
            if raw.get("image"):
                item["image"] = data_url(base / str(raw["image"]), inside=base)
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


def page(review_set, template=TEMPLATE):
    """The Review page with the set embedded. Every < is escaped so text in the set cannot close the script tag."""
    html = Path(template).read_text(encoding="utf-8")
    if html.count("<script>") != 1:
        sys.exit(f"Unexpected template: {template}")
    data = json.dumps(review_set, ensure_ascii=False).replace("<", "\\u003c")
    return html.replace("<script>", f"<script>window.REVIEW_SET={data};</script>\n<script>", 1)


def main(argv=None):
    ap = argparse.ArgumentParser(description=__doc__, formatter_class=argparse.RawDescriptionHelpFormatter)
    ap.add_argument("images", nargs="*")
    ap.add_argument("--title", default="Review")
    ap.add_argument("--spec")
    ap.add_argument("--out", help="write the set as JSON, to drop on the Review page")
    ap.add_argument("--html", help="write the Review page with the set built in")
    a = ap.parse_args(argv)
    if not (a.out or a.html):
        a.out = "review.json"
    review_set = build(a.title, a.images, a.spec)
    text = json.dumps(review_set, ensure_ascii=False)
    for target, content in ((a.out, text), (a.html, a.html and page(review_set))):
        if target:
            Path(target).write_text(content, encoding="utf-8")
            print(f"Wrote {target}: {len(review_set['items'])} items")
    size = len(text.encode("utf-8"))
    if size > LIMIT:
        print("Warning: larger than the browser can keep. The review works, but export it before closing the page.")


if __name__ == "__main__":
    main()
