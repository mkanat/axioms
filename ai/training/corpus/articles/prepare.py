"""Retain every paragraph of the very same articles as the November 2023 leads."""

from __future__ import annotations

import argparse
import hashlib
import tempfile
from collections import Counter
from concurrent.futures import ProcessPoolExecutor
from contextlib import ExitStack
from importlib import import_module
from multiprocessing import get_context
from pathlib import Path
from typing import TYPE_CHECKING, NamedTuple

from ai.training.corpus import encyclopedia
from ai.training.corpus.prepare import ROOT

if TYPE_CHECKING:
    from collections.abc import Iterator, Sequence

DEST = ROOT / "articles"
RAW = ROOT / "raw" / "encyclopedia"
SPLITS = ("dev", "test", "train")


def check(path: Path, digest: str) -> None:
    """Fail before using an unrecognized page source."""
    with path.open("rb") as stream:
        if hashlib.file_digest(stream, "sha256").hexdigest() != digest:
            raise ValueError(f"Checksum failure in {path}")


def check_leads(parts: Sequence[str]) -> None:
    """Verify the exact IDs, titles and case-sensitive opening paragraphs."""
    manifest = Path(encyclopedia.__file__).with_name("prepared.sha256")
    wanted = {
        encyclopedia.DEST / f"{s}.{ext}" for s in parts for ext in encyclopedia.EXT
    }
    for line in manifest.read_text(encoding="utf-8").splitlines():
        digest, name = line.split()
        if Path(name) in wanted:
            check(Path(name), digest)
            wanted.remove(Path(name))
    if wanted:
        raise ValueError(f"Unpinned lead files {wanted!r}")


class Part(NamedTuple):
    """Input and private spool locations for one Parquet file."""

    path: Path
    digest: str
    directory: Path
    splits: tuple[str, ...]

    def spool(self, split: str) -> Path:
        """Locate a tab-separated file with one line per source page."""
        return self.directory / f"{self.path.stem}.{split}"


def paragraphs(text: str) -> list[str]:
    """Keep even a nonblank line with no tokens under the original convention."""
    return [encyclopedia.tokenize(p) for p in text.split("\n") if p.strip()]


def extract(part: Part) -> int:
    """Tokenize nonblank lines, keeping an entire page together."""
    check(part.path, part.digest)
    db = import_module("duckdb")
    count = 0
    with ExitStack() as stack:
        output = {
            split: stack.enter_context(part.spool(split).open("w", encoding="utf-8"))
            for split in part.splits
        }
        cursor = stack.enter_context(db.connect(config={"threads": 1}))
        cursor.execute("select id, title, text from read_parquet(?)", [str(part.path)])
        while block := cursor.fetchmany(250):
            for page, title, text in block:
                split = encyclopedia.split(page)
                if split not in output:
                    continue
                rows = paragraphs(text)
                if not rows or not rows[0]:
                    raise ValueError(f"No initial paragraph in page {page}")
                output[split].write(
                    "\t".join((page, encyclopedia.tokenize(title), *rows)) + "\n"
                )
                count += 1
    print(part.path.name, count, "pages", flush=True)
    return count


def leads(source: Path, split: str) -> Iterator[tuple[bytes, bytes, bytes]]:
    """Read the retained pages in their exact prepared order."""
    with (
        (source / f"{split}.ids").open("rb") as ids,
        (source / f"{split}.titles").open("rb") as titles,
        (source / f"{split}.txt").open("rb") as lines,
    ):
        for page, title, line in zip(ids, titles, lines, strict=True):
            yield page.rstrip(b"\n"), title.rstrip(b"\n"), line.rstrip(b"\n")


def retained(
    parts: Sequence[Part], source: Path, split: str, totals: Counter[str]
) -> Iterator[tuple[bytes, bytes, bytes]]:
    """Keep the source pages selected in the lead study, verifying every match."""
    reference = leads(source, split)
    next_page = next(reference, None)
    for part in parts:
        with part.spool(split).open("rb") as stream:
            for line in stream:
                page, title, body = line.removesuffix(b"\n").split(b"\t", 2)
                if next_page is None or next_page[0] != page:
                    totals["excluded"] += 1
                    continue
                if next_page[1] != title or next_page[2] != body.partition(b"\t")[0]:
                    raise ValueError(f"Changed title or lead on page {page!r}")
                yield page, title, body
                next_page = next(reference, None)
    if next_page is not None:
        raise ValueError(f"Missing page {next_page[0]!r}")


def merge(parts: Sequence[Part], source: Path, split: str, dest: Path) -> Counter[str]:
    """Expose the article boundaries only after checking the final lead."""
    totals: Counter[str] = Counter()
    stage = parts[0].directory
    with (
        (stage / f"{split}.txt").open("wb") as text,
        (stage / f"{split}.ids").open("wb") as ids,
        (stage / f"{split}.pages").open("wb") as pages,
    ):
        for page, title, body in retained(parts, source, split, totals):
            start = totals["rows"]
            n = body.count(b"\t") + 1
            empty = (
                sum(not p for p in body.split(b"\t"))
                if b"\t\t" in body or body.endswith(b"\t")
                else 0
            )
            text.write(body.replace(b"\t", b"\n") + b"\n")
            ids.write((page + b"\n") * n)
            pages.write(
                b"\t".join((page, str(start).encode(), str(start + n).encode(), title))
                + b"\n"
            )
            totals["pages"] += 1
            totals["rows"] += n
            totals["empty"] += empty
            totals["tokens"] += body.count(b" ") + n - empty
    for ext in ("txt", "ids", "pages"):
        name = f"{split}.{ext}"
        (stage / name).replace(dest / name)
    print(split, dict(totals), flush=True)
    return totals


def main() -> None:
    """Use only pinned input files already prepared by corpus.encyclopedia."""
    parser = argparse.ArgumentParser(description=__doc__)
    parser.add_argument("--workers", type=int, default=4)
    parser.add_argument("--only", choices=("holdouts", "train", "all"), default="all")
    args = parser.parse_args()
    splits = {"all": SPLITS, "holdouts": SPLITS[:2], "train": SPLITS[2:]}[args.only]
    check_leads(splits)
    DEST.mkdir(parents=True, exist_ok=True)
    with tempfile.TemporaryDirectory(dir=DEST) as tmp:
        parts = []
        for line in encyclopedia.MANIFEST.read_text(encoding="utf-8").splitlines():
            digest, name = line.split()
            parts.append(Part(RAW / name, digest, Path(tmp), splits))
        with ProcessPoolExecutor(
            max_workers=args.workers, mp_context=get_context("spawn")
        ) as pool:
            n = sum(pool.map(extract, parts))
        totals: Counter[str] = Counter()
        for s in splits:
            totals.update(merge(parts, encyclopedia.DEST, s, DEST))
        if totals["pages"] + totals["excluded"] != n:
            raise ValueError("Inconsistent page totals")


if __name__ == "__main__":
    main()
