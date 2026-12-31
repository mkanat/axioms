"""Validate site permutation and rank all retained sources again by binary search."""

from __future__ import annotations

import argparse
import subprocess
from pathlib import Path
from tempfile import TemporaryDirectory
from typing import TYPE_CHECKING

from ai.training.descriptions.write.verify.full import records
from ai.training.descriptions.write.verify.load import DATA, ROOT, numbers
from ai.training.descriptions.write.verify.run import compile_binary

if TYPE_CHECKING:
    from collections.abc import Iterator

    from ai.training.descriptions.write.verify.load import Request


def inputs(base: Path, queries: Path, split: str, work: Path) -> Path:
    """Make a compact set of all visible paragraphs, without description prefixes."""

    def paragraphs() -> Iterator[Request]:
        requests = queries / f"{split}.blank.tsv"
        for _, q in records(requests, "blank", [], None):
            yield q

    target = work / "paragraphs.txt"
    ids = numbers(base / "index", paragraphs())
    with target.open("w", encoding="ascii") as out:
        for i, q in enumerate(paragraphs()):
            if q.page != i:
                raise ValueError("Misordered request")
            out.write(" ".join(map(str, map(ids.__getitem__, q.tokens))) + "\n")
    return target


def audit(
    base: Path, queries: Path, split: str, work: Path, binary: Path
) -> dict[str, int]:
    """Require validation of the index before using it to rederive all supporters."""
    paragraphs = inputs(base, queries, split, work)
    with paragraphs.open(encoding="ascii") as f:
        result = subprocess.run(
            [binary, base / "index", base / f"{split}.evidence.tsv"],
            stdin=f,
            check=True,
            text=True,
            capture_output=True,
        )
    return {key: int(n) for key, n in (s.split() for s in result.stdout.splitlines())}


def main() -> None:
    """Check all sites and retained positions after the original decisions are sealed."""
    parser = argparse.ArgumentParser(description=__doc__)
    parser.add_argument("split", choices=("dev", "test"))
    parser.add_argument("--pilot", action="store_true")
    args = parser.parse_args()
    if args.pilot and args.split != "dev":
        parser.error("The pilot uses development rows only")
    base = ROOT / "pilot" if args.pilot else ROOT
    queries = DATA / "checks" / ("pilot" if args.pilot else "")
    folder = ROOT / "verify"
    folder.mkdir(parents=True, exist_ok=True)
    with TemporaryDirectory(dir=folder) as t:
        path = Path(t)
        binary = compile_binary(path, "indexed")
        try:
            counts = audit(base, queries, args.split, path, binary)
        except subprocess.CalledProcessError as error:
            error.add_note(error.stderr)
            raise
    for label, total in sorted(counts.items()):
        print(label, total)
    print("All sorted tables and retained source positions agree.")


if __name__ == "__main__":
    main()
