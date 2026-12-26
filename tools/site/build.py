#!/usr/bin/env python3
"""Build the GitHub Pages site from the public and unlisted entry points.

Each README.md becomes its directory's index.html and every other Markdown file
becomes a .html page. Linked figures and PDFs are copied; links to anything else
in the repository (Lean sources, TeX, plain directories) go to GitHub.
"""

from __future__ import annotations

import argparse
import os
import re
import shutil
import subprocess
from functools import partial
from html import escape, unescape
from pathlib import Path
from urllib.parse import quote, unquote, urlsplit

SITE_DIR = Path(__file__).resolve().parent
ROOT = SITE_DIR.parents[1]
ASSETS = SITE_DIR / "assets"
TEMPLATE = SITE_DIR / "template.html"
SIMILARITY_FIGURE = SITE_DIR / "similarity.html"
REPO_URL = "https://github.com/mkanat/axioms"
# The CODE in https://CODE.goatcounter.com, where visits are counted.
GOATCOUNTER_CODE = "mkanat"
HOME = ROOT / "README.md"
# Publish AI pages for direct access without linking them from the main site.
ENTRY_POINTS = (HOME, ROOT / "ai" / "README.md")
GRAVITY_NOTES = Path("physics/gravity/notes")
SECTIONS = (
    "space",
    "proof",
    "time",
    "physics",
    "math",
    "computation",
    "computer",
    "complexity",
    "cryptography",
)
MIN_HEADINGS_FOR_CONTENTS = 4
COPIED = frozenset({".svg", ".png", ".jpg", ".jpeg", ".gif", ".webp", ".pdf"})

TITLE_RE = re.compile(r"^# (.+)$", re.MULTILINE)
CONTENTS_HEADING_RE = re.compile(r"^#{2,4} ", re.MULTILINE)
CAPTION_RE = re.compile(r"<p>(?=<em>Figure [A-Z]?\d+)")
LINK_RE = re.compile(r'\b(href|src)="([^"]*)"')


def _page_path(md_path: Path) -> Path:
    """Return the site-relative output path of a Markdown file."""
    relative = md_path.relative_to(ROOT)
    if relative.name == "README.md":
        return relative.with_name("index.html")
    # Gravity articles, calculation pages and topic guides keep their original
    # public URLs when the sources are grouped by the premises they use.
    if relative.is_relative_to(GRAVITY_NOTES):
        if relative.parent == GRAVITY_NOTES / "topics":
            return GRAVITY_NOTES / relative.stem / "index.html"
        folder = "checks" if relative.parent.name == "checks" else ""
        relative = GRAVITY_NOTES / folder / relative.name
    return relative.with_suffix(".html")


def _relative_url(target: Path, page: Path) -> str:
    """Return the URL of site path target, relative to the page linking to it."""
    if target.name == "index.html":
        return quote(os.path.relpath(target.parent, page.parent)) + "/"
    return quote(os.path.relpath(target, page.parent))


def _pandoc(md_path: Path) -> str:
    markdown = md_path.read_text(encoding="utf-8")
    heading = TITLE_RE.search(markdown)
    page = _page_path(md_path)
    command = [
        "pandoc",
        "--from=gfm+smart",
        "--to=html5",
        "--mathml",
        "--strip-comments",
        "--fail-if-warnings",
        f"--template={TEMPLATE}",
        "--toc",
        "--toc-depth=4",
        f"--metadata=pagetitle:{heading[1] if heading else md_path.stem}",
        f"--variable=root:{_relative_url(_page_path(HOME), page)}",
        f"--variable=repo-url:{REPO_URL}",
        f"--variable=goatcounter:{GOATCOUNTER_CODE}",
    ]
    if md_path == HOME:
        command.append("--variable=home")
    if page.parts[0] in SECTIONS:
        command.append(f"--variable=in-{page.parts[0]}")
    if len(CONTENTS_HEADING_RE.findall(markdown)) >= MIN_HEADINGS_FOR_CONTENTS:
        command.append("--variable=contents")
    return subprocess.run(
        command, input=markdown, stdout=subprocess.PIPE, check=True, encoding="utf-8"
    ).stdout


class SiteBuilder:
    """Render pages into output, following links between Markdown files."""

    def __init__(self, output: Path) -> None:
        """Prepare to build into the empty directory output."""
        self.output = output
        self.pending = list(ENTRY_POINTS)
        self.seen = set(ENTRY_POINTS)

    def build(self) -> int:
        """Render pages reachable from either entry point and return the count."""
        shutil.copytree(ASSETS, self.output / ASSETS.name)
        while self.pending:
            md_path = self.pending.pop()
            # Links outside <main> come from the template and are site paths.
            before, main_tag, content = _pandoc(md_path).partition("<main")
            content = LINK_RE.sub(partial(self._rewrite, md_path), content)
            content = CAPTION_RE.sub('<p class="caption">', content)
            if md_path == HOME:
                figure = SIMILARITY_FIGURE.read_text(encoding="utf-8")
                content = content.replace("</h1>", f"</h1>\n{figure}", 1)
            page = self.output / _page_path(md_path)
            page.parent.mkdir(parents=True, exist_ok=True)
            with page.open("x", encoding="utf-8") as output:
                output.write(before + main_tag + content)
        return len(self.seen)

    def _rewrite(self, md_path: Path, match: re.Match[str]) -> str:
        attribute, raw_url = match.groups()
        url = urlsplit(unescape(raw_url))
        if url.scheme or url.netloc or not url.path:
            return match[0]
        target = (md_path.parent / unquote(url.path)).resolve()
        if not target.is_relative_to(ROOT) or not target.exists():
            raise FileNotFoundError(
                f"{md_path.relative_to(ROOT)} links to missing {url.path}"
            )
        new_url = self._site_url(target, _page_path(md_path))
        if url.fragment:
            new_url += f"#{url.fragment}"
        link = f'{attribute}="{escape(new_url)}"'
        if attribute == "href" and target.suffix.lower() == ".pdf":
            event = escape(target.relative_to(ROOT).as_posix())
            link += f' data-goatcounter-click="{event}"'
        return link

    def _site_url(self, target: Path, page: Path) -> str:
        """Add target to the site if it belongs there and return its URL."""
        if (target / "README.md").is_file():
            target /= "README.md"
        if target.suffix == ".md":
            if target not in self.seen:
                self.seen.add(target)
                self.pending.append(target)
            return _relative_url(_page_path(target), page)

        relative = target.relative_to(ROOT)
        if target.suffix.lower() in COPIED:
            copy = self.output / relative
            copy.parent.mkdir(parents=True, exist_ok=True)
            shutil.copy2(target, copy)
            return _relative_url(relative, page)
        kind = "tree" if target.is_dir() else "blob"
        return f"{REPO_URL}/{kind}/main/{quote(relative.as_posix())}"


def main() -> None:
    """Build the site into the directory named on the command line."""
    parser = argparse.ArgumentParser(description=__doc__)
    parser.add_argument("output", type=Path, help="new or empty output directory")
    output: Path = parser.parse_args().output.resolve()
    output.mkdir(parents=True, exist_ok=True)
    if any(output.iterdir()):
        parser.error(f"{output} is not empty")
    print(f"Built {SiteBuilder(output).build()} pages in {output}")


if __name__ == "__main__":
    main()
