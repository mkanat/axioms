"""Seal forward answers and their proof records before scoring or inverse trials."""

from __future__ import annotations

import argparse
import json
from pathlib import Path
from tempfile import TemporaryDirectory
from typing import TYPE_CHECKING

from ai.training.inquiries.data import SPLITS
from ai.training.inquiries.issue import digest, publish
from ai.training.inquiries.reciprocal.decision import choose
from ai.training.inquiries.reciprocal.live import Reader
from ai.training.inquiries.reciprocal.rows import HOME, STORE

if TYPE_CHECKING:
    from ai.training.inquiries.data import Prompt, Words
    from ai.training.inquiries.reciprocal.decision import Trial


def seal(paths: tuple[Path, ...], output: Path) -> None:
    """Publish a list of exact derived sources."""
    with output.open("w", encoding="utf-8") as f:
        for path in paths:
            print(digest(path), path, sep="  ", file=f)


def check(path: Path) -> None:
    """Reject any changed inputs."""
    checked = 0
    for row in path.read_text(encoding="utf-8").splitlines():
        expected, source = row.split("  ", 1)
        if expected != digest(Path(source)):
            raise ValueError(f"Changed file {source}")
        checked += 1
    if not checked:
        raise ValueError(f"Empty manifest {path}")


def compact(t: Trial) -> tuple[Words, int, dict[str, str], dict[str, int]]:
    """Represent each sequence of correct positions by its binary digits."""
    flags: dict[str, str] = {
        k: "".join("1" if x else "0" for x in v) for k, v in t.exact.items()
    }
    return t.answer, t.begin, flags, t.counts


def issue(split: str) -> None:
    """Write all interventions on the same two offers."""
    folder = HOME / split
    folder.mkdir(parents=True, exist_ok=True)
    with TemporaryDirectory(dir=folder) as tmp:
        counts = Path(tmp) / "counts.jsonl"
        with Reader() as r, counts.open("w", encoding="utf-8") as f:

            def predict(q: Prompt) -> dict[str, Words]:
                trials = r.compare(q)
                print(
                    json.dumps(
                        list(map(compact, trials)),
                        ensure_ascii=False,
                        separators=(",", ":"),
                    ),
                    file=f,
                )
                return choose(*trials)

            publish(folder, split, predict)
        path = counts.replace(folder / counts.name)
        seal(
            (folder / "written.sha256", STORE / "built.sha256", path),
            folder / "issued.sha256",
        )
    print("Issued", split, digest(folder / "issued.sha256"))


if __name__ == "__main__":
    p = argparse.ArgumentParser(description=__doc__)
    p.add_argument("split", choices=SPLITS)
    issue(p.parse_args().split)
