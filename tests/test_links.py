"""Check relative links, images and heading anchors across the published Markdown pages.

The rules follow GitHub closely enough for this repository. Fenced and inline code is
ignored, heading slugs keep Unicode letters and numbers, repeated headings gain -1, -2
suffixes, and filenames must match in case even on a case-insensitive disk.
"""

import os
import re
import tempfile
import unicodedata
import unittest
from fnmatch import fnmatchcase
from pathlib import Path
from urllib.parse import unquote

ROOT = Path(__file__).resolve().parents[1]
FOLDERS = ("audit", "cases", "docs", "study", "evidence", "investigation")
FENCE = re.compile(r" {0,3}(`{3,}|~{3,})")
HEADING = re.compile(r" {0,3}#{1,6}[ \t]+(.+?)(?:[ \t]+#+)?[ \t]*$")
HTML_ANCHOR = re.compile(r"<a\b[^>]*?\b(?:id|name)=\"([^\"]+)\"")
TARGET = re.compile(
    r"\]\(\s*(<[^>]+>|[^)\s]+)"  # inline links and images
    r"|^ {0,3}\[[^\]]+\]:\s*(<[^>]+>|\S+)"  # reference definitions
    r"|<(?:a|img)\b[^>]*?\b(?:href|src)=\"([^\"]+)\""  # HTML links and images
)


def ignore_patterns(root):
    path = root / ".gitignore"
    lines = path.read_text(encoding="utf-8").splitlines() if path.is_file() else []
    return [
        line.strip() for line in lines if line.strip() and line.strip()[0] not in "#!"
    ]


def ignored(relative, patterns):
    for pattern in patterns:
        parts = relative.parts[:1] if pattern.startswith("/") else relative.parts
        if any(fnmatchcase(part, pattern.strip("/")) for part in parts):
            return True
    return False


def published_pages(root, patterns):
    pages = [root / "README.md"]
    for folder in FOLDERS:
        pages += sorted((root / folder).rglob("*.md"))
    return [
        p for p in pages if p.is_file() and not ignored(p.relative_to(root), patterns)
    ]


def prose(text):
    """Yield numbered lines that sit outside fenced code blocks."""
    fence = None
    for number, line in enumerate(text.splitlines(), 1):
        if fence:
            closing = line.strip()
            if closing and set(closing) == {fence[0]} and len(closing) >= len(fence):
                fence = None
        elif FENCE.match(line):
            fence = FENCE.match(line).group(1)
        else:
            yield number, line


def slug(heading):
    text = re.sub(r"!?\[([^\]]*)\]\([^)]*\)", r"\1", heading)
    text = re.sub(r"<[^>]+>", "", text).strip().lower()
    category = unicodedata.category
    kept = (
        c for c in text if c in " -" or category(c)[0] in "LMN" or category(c) == "Pc"
    )
    return "".join(kept).replace(" ", "-")


def anchors(page):
    headings, explicit = set(), set()
    for _, line in prose(page.read_text(encoding="utf-8")):
        explicit.update(HTML_ANCHOR.findall(line))
        match = HEADING.match(line)
        if match:
            base = name = slug(match.group(1))
            count = 0
            while name in headings:
                count += 1
                name = f"{base}-{count}"
            headings.add(name)
    return headings | explicit


def exact_case(root, relative):
    folder = root
    for part in relative.parts:
        if not folder.is_dir() or part not in os.listdir(folder):
            return False
        folder = folder / part
    return True


def problem(root, page, link, patterns, cache):
    if re.match(r"[A-Za-z][A-Za-z0-9+.-]*:|//", link):
        return None
    if link.startswith("/"):
        return "absolute path"
    path, _, fragment = link.partition("#")
    path = unquote(path.partition("?")[0])
    target = Path(os.path.normpath(page.parent / path)) if path else page
    try:
        relative = target.relative_to(root)
    except ValueError:
        return "outside the repository"
    if not target.exists():
        return "missing file"
    if not exact_case(root, relative):
        return "filename case differs"
    if ignored(relative, patterns):
        return "excluded by .gitignore"
    if fragment and target.suffix == ".md":
        if target not in cache:
            cache[target] = anchors(target)
        if unquote(fragment) not in cache[target]:
            return "missing anchor"
    return None


