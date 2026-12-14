"""Check localized Markdown and the result of mkdocs build --strict."""
import re
import sys
from collections import Counter
from html.parser import HTMLParser
from pathlib import Path
from urllib.parse import unquote, urlsplit

ROOT = Path(__file__).resolve().parents[1]
SOURCE = ROOT / "book_src"
LANGUAGES = ("en", "uk", "zh")
ANCHOR = re.compile(r'^#+ .*?\{:\s*id="([^"]+)"\s*\}', re.MULTILINE)


def anchors(path):
    return set(ANCHOR.findall(path.read_text(encoding="utf-8")))


def check_sources():
    for original in SOURCE.glob("*.md"):
        for lang in LANGUAGES:
            page = SOURCE / lang / original.name
            if not page.is_file():
                yield f"Missing translation: {page}"
                continue
            for anchor in sorted(anchors(original) - anchors(page)):
                yield f"Missing section: {page}#{anchor}"


class Links(HTMLParser):
    def __init__(self):
        super().__init__()
        self.paths = []
        self.ids = set()
        self.media = 0

    def handle_starttag(self, tag, attrs):
        attrs = dict(attrs)
        if "id" in attrs:
            self.ids.add(attrs["id"])
        for attr in ("src", "href"):
            if not attrs.get(attr):
                continue
            url = urlsplit(attrs[attr])
            if url.scheme or url.netloc or url.path.startswith("/"):
                continue
            self.paths.append(url)
            if attr == "src" and tag in {"img", "source", "video"}:
                self.media += 1


def check_build(site):
    pages = {}
    media = Counter()
    for page in site.rglob("index.html"):
        links = Links()
        links.feed(page.read_text(encoding="utf-8"))
        pages[page] = links
        lang = page.relative_to(site).parts[0]
        media[lang if lang in LANGUAGES else "ru"] += links.media
    for lang in ("", *LANGUAGES):
        for original in SOURCE.glob("*.md"):
            slug = "" if original.stem == "index" else original.stem
            expected = site / lang / slug / "index.html"
            if expected not in pages:
                yield f"Missing output: {expected}"
            else:
                for anchor in sorted(anchors(original) - pages[expected].ids):
                    yield f"Section not rendered: {expected}#{anchor}"
    for page, links in pages.items():
        for url in links.paths:
            target = (page.parent / unquote(url.path)).resolve()
            if target.is_dir():
                target /= "index.html"
            if not target.is_file():
                yield f"{page.relative_to(site)} -> {url.geturl()}"
    print(f"{len(pages)} pages. Local media references: {dict(media)}")


if __name__ == "__main__":
    site = Path(sys.argv[1]).resolve() if len(sys.argv) > 1 else ROOT / "docs"
    errors = [*check_sources(), *check_build(site)]
    for error in errors:
        print(error, file=sys.stderr)
    sys.exit(bool(errors))
