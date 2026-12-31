"""Test a displacement-supported continuation on a supplied paragraph opening."""

from __future__ import annotations

import argparse
import sys
from typing import TYPE_CHECKING

from ai.training.prose.free.echo.force.live import METHODS, generate
from ai.training.prose.free.echo.witness import Training
from ai.training.prose.free.questions import Prompt
from ai.training.prose.live.engine import Reader

if TYPE_CHECKING:
    from ai.training.prose.live.names import Words


def display(
    reader: Reader, t: Training, q: Prompt, methods: tuple[str, ...], *, trace: bool
) -> None:
    """Show the actual completed positions and the first rejected ordinary reply."""
    show = reader.names.show
    drafts = generate(reader, t, q)
    for k in methods:
        draft = drafts[k]
        print(k, show(draft.result.words), f"[{draft.result.stop}]", sep="\t")
        if trace:
            for s in draft.steps:
                via = s.via
                if s.d:
                    source = "generated" if s.generated else "received"
                    via += f" d={s.d} {source} exact={int(s.exact)}"
                proposal = show(s.before)
                if s.after != s.before:
                    proposal += f" -> {show(s.after)}"
                print(f"  {s.offset}  {via}  {proposal}")


def main() -> None:
    """Reset each separate opening."""
    parser = argparse.ArgumentParser(description=__doc__)
    parser.add_argument(
        "prefix", nargs="*", help="one opening per argument or stdin line"
    )
    parser.add_argument("--pilot", action="store_true")
    parser.add_argument("--earlier", action="append", default=[])
    parser.add_argument("--rule", choices=METHODS, action="append")
    parser.add_argument("--trace", action="store_true")
    args = parser.parse_args()
    with Reader(pilot=args.pilot) as reader:
        t = Training(reader)
        earlier: tuple[Words, ...] = tuple(
            reader.names.encode(row) for row in args.earlier
        )
        for line in args.prefix or sys.stdin:
            if line.strip():
                q = Prompt(earlier, reader.names.encode(line))
                display(
                    reader,
                    t,
                    q,
                    tuple(args.rule or ("three", "repeat")),
                    trace=args.trace,
                )


if __name__ == "__main__":
    main()