def broken_links(root, pages, patterns):
    """Return (source, line, link, reason) for each local reference that would not resolve."""
    found, cache = [], {}
    for page in pages:
        source = page.relative_to(root).as_posix()
        for number, line in prose(page.read_text(encoding="utf-8")):
            for groups in TARGET.findall(re.sub(r"(`+).+?\1", "", line)):
                link = next(g for g in groups if g)
                reason = problem(root, page, link.strip("<>"), patterns, cache)
                if reason:
                    found.append((source, number, link, reason))
    return found


def describe(entry):
    return "{}:{}: {} ({})".format(*entry)


FIXTURE = {
    ".gitignore": "*.parquet\n/build/\n",
    "README.md": """# Home

## Café, ½ «résumé»?
## Results
## Results

[self](#café-½-résumé) [encoded](#caf%C3%A9-%C2%BD-r%C3%A9sum%C3%A9) [second](#results-1)
[page](docs/page.md#linked-heading) [html](docs/page.md#custom) ![figure](docs/figure.svg)
[web](https://example.com/a#b) `[span](missing-span.md)` [up](docs/../docs/page.md)
```text
[fenced](missing-fence.md)
```

[gone](docs/gone.md)
![lost](docs/lost.svg)
[anchor](docs/page.md#nowhere) [third](#results-2) [case](docs/Page.md)
[escape](../outside.md) [root](/docs/page.md) [data](docs/data.parquet)
""",
    "docs/page.md": '## [Linked heading](../README.md)\n<a id="custom"></a>\n'
    "[back](../README.md#home)\n[ref]: missing-ref.md\n",
    "docs/figure.svg": "<svg/>",
    "audit/methods.md": "[table](absent.csv)\n",
    "docs/data.parquet": "",
    "notes/unpublished.md": "[skip](nowhere.md)\n",
    "../outside.md": "# Outside\n",
}


class LinkTests(unittest.TestCase):
    def test_published_pages_have_no_broken_local_links(self):
        patterns = ignore_patterns(ROOT)
        pages = published_pages(ROOT, patterns)
        self.assertIn(ROOT / "README.md", pages)
        found = broken_links(ROOT, pages, patterns)
        self.assertFalse(found, "\n" + "\n".join(map(describe, found)))

    def test_slugs_follow_github_punctuation_rules(self):
        self.assertEqual(slug("06. Two prices, then one"), "06-two-prices-then-one")
        self.assertEqual(
            slug("The 172.9 million NFL records"), "the-1729-million-nfl-records"
        )
        self.assertEqual(slug("`code` *em* — dash"), "code-em--dash")
        self.assertEqual(slug("[Source coverage](../archive.md)"), "source-coverage")

    def test_synthetic_fixture_reports_each_broken_reference(self):
        with tempfile.TemporaryDirectory() as temp:
            root = Path(temp).resolve() / "repo"
            for name, text in FIXTURE.items():
                path = root / name
                path.parent.mkdir(parents=True, exist_ok=True)
                path.write_text(text, encoding="utf-8")
            patterns = ignore_patterns(root)
            found = broken_links(root, published_pages(root, patterns), patterns)
        self.assertCountEqual(
            [(source, link) for source, _, link, _ in found],
            [
                ("audit/methods.md", "absent.csv"),
                ("README.md", "docs/gone.md"),
                ("README.md", "docs/lost.svg"),
                ("README.md", "docs/page.md#nowhere"),
                ("README.md", "#results-2"),
                ("README.md", "docs/Page.md"),
                ("README.md", "../outside.md"),
                ("README.md", "/docs/page.md"),
                ("README.md", "docs/data.parquet"),
                ("docs/page.md", "missing-ref.md"),
            ],
        )
        reasons = {link: reason for _, _, link, reason in found}
        self.assertIn(
            reasons["docs/Page.md"], ("filename case differs", "missing file")
        )
        self.assertEqual(reasons["docs/data.parquet"], "excluded by .gitignore")
        self.assertEqual(reasons["../outside.md"], "outside the repository")
        self.assertIn("README.md:14: docs/gone.md (missing file)", map(describe, found))


if __name__ == "__main__":
    unittest.main()
