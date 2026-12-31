"""Fetch pinned Wikimedia files and read only the selected source columns."""

from __future__ import annotations

import argparse
import gzip
import hashlib
import io
import lzma
import re
import subprocess
from importlib import import_module
from pathlib import Path
from tempfile import TemporaryDirectory
from typing import TYPE_CHECKING, NamedTuple

from ai.training.corpus import encyclopedia
from ai.training.corpus.articles.prepare import RAW, check
from ai.training.corpus.prepare import ROOT

if TYPE_CHECKING:
    from collections.abc import Iterable, Iterator

DEST = ROOT / "simple"
ROSTER = Path(__file__).with_name("roster.tsv.xz")
COMPRESSED_SHA = "bd85960570312cbb459127d9acf8618072d406ad8012944f99fd188fad9cc20c"
ROSTER_SHA = "506086e8a349fdec2df2b864539c1467cc856d976eb9da82430f45835ff2d007"
COMMIT = "b04c8d1ceb2f5cd4588862100d08de323dccfbaa"


class Download(NamedTuple):
    """A pinned data file with a release URL and SHA-256."""

    path: Path
    url: str
    digest: str

    def fetch(self) -> None:
        """Publish only if the downloaded file agrees with the recorded digest."""
        if self.path.exists():
            check(self.path, self.digest)
            return
        self.path.parent.mkdir(parents=True, exist_ok=True)
        with TemporaryDirectory(dir=self.path.parent) as hold:
            temporary = Path(hold) / "data"
            subprocess.run(
                [
                    "curl",
                    "--silent",
                    "--show-error",
                    "--fail",
                    "--location",
                    "--retry",
                    "3",
                    "--max-time",
                    "300",
                    "--output",
                    temporary,
                    self.url,
                ],
                check=True,
            )
            check(temporary, self.digest)
            temporary.replace(self.path)


SIMPLE = Download(
    DEST / "simple.parquet",
    "https://huggingface.co/datasets/wikimedia/wikipedia/resolve/"
    f"{COMMIT}/20231101.simple/train-00000-of-00001.parquet",
    "31bded16768a47c286becd292079122f5d7d4397a17b87d4250a00ccd581e6f0",
)
PROPS = Download(
    DEST / "props.sql.gz",
    "https://dumps.wikimedia.org/simplewiki/20260501/"
    "simplewiki-20260501-page_props.sql.gz",
    "7c1c6575fc8baacfcb71ce52637eba2f93e140dc739c0fd21194789e09c03c33",
)
ENTITY = re.compile(rb"\(([0-9]+),'wikibase_item','Q([1-9][0-9]*)',NULL\)")
DISAMBIGUATION = re.compile(rb"\(([0-9]+),'disambiguation',")


class Properties(NamedTuple):
    """Read integer item IDs separately from the editorial disambiguation marks."""

    entities: dict[int, int]
    ambiguous: set[int]


def properties(lines: Iterable[bytes], *, wanted: set[int] | None = None) -> Properties:
    """Recognize the two properties without executing any dump statements."""
    items: dict[int, int] = {}
    marked: set[int] = set()
    for line in lines:
        if not line.startswith(b"INSERT INTO `page_props` VALUES "):
            continue
        matches = ENTITY.findall(line)
        if len(matches) != line.count(b",'wikibase_item',"):
            raise ValueError("Unexpected entity record")
        for page, q in matches:
            key = int(page)
            if wanted is not None and key not in wanted:
                continue
            if key in items:
                raise ValueError("Duplicate entity record")
            items[key] = int(q)
        for page in map(int, DISAMBIGUATION.findall(line)):
            if wanted is None or page in wanted:
                marked.add(page)
    return Properties(items, marked)


def saved() -> Iterator[tuple[int, int, int, int]]:
    """Check both the distributed archive and the exact numeric rows it contains."""
    check(ROSTER, COMPRESSED_SHA)
    raw = lzma.decompress(ROSTER.read_bytes())
    if hashlib.sha256(raw).hexdigest() != ROSTER_SHA:
        raise ValueError("Incorrect roster data")
    with io.BytesIO(raw) as rows:
        for line in rows:
            simple, english, item, marked = map(int, line.split(b"\t"))
            yield simple, english, item, marked


def assignments(*, roster: bool = False) -> Properties:
    """Require exactly the metadata release pinned for this study."""
    if roster:
        data = Properties({}, set())
        for simple, _, item, marked in saved():
            if simple and item:
                data.entities[simple] = item
            if marked:
                data.ambiguous.add(simple)
        return data
    check(PROPS.path, PROPS.digest)
    with gzip.open(PROPS.path, "rb") as file:
        data = properties(file)
    if len(data.entities) != 402_110 or len(data.ambiguous) != 5_284:
        raise ValueError("Missing Simple English metadata")
    return data


def titles(files: Iterable[Path]) -> Iterator[tuple[int, str]]:
    """Keep original title spellings. These queries cannot return any text bodies."""
    db = import_module("duckdb")
    with db.connect(
        config={
            "threads": 1,
            "temp_directory": str(DEST / "duck"),
            "memory_limit": "320MB",
        }
    ) as reader:
        for path in files:
            reader.execute("SELECT id, title FROM read_parquet(?)", [str(path)])
            while block := reader.fetchmany(2000):
                for page, title in block:
                    if not title or any(c in title for c in "\r\n\t"):
                        raise ValueError(f"Invalid page title on page {page}")
                    yield int(page), title


def store(path: Path, rows: Iterable[tuple[int, str]]) -> int:
    """Use a simple sequential file for filtered title lookups."""
    n = 0
    with path.open("w", encoding="utf-8", newline="\n") as file:
        for page, title in rows:
            n += 1
            file.write(f"{page}\t{title}\n")
    return n


def index() -> None:
    """Collect metadata without touching page bodies or any current outcomes."""
    check(SIMPLE.path, SIMPLE.digest)
    inputs = [
        RAW / line.split()[1]
        for line in encyclopedia.MANIFEST.read_text(encoding="utf-8").splitlines()
    ]
    DEST.mkdir(exist_ok=True, parents=True)
    with TemporaryDirectory(dir=DEST) as hold:
        for stem, files in (("simple", [SIMPLE.path]), ("en", inputs)):
            target = Path(hold) / f"{stem}.titles"
            count = store(target, titles(files))
            print(stem, count, "raw titles", flush=True)
            target.replace(DEST / target.name)


if __name__ == "__main__":
    parser = argparse.ArgumentParser(description=__doc__)
    parser.add_argument("--roster", action="store_true")
    args = parser.parse_args()
    SIMPLE.fetch()
    if not args.roster:
        PROPS.fetch()
    assignments(roster=args.roster)
    index()
