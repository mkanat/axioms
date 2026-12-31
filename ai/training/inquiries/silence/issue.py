"""Issue refusals first and filter sealed answers before reading any labels."""

from __future__ import annotations

import argparse
import hashlib
import json
from pathlib import Path
from tempfile import TemporaryDirectory
from typing import TYPE_CHECKING

from ai.training.inquiries.data import ROOT, SPLITS, requests
from ai.training.inquiries.issue import (
    answers,
    check_input,
    digest,
    paths,
    publish,
    verify,
)
from ai.training.inquiries.silence.gates import METHODS, Gate, Trial

if TYPE_CHECKING:
    from collections.abc import Iterator

    from ai.training.inquiries.data import Prompt, Words


WRITERS = {"positions": "combined", "move": "cross", "lexicon": "second"}
HOME = ROOT / "silence"


def mark(prompt: Prompt) -> str:
    """Bind refusals to this exact opening."""
    return hashlib.sha256(repr(prompt).encode()).hexdigest()


def receipt(items: tuple[Path, ...], output: Path) -> None:
    """Record the input files and decisions."""
    lines = [f"{digest(path)}  {path}\n" for path in items]
    with TemporaryDirectory(dir=output.parent) as temp:
        t = Path(temp) / output.name
        t.write_text("".join(lines), encoding="utf-8")
        t.replace(output)


def confirm(items: tuple[Path, ...], receipt: Path) -> None:
    """Require the same ordered paths and records as originally produced."""
    actual = [f"{digest(p)}  {p}" for p in items]
    if actual != receipt.read_text(encoding="utf-8").splitlines():
        raise ValueError(f"Source or decision changed after publication in {receipt}")


def files(split: str) -> tuple[Path, ...]:
    """Identify the two observed inputs, aggregate counts and permission record."""
    folder = HOME / split
    return (*paths(split), folder / "evidence.json", folder / "checks.jsonl")


def run(split: str) -> None:
    """Check positions, withhold references and keep all traces for verification."""
    folder = HOME / split
    folder.mkdir(parents=True, exist_ok=True)
    for source in paths(split):
        check_input(source)
    gate = Gate.fit()
    with TemporaryDirectory(dir=folder) as temp:
        out = Path(temp) / "checks.jsonl"
        with out.open("w", encoding="ascii") as f:
            for q in requests(split):
                trial = gate.inspect(q)
                print(json.dumps((mark(q), *trial), separators=(",", ":")), file=f)
        out.replace(folder / out.name)
    (folder / "evidence.json").write_text(
        json.dumps(gate.record.summary(), indent=2) + "\n", encoding="ascii"
    )
    receipt(files(split), folder / "checks.sha256")


def read(split: str) -> Iterator[tuple[str, Trial]]:
    """Require a complete record of each check before joining to any answer."""
    folder = HOME / split
    confirm(files(split), folder / "checks.sha256")
    with (folder / "checks.jsonl").open(encoding="ascii") as f:
        for row in f:
            key, flags, counts = json.loads(row)
            if tuple(flags) != METHODS:
                raise ValueError("Missing methods")
            yield key, Trial({k: tuple(v) for k, v in flags.items()}, counts)


def require(split: str, writer: str) -> Path:
    """Check the chosen comparison was sealed on the same prompts."""
    folder = ROOT / writer / split
    if WRITERS[writer] not in verify(folder, split):
        raise ValueError("Required original writer absent")
    return folder / f"{WRITERS[writer]}.jsonl"


def links(split: str, writer: str) -> tuple[Path, ...]:
    """Name each artifact required to recreate a filtered ledger."""
    reply = require(split, writer)
    folder = HOME / split
    return (
        folder / "checks.sha256",
        reply.parent / "written.sha256",
        reply,
        folder / writer / "written.sha256",
    )


def filter_answers(split: str, writer: str) -> None:
    """Use each independent verdict on the same already written words."""
    original = require(split, writer)
    p = HOME / split / writer
    rows = read(split)
    results = answers(original)

    def one(prompt: Prompt) -> dict[str, Words]:
        key, trial = next(rows)
        if key != mark(prompt):
            raise ValueError("Shifted question")
        reply = next(results)
        return {k: reply if allow else () for k, allow in trial.allow().items()}

    publish(p, split, one)
    if next(results, None) is not None or next(rows, None) is not None:
        raise ValueError("Extra openings")
    if digest(original) != digest(p / "all.jsonl"):
        raise ValueError("Original replies differ")
    receipt(links(split, writer), p / "filtered.sha256")


if __name__ == "__main__":
    parser = argparse.ArgumentParser(description=__doc__)
    parser.add_argument("split", choices=SPLITS)
    parser.add_argument("--filter", choices=WRITERS, action="append")
    args = parser.parse_args()
    if args.filter:
        for method in args.filter:
            filter_answers(args.split, method)
    else:
        run(args.split)
