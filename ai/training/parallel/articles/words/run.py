"""Find the earliest occurrence of each alphabetic sequence in training text."""

from __future__ import annotations

import argparse
import subprocess
import tempfile
from array import array
from pathlib import Path
from typing import TYPE_CHECKING

from ai.training.corpus.articles.index import shards
from ai.training.corpus.articles.lookup import Articles
from ai.training.parallel.articles.origins import OUT

if TYPE_CHECKING:
    from collections.abc import Sequence

    from ai.training.corpus.articles.index import Shard

WORK = OUT / "words"


def alphabetic(text: str) -> str:
    """Keep words whose complete casefolded spelling is alphabetic."""
    return " ".join(w for w in text.casefold().split() if w.isalpha())


def keys(path: Path) -> list[str]:
    """Require sorted unique sequences, each made of one or more words."""
    result: list[str] = []
    with path.open(encoding="utf-8") as f:
        for line in f:
            key = line.removesuffix("\n")
            if not key or alphabetic(key) != key or (result and key <= result[-1]):
                raise ValueError(f"Invalid or unordered key on line {len(result) + 1}")
            result.append(key)
    return result


def map_words(
    part: Shard, ids: dict[str, int], target: Path, totals: list[int]
) -> None:
    """Map each local ID to zero for omission, one for other words or its query ID."""
    counts = memoryview((part.directory / "counts").read_bytes()).cast("I")
    if counts.itemsize != 4 or counts[-1] != part.tokens:
        raise ValueError("Inconsistent token counts")
    mapping = array("I")
    with (part.directory / "words").open(encoding="utf-8") as f:
        for i, line in enumerate(f):
            word = line.removesuffix("\n")
            code = ids.get(word, 1) if word.isalpha() else 0
            if code > 1:
                totals[code] += counts[i + 1] - counts[i]
            mapping.append(code)
    if mapping[0] or len(mapping) + 1 != len(counts):
        raise ValueError("Inconsistent vocabulary")
    with target.open("wb") as out:
        mapping.tofile(out)


def scan(requests: Sequence[str], parts: Sequence[Shard], stage: Path) -> Path:
    """Search consecutive shards with one exact comparison per candidate placement."""
    binary = stage / "scan"
    subprocess.run(
        [
            "g++",
            "-std=c++20",
            "-O3",
            "-Wall",
            "-Wextra",
            "-Werror",
            Path(__file__).with_name("scan.cpp"),
            "-o",
            binary,
        ],
        check=True,
    )
    ids: dict[str, int] = {}
    for phrase in requests:
        for word in phrase.split():
            ids.setdefault(word, 2 + len(ids))
    totals = [0] * (2 + len(ids))
    numbered = stage / "queries"
    arguments = [str(binary), str(numbered)]
    stop = 0
    for i, part in enumerate(parts):
        text = part.directory / "text"
        if (
            part.first != stop
            or part.stop <= stop
            or text.stat().st_size != 4 * (2 + part.tokens + part.stop - part.first)
        ):
            raise ValueError("Incomplete or disordered training shards")
        codes = stage / f"codes{i}"
        map_words(part, ids, codes, totals)
        stop = part.stop
        arguments.extend((str(text), str(codes), str(stop)))
    with numbered.open("w", encoding="ascii") as f:
        print(len(totals), file=f)
        for phrase in requests:
            seq = [ids[w] for w in phrase.split()]
            origin = min(range(len(seq)), key=lambda i: totals[seq[i]])
            print(origin, *seq, file=f)
    hits = stage / "hits"
    with hits.open("wb") as out:
        subprocess.run(arguments, check=True, stdout=out)
    return hits


def verify(requests: list[str], path: Path, source: Articles) -> None:
    """Check every positive result directly against the original training text."""
    with path.open(encoding="ascii") as f:
        rows = [int(s) for s in f]
    if len(requests) != len(rows) or any(
        row < -1 or row >= source.rows[-1] for row in rows
    ):
        raise ValueError("Inconsistent result")
    matches = sorted((r, q) for r, q in zip(rows, requests, strict=True) if r >= 0)
    previous = -1
    checked = 0
    words: list[str] = []
    for row, key in matches:
        if row != previous:
            page = source.by_row(row)
            line = source.paragraphs(page)[row - page.first]
            folded = (word.casefold() for word in line.split())
            words = [word for word in folded if word.isalpha()]
            previous = row
            checked += 1
        phrase = key.split()
        if not any(
            words[i : i + len(phrase)] == phrase
            for i in range(len(words) - len(phrase) + 1)
        ):
            raise ValueError(f"Bad witness in row {row}")
    print(
        len(requests),
        "sequences,",
        len(matches),
        "found and verified in",
        checked,
        "paragraphs",
    )


def run(split: str) -> None:
    """Publish the results only after rechecking all matches against training."""
    requests = keys(WORK / f"{split}.keys")
    with tempfile.TemporaryDirectory(dir=WORK) as tmp:
        hits = scan(requests, shards(), Path(tmp))
        verify(requests, hits, Articles("train"))
        hits.replace(WORK / f"{split}.hits")


if __name__ == "__main__":
    parser = argparse.ArgumentParser(description=__doc__)
    parser.add_argument("--split", choices=["dev", "test", "sample"], default="dev")
    run(parser.parse_args().split)
