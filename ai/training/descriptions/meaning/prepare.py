"""Number the two English rows without reading titles, article IDs or external labels."""

from __future__ import annotations

import argparse
import sys
from array import array
from dataclasses import dataclass
from pathlib import Path
from typing import TYPE_CHECKING

from ai.training.corpus.prepare import ROOT

if TYPE_CHECKING:
    from collections.abc import Iterable

DATA = ROOT / "descriptions"
HERE = Path(__file__).parent
WORK = DATA / "meaning"


@dataclass(slots=True)
class Count:
    """Count all rows and all Masses before deciding which to align."""

    pages: int = 0
    paired: int = 0
    intro: int = 0
    short: int = 0
    names: int = 0


def encode(rows: Iterable[tuple[str, str]], out: Path) -> Count:
    """Save consecutive pairs even where one row is absent. Reserve ID zero."""
    if array("I").itemsize != 4 or sys.byteorder != "little":
        raise ValueError("Requires little endian four-byte integers")
    ids = {"": 0}
    count = Count()
    out.mkdir(parents=True, exist_ok=True)
    with (out / "rows").open("wb") as fw:
        for first, last in rows:
            x = first.casefold().split()
            y = last.casefold().split()
            count.intro += len(x)
            count.short += len(y)
            count.pages += 1
            count.paired += int(bool(x and y))
            values = array("I", [len(x), len(y)])
            values.extend(ids.setdefault(w, len(ids)) for w in (*x, *y))
            fw.write(values.tobytes())
    with (out / "words").open("w", encoding="utf-8", newline="\n") as fw:
        fw.writelines(s + "\n" for s in ids)
    (out / "letters").write_bytes(
        bytes(min(len(k), 255) if k.isalpha() else 0 for k in ids)
    )
    count.names = len(ids) - 1
    return count


def prepare(split: str, out: Path) -> None:
    """Use paired training pages or a small rehearsal on development alone."""
    if split not in {"dev", "train"}:
        raise ValueError("No paired test rows are used to train")
    with (
        (DATA / f"{split}.first.txt").open(encoding="utf-8") as first,
        (DATA / f"{split}.clean.txt").open(encoding="utf-8") as last,
    ):
        print(encode(zip(first, last, strict=True), out), flush=True)


def main() -> None:
    """Keep the rehearsal and full dictionaries separate."""
    parser = argparse.ArgumentParser(description=__doc__)
    parser.add_argument("source", choices=("dev", "train"))
    args = parser.parse_args()
    prepare(args.source, WORK / args.source)


if __name__ == "__main__":
    main()
