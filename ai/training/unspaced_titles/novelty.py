"""Audit whether an entire projected title occurred anywhere in training letters."""

from __future__ import annotations

import argparse
import subprocess
from pathlib import Path
from tempfile import TemporaryDirectory

from ai.training.boundaries.run import SOURCE
from ai.training.unspaced_titles.bare import RAW
from ai.training.unspaced_titles.run import OUT
from ai.training.wordspaces.run import build
from ai.training.wordspaces.stream import STRIP


def project(raw: bytes) -> str:
    """Apply exactly the same ASCII deletion as the word inference experiment."""
    return " ".join(raw.translate(None, STRIP).decode("ascii").lower().split())


def scan(
    queries: set[str], training: Path, work: Path, fresh: set[bytes] | None = None
) -> set[str]:
    """Match complete spellings at any position inside one row, ignoring case."""
    with TemporaryDirectory(dir=work) as tmp:
        directory = Path(tmp)
        executable = directory / "align"
        build(executable)
        (directory / "spellings").write_text(
            "\n".join(sorted(queries)), encoding="ascii"
        )
        with (
            training.open("rb") as letters,
            (directory / "train.letters").open("wb") as folded,
        ):
            for row in letters:
                source = row.lower()
                if len(source) > 1 and not source.rstrip(b"\n").isalpha():
                    raise ValueError("Unexpected characters in training letters")
                if fresh is not None:
                    fresh.discard(source)
                folded.write(source)
        subprocess.run([str(executable), str(directory), "seen"], check=True)
        return set((directory / "found").read_text(encoding="ascii").split())


def main() -> None:
    """Consult evaluation titles only once every inference pass is complete."""
    parser = argparse.ArgumentParser(description=__doc__)
    parser.add_argument("splits", nargs="+", choices=("dev", "test"))
    args = parser.parse_args()
    names: set[str] = set()
    fresh: set[bytes] = set()
    for split in args.splits:
        for form in ("inferred", "supplied", "bare"):
            if not (OUT / f"{split}.{form}.tsv").exists():
                raise ValueError(f"Missing {split} predictions for {form}")
        with (SOURCE / f"{split}.titles").open("rb") as titles:
            names.update(project(line).replace(" ", "") for line in titles)
        with (RAW / f"{split}.letters").open("rb") as rows:
            fresh.update(row.lower() for row in rows)
    names.discard("")
    found = scan(names, RAW / "train.letters", OUT, fresh)
    for split in args.splits:
        with (
            (SOURCE / f"{split}.titles").open("rb") as titles,
            (RAW / f"{split}.letters").open("rb") as rows,
            (OUT / f"{split}.seen.tsv").open("w", encoding="ascii") as out,
        ):
            for line, row in zip(titles, rows, strict=True):
                reference = project(line)
                print(
                    reference,
                    int(reference.replace(" ", "") in found),
                    int(row.lower() not in fresh),
                    sep="\t",
                    file=out,
                )
    print(len(names), "distinct nonempty queries", len(found), "found")


if __name__ == "__main__":
    main()
