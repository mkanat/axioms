"""Audit nominal rivals for a later English disambiguation flag, only after scoring."""

from __future__ import annotations

import argparse
import gzip
from collections import Counter
from pathlib import Path
from tempfile import TemporaryDirectory
from typing import TYPE_CHECKING

from ai.training.corpus.articles.prepare import check
from ai.training.corpus.simple.pair import EVALUATION, TRAINING, exact_titles
from ai.training.corpus.simple.source import DEST, Download, properties, saved

if TYPE_CHECKING:
    from collections.abc import Iterable, Iterator

ENGLISH = Download(
    DEST / "en.props.sql.gz",
    "https://dumps.wikimedia.org/enwiki/20260601/enwiki-20260601-page_props.sql.gz",
    "4d0ad9bac166948281e3fdcfda42c20338067272a4b07ae5127b41e5d6dd61ca",
)
TABLE = Path(__file__).with_name("rival-marks.tsv")
TABLE_SHA = "69112ab630d4b473414517402457d62dbb3c63c003f168de1fde411c4dcb9f10"


def conflicts() -> set[int]:
    """Use the full set of title conflicts, independently of pair and rival eligibility."""
    simple, names = exact_titles(DEST)
    a: dict[int, int] = {}
    b: dict[int, int] = {}
    for sid, en, q, _ in saved():
        if sid and q:
            a[sid] = q
        if en:
            b[en] = q
    pages = {
        names[title]
        for sid, title in simple.items()
        if sid in a and names[title] in b and a[sid] != b[names[title]]
    }
    if len(pages) != 5562:
        raise ValueError("Incomplete title conflicts")
    return pages


def extract() -> None:
    """Keep one page ID, June item number and flag per candidate in numeric order."""
    ENGLISH.fetch()
    wanted = conflicts()
    with gzip.open(ENGLISH.path, "rb") as file:
        props = properties(file, wanted=wanted)
    with (DEST / TABLE.name).open("w", encoding="ascii", newline="\n") as output:
        for page in sorted(wanted):
            item = props.entities.get(page, 0)
            output.write(f"{page}\t{item}\t{int(page in props.ambiguous)}\n")


def flags(rows: Iterable[str], support: dict[int, tuple[int, int]]) -> Iterator[str]:
    """Only genuine QID agreement can turn absence of the flag into a negative."""
    for row in rows:
        if row == "\n":
            yield ""
            continue
        page, q, *_ = row.split("\t")
        item, flag = support[int(page)]
        yield str(flag) if item > 0 and q == f"Q{item}" else "-"


def public(parts: tuple[str, ...]) -> None:
    """Project held-back editorial status separately from the original opportunities."""
    check(TABLE, TABLE_SHA)
    data: dict[int, tuple[int, int]] = {}
    with TABLE.open("rb") as rows:
        for row in rows:
            page, item, flag = map(int, row.split())
            data[page] = (item, flag)
    root = DEST / "different"
    for part in parts:
        prefix = f"{part}.rival.en"
        with (root / f"{prefix}.meta").open(encoding="ascii") as file:
            values = list(flags(file, data))
        with TemporaryDirectory(dir=root) as directory:
            path = Path(directory) / f"{prefix}.marks"
            path.write_text("".join(s + "\n" for s in values), encoding="ascii")
            path.replace(root / path.name)
        print(part, dict(Counter(values)), flush=True)


if __name__ == "__main__":
    parser = argparse.ArgumentParser(description=__doc__)
    parser.add_argument("phase", choices=("extract", "development", "evaluation"))
    args = parser.parse_args()
    if args.phase == "extract":
        extract()
    else:
        public(TRAINING if args.phase == "development" else EVALUATION)
