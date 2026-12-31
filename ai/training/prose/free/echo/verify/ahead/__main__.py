"""Write up to 36 positions from one or more openings, with an optional decision trace."""

from __future__ import annotations

import argparse
import sys
from typing import TYPE_CHECKING

from ai.training.prose.free.echo.verify.ahead.write import TAGS, live
from ai.training.prose.free.echo.verify.audit import Prompt
from ai.training.prose.live.engine import Reader

if TYPE_CHECKING:
    from ai.training.prose.free.echo.verify.ahead.write import Action
    from ai.training.prose.free.echo.verify.offers import Rows


def explain(reader: Reader, log: list[Action], tag: str) -> None:
    """Show the current placement, any warning and the next positions tried."""
    show = reader.names.show
    for step in log:
        ordinary = step.original.offer
        choice = step.after.offer
        print(step.start, ordinary.via, show(ordinary.reply), sep="\t")
        if step.before != step.original:
            print(
                "  current replacement",
                step.before.offer.via,
                show(step.before.offer.reply),
                sep="\t",
            )
        if step.warning:
            following = step.warning.offer
            print("  warning", following.via, show(following.reply), sep="\t")
        if step.witness:
            witness = step.witness.offer
            print("  chosen", choice.via, show(choice.reply), sep="\t")
            status = "also chosen" if tag == "commit" else "available"
            print("  " + status, witness.via, show(witness.reply), sep="\t")


def display(
    reader: Reader, rows: Rows, tags: list[str], *, trace: bool = False
) -> None:
    """Use reader IDs directly, including those for newly visible words."""
    if not rows or not all(rows):
        raise ValueError("Supply nonempty paragraphs")
    q = Prompt(rows, len(reader.names.letters), memoryview(reader.names.letters))
    session = live(reader, q)
    for tag in tags:
        result, log = session.write(tag)
        print(tag, reader.names.show(result.words), f"[{result.stop}]", sep="\t")
        if trace:
            explain(reader, log, tag)


def main() -> None:
    """Accept one opening per argument or line and optional earlier paragraphs."""
    parser = argparse.ArgumentParser(description=__doc__)
    parser.add_argument("openings", nargs="*")
    parser.add_argument("--pilot", action="store_true")
    parser.add_argument("--trace", action="store_true")
    parser.add_argument("--rule", choices=TAGS, action="append")
    parser.add_argument("--earlier", action="append", default=[])
    args = parser.parse_args()
    with Reader(pilot=args.pilot) as reader:
        earlier = tuple(reader.names.encode(x) for x in args.earlier)
        for line in args.openings or sys.stdin:
            if line.strip():
                prompt = (*earlier, reader.names.encode(line))
                display(
                    reader,
                    prompt,
                    args.rule or ["combined6", "never", "ahead"],
                    trace=args.trace,
                )


if __name__ == "__main__":
    main()
