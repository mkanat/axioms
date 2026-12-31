"""Publish statements and the short replies revised by reading them back."""

from __future__ import annotations

import argparse
import csv
from pathlib import Path
from tempfile import TemporaryDirectory
from typing import TYPE_CHECKING, NamedTuple

from ai.training.inquiries.data import ROOT, SPLITS, requests
from ai.training.inquiries.issue import answers, digest, seal, verify
from ai.training.inquiries.issue import write as outputs
from ai.training.inquiries.respond.arrange import NAMES, PAIRED, write
from ai.training.inquiries.respond.live import Reader
from ai.training.inquiries.respond.run import DEST
from ai.training.inquiries.score import evaluate

if TYPE_CHECKING:
    from collections.abc import Iterator
    from typing import TextIO

    from ai.training.inquiries.data import Prompt, Words
    from ai.training.inquiries.respond.arrange import Draft
    from ai.training.inquiries.respond.place import Inventory


class Inputs(NamedTuple):
    """A fixed pair of answer proposals, empty tuples where unavailable."""

    first: Words
    second: Words


def previous(split: str) -> Iterator[Inputs]:
    """Read only the two visible-prompt answers, after verifying the original seal."""
    folder = ROOT / "positions" / split
    methods = verify(folder, split)
    if not {"combined", "second"}.issubset(methods):
        raise ValueError("Missing source choices")
    for a, b in zip(
        answers(folder / "combined.jsonl"),
        answers(folder / "second.jsonl"),
        strict=True,
    ):
        if (b and not a) or (b and a == b):
            raise ValueError((a, b))
        yield Inputs(a, b)


def trace(d: Draft) -> tuple[str, ...]:
    """Save word positions and support, with no request labels."""
    key = d.contest.by_method.get("signed")
    if not key:
        return ("-",) * 10
    p = key.prepared.plan
    u, v = key.score
    return (
        p.form.view(),
        str(p.support.count),
        str(p.support.complete),
        str(len(p.parts)),
        str(len(p.parts[0])),
        str(len(p.left)),
        str(len(p.right)),
        str(key.site.answer),
        str(u),
        str(v),
    )


class Batch:
    """Place and compare two proposed answers without receiving their evaluation."""

    def __init__(
        self, inventory: Inventory, pairs: Iterator[Inputs], log: TextIO
    ) -> None:
        """Hold the common choices in prompt order."""
        self.inventory = inventory
        self.pairs = pairs
        self.log = csv.writer(log, delimiter="\t", lineterminator="\n")
        header = (
            "form",
            "paragraphs",
            "whole",
            "pieces",
            "first",
            "left",
            "right",
            "at",
            "near",
            "all",
        )
        self.log.writerow([f"{name}_{k}" for name in ("A", "B") for k in header])

    def __call__(self, q: Prompt) -> dict[str, Words]:
        """Construct with the first answer, then separately compare the two."""
        a, b = next(self.pairs)
        x, y = write(self.inventory, q, a, b)
        self.log.writerow((*trace(x), *trace(y)))
        return {**x.say(q, self.inventory.record.p_end), **x.against(y)}


def commit(stage: Path, root: Path, split: str) -> None:
    """Separate short and long trials so a whole statement is never scored as A."""
    for group, tags in (("words", PAIRED), ("statements", NAMES)):
        folder = root / group
        folder.mkdir(exist_ok=True)
        for tag in tags:
            name = f"{tag}.jsonl"
            (stage / name).replace(folder / name)
        seal(folder, split, tags)
    log = stage / "trace.tsv"
    log.replace(root / log.name)
    sources = (
        ROOT / "positions" / split / "written.sha256",
        root / "words" / "written.sha256",
        root / "statements" / "written.sha256",
        root / log.name,
    )
    with (stage / "reply.sha256").open("w", encoding="utf-8") as out:
        for path in sources:
            print(digest(path), path, sep="  ", file=out)
    (stage / "reply.sha256").replace(root / "reply.sha256")


def issue(split: str) -> None:
    """Write every result in one pass, withholding the reference answers."""
    root = DEST / split
    root.mkdir(exist_ok=True, parents=True)
    pairs = previous(split)
    inventory = Reader().inventory
    with TemporaryDirectory(dir=root) as tmp:
        stage = Path(tmp)
        with (stage / "trace.tsv").open("w", encoding="utf-8") as f:
            methods = outputs(stage, requests(split), Batch(inventory, pairs, f))
        if set(methods) != set(PAIRED) | set(NAMES) or next(pairs, None) is not None:
            raise ValueError("Inconsistent answer streams")
        commit(stage, root, split)


def verify_reply(split: str) -> None:
    """Check both levels and every address in the trace before counting anything."""
    root = DEST / split
    for line in (root / "reply.sha256").read_text(encoding="utf-8").splitlines():
        expected, path = line.split("  ", 1)
        if digest(Path(path)) != expected:
            raise ValueError(path)
    for group, tags in (("words", PAIRED), ("statements", NAMES)):
        if set(verify(root / group, split)) != set(tags):
            raise ValueError(group)
    original = ROOT / "positions" / split / "combined.jsonl"
    if (
        len(
            {
                digest(original),
                digest(root / "words" / "original.jsonl"),
                digest(root / "statements" / "bare.jsonl"),
            }
        )
        != 1
    ):
        raise ValueError("Different primary answer")


def score(split: str) -> None:
    """Read the sealed forecasts only after publication."""
    verify_reply(split)
    pairs = tuple((k, "original") for k in PAIRED if k != "original")
    check = tuple(("signed", k) for k in PAIRED if k not in {"signed", "original"})
    evaluate(DEST / split / "words", split, pairs + check)


if __name__ == "__main__":
    parser = argparse.ArgumentParser(description=__doc__)
    parser.add_argument("split", choices=SPLITS)
    parser.add_argument("--score", action="store_true")
    args = parser.parse_args()
    (score if args.score else issue)(args.split)
