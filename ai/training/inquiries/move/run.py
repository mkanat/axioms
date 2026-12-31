"""Write and seal every proposal, including the exact placement information."""

from __future__ import annotations

import argparse
import json
from pathlib import Path
from tempfile import TemporaryDirectory
from typing import TYPE_CHECKING

from ai.training.inquiries.data import SPLITS
from ai.training.inquiries.issue import digest, publish, verify
from ai.training.inquiries.move.live import WORK, Writer, read_line

if TYPE_CHECKING:
    from collections.abc import Iterator

    from ai.training.inquiries.data import Prompt, Words
    from ai.training.inquiries.move.live import Report

FILES = ("written.sha256", "training.json", "trace.jsonl")


def write(split: str) -> None:
    """Close every response stream before sealing its companion evidence."""
    folder = WORK / split
    folder.mkdir(parents=True, exist_ok=True)
    with TemporaryDirectory(dir=folder) as tmp:
        stage = Path(tmp)
        with (stage / "trace.jsonl").open("w", encoding="ascii") as out, Writer() as w:

            def propose(q: Prompt) -> dict[str, Words]:
                report = w.inspect(q)
                print(report.as_line(), file=out)
                return report.replies(q.passage)

            publish(folder, split, propose)
            stats = json.dumps(w.facts._asdict(), sort_keys=True)
            (stage / "training.json").write_text(stats + "\n", encoding="ascii")
            print(stats)
        for name in FILES[1:]:
            (stage / name).replace(folder / name)
        with (stage / "trace.sha256").open("w", encoding="ascii") as f:
            for name in FILES:
                path = folder / name
                print(digest(path), path, file=f, sep="  ")
        (stage / "trace.sha256").replace(folder / "trace.sha256")


def reports(split: str) -> Iterator[Report]:
    """Require unchanged answer and placement ledgers."""
    folder = WORK / split
    verify(folder, split)
    records = (folder / "trace.sha256").read_text(encoding="ascii").splitlines()
    for name, line in zip(FILES, records, strict=True):
        path = folder / name
        if line != f"{digest(path)}  {path}":
            raise ValueError("Changed evidence")
    with (folder / "trace.jsonl").open(encoding="ascii") as f:
        for row in f:
            yield read_line(row)


if __name__ == "__main__":
    parser = argparse.ArgumentParser(description=__doc__)
    parser.add_argument("split", choices=SPLITS)
    write(parser.parse_args().split)
