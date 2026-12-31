"""Issue and replay all altered and original versions with the same reader."""

from __future__ import annotations

import argparse
from contextlib import ExitStack
from pathlib import Path
from tempfile import TemporaryDirectory
from typing import TYPE_CHECKING

from ai.training.inquiries.changes import inputs, writers
from ai.training.inquiries.changes.natural import address
from ai.training.inquiries.issue import answers, write

if TYPE_CHECKING:
    from ai.training.inquiries.data import Words

REPLAY = 101


def paths(split: str, group: str) -> tuple[Path, ...]:
    """List all and only the chosen answers in the group."""
    root = inputs.WORK / split
    return (
        root / "prepared.sha256",
        *((root / group / f"{k}.jsonl") for k in writers.METHODS[group]),
    )


def verify(split: str, group: str) -> None:
    """Require unchanged questions as well as unchanged answers."""
    root = inputs.WORK / split
    inputs.check(inputs.inputs(split), root / "prepared.sha256")
    inputs.check(paths(split, group), root / group / "written.sha256")


def replay(split: str, group: str) -> None:
    """Rebuild a fresh reader, reversing the order on one request in 101."""
    verify(split, group)
    root = inputs.WORK / split / group
    methods = writers.METHODS[group]
    streams = [answers(root / f"{k}.jsonl") for k in methods]
    chosen = []
    for n, (q, values) in enumerate(
        zip(inputs.stream(split), zip(*streams, strict=True), strict=True)
    ):
        if n % REPLAY == 0:
            chosen.append((q, dict(zip(methods, values, strict=True))))
    count = 0
    with ExitStack() as stack:
        predict = writers.reader(stack, group)
        for q, earlier in reversed(chosen):
            reply = predict(q)
            if earlier != reply:
                raise ValueError((group, address(q), "Order dependence"))
            count += len(reply)
    lines = "step\trequests\treplies\n" + f"{REPLAY}\t{len(chosen)}\t{count}\n"
    (root / "replayed.tsv").write_text(lines, encoding="ascii")
    inputs.seal(
        (root / "written.sha256", root / "replayed.tsv"), root / "replayed.sha256"
    )
    print(split, group, "verified", count, "replies", flush=True)


def publish(split: str, group: str) -> None:
    """Write, close and verify all streams before consulting reference evidence."""
    root = inputs.WORK / split / group
    root.mkdir(exist_ok=True)
    with TemporaryDirectory(dir=root) as td:
        p = Path(td)
        with ExitStack() as stack:
            keys = write(p, inputs.stream(split), writers.reader(stack, group))
        if set(keys) != set(writers.METHODS[group]):
            raise ValueError("Writer names changed")
        for k in keys:
            (p / f"{k}.jsonl").replace(root / f"{k}.jsonl")
        inputs.seal(paths(split, group), root / "written.sha256")
    print(split, group, "written", flush=True)


def archive(split: str) -> None:
    """Verify the set of writer families and the independent replay digests."""
    root = inputs.WORK / split
    for group in writers.METHODS:
        verify(split, group)
        folder = root / group
        inputs.check(
            (folder / "written.sha256", folder / "replayed.tsv"),
            folder / "replayed.sha256",
        )
    inputs.seal(
        tuple(root / g / "replayed.sha256" for g in writers.METHODS),
        root / "all.sha256",
    )


def load(split: str, group: str) -> dict[str, dict[str, Words]]:
    """Associate sealed answers with query text alone."""
    root = inputs.WORK / split
    inputs.check(
        tuple(root / g / "replayed.sha256" for g in writers.METHODS),
        root / "all.sha256",
    )
    verify(split, group)
    methods = writers.METHODS[group]
    streams = [answers(root / group / f"{k}.jsonl") for k in methods]
    return {
        address(q): dict(zip(methods, values, strict=True))
        for q, values in zip(
            inputs.stream(split), zip(*streams, strict=True), strict=True
        )
    }


def main() -> None:
    """Run just one reader at a time to keep the memory footprint bounded."""
    parser = argparse.ArgumentParser(description=__doc__)
    parser.add_argument("split", choices=inputs.EXPERIMENTS)
    parser.add_argument("--group", choices=tuple(writers.METHODS), action="append")
    parser.add_argument("--only", choices=("issue", "replay", "archive"))
    args = parser.parse_args()
    for g in args.group or writers.METHODS:
        if args.only in {None, "issue"}:
            publish(args.split, g)
        if args.only in {None, "replay"}:
            replay(args.split, g)
    if args.only == "archive" or (not args.group and not args.only):
        archive(args.split)


if __name__ == "__main__":
    main()
