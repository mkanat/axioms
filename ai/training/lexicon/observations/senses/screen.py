"""Check reuse of the words around a given Mass in the earlier English sources."""

from __future__ import annotations

import argparse
import subprocess
from array import array
from pathlib import Path
from typing import TYPE_CHECKING

from ai.training.bridges.tables import PG
from ai.training.lexicon.observations.derive import CORPORA, OUT
from ai.training.lexicon.opposites.screen import permitted
from ai.training.meaning.run import sentences

if TYPE_CHECKING:
    from collections.abc import Iterator

WORK = OUT / "senses"
INDEX = PG / "index"


def build(work: Path, name: str) -> Path:
    """Compile the local reader without installing external libraries."""
    result = work / name
    source = Path(__file__).with_name(f"{name}.cpp")
    subprocess.run(
        [
            "g++",
            "-std=c++20",
            "-Wall",
            "-Wextra",
            "-Werror",
            "-O3",
            source,
            "-o",
            result,
        ],
        check=True,
    )
    return result.absolute()


def ledger(work: Path) -> None:
    """Check for repeated sequences even in books excluded from the observations."""
    with (PG / "books.tsv").open(encoding="utf-8") as src:
        rows = [line.split()[1:4] for line in src if line.startswith("train\t")]
    use = permitted([r[0] for r in rows])
    with (work / "books.tsv").open("w", encoding="utf-8") as f:
        for row, keep in zip(rows, use, strict=True):
            print(*row, int(keep), sep="\t", file=f)


def read(path: Path) -> Iterator[tuple[int, int, list[str]]]:
    """Expect an ID, the marked zero-based token index and space-separated text."""
    with path.open(encoding="utf-8") as src:
        for row in src:
            label, offset, text = row.split("\t")
            words = text.casefold().split()
            i = int(offset)
            if not (int(label) > 0 and 0 <= i < len(words) and words[i].isalpha()):
                raise ValueError("Expected an alphabetic occurrence")
            kept = [w for w in words if w.isalpha()]
            if len(kept) < 4:
                raise ValueError("Expected at least four alphabetic positions")
            yield int(label), sum(w.isalpha() for w in words[:i]), kept


def ids(words: set[str], *, alphabet: Path | None = None) -> dict[str, int]:
    """Use the book spellings. Assign unknown words their own new IDs."""
    alpha = bytearray()
    found: dict[str, int] = {}
    with (INDEX / "words").open(encoding="utf-8") as f:
        for i, line in enumerate(f):
            w = line.rstrip("\n")
            alpha.append(w.isalpha())
            if w in words:
                found[w] = i
    if alphabet is not None:
        alphabet.write_bytes(alpha)
    found.update(
        {w: i for i, w in enumerate(sorted(words - found.keys()), start=len(alpha))}
    )
    return found


def previous(work: Path, known: dict[str, int]) -> None:
    """Keep row boundaries in the three earlier sentence collections."""
    buf: array[int] = array("I")
    unknown = 2**32 - 1
    with (work / "previous.bin").open("wb") as f:
        for row in sentences([*CORPORA, "tatoeba"], "train"):
            buf.extend(
                known.get(w, unknown) for w in row.casefold().split() if w.isalpha()
            )
            buf.append(0)
            if len(buf) > 2**20:
                buf.tofile(f)
                del buf[:]
        buf.tofile(f)


def screen(path: Path, work: Path) -> None:
    """Report any repeated six words and four repeated words covering the target."""
    work.mkdir(parents=True, exist_ok=True)
    ledger(work)
    vocab = {w for _, _, words in read(path) for w in words}
    code = ids(vocab, alphabet=work / "alpha.bin")
    seen: set[int] = set()
    with (work / "segments.tsv").open("w", encoding="ascii") as f:
        for label, pivot, line in read(path):
            if label in seen:
                raise ValueError("Repeated ID")
            seen.add(label)
            print(label, pivot, len(line), *(code[w] for w in line), sep="\t", file=f)
    previous(work, code)
    subprocess.run([build(work, "overlap"), work, INDEX / "text"], check=True)


if __name__ == "__main__":
    parser = argparse.ArgumentParser(description=__doc__)
    parser.add_argument("path", type=Path)
    parser.add_argument("--work", type=Path, default=WORK)
    args = parser.parse_args()
    screen(args.path, args.work)
