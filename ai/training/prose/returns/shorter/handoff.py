"""Start a new opening once the outside examples agree far enough beyond X."""

from __future__ import annotations

import argparse
import json
from contextlib import ExitStack
from pathlib import Path
from tempfile import TemporaryDirectory
from typing import TYPE_CHECKING

from ai.training.prose.live.engine import Reader
from ai.training.prose.live.local import local
from ai.training.prose.live.write import Draft, Step, explain

if TYPE_CHECKING:
    from ai.training.prose.live.names import Words


def write(reader: Reader, prompt: Words, *, through: int = 3, limit: int = 24) -> Draft:
    """Feed back every agreed interval, whether or not it ends on a multiple of six."""
    if limit < 1:
        raise ValueError("Supply a positive length")
    text: Words = ()
    steps: list[Step] = []
    while len(text) < limit:
        e = reader.inspect(prompt + text)
        chosen = reader.shorter.offer(e, through=through) or reader.decide(
            e, "confirmed"
        )
        piece = chosen.reply[: limit - len(text)]
        steps.append(Step(e, chosen, piece))
        if not piece:
            return Draft(text, "abstain", steps)
        if not piece[-1]:
            return Draft(text + piece[:-1], "End", steps)
        text += piece
    return Draft(text, "limit", steps)


def main() -> None:
    """Complete one supplied paragraph opening without any evaluation ledgers."""
    parser = argparse.ArgumentParser(description=__doc__)
    parser.add_argument("prompt")
    parser.add_argument(
        "--through",
        choices=(0, 3, 12),
        type=int,
        default=3,
        help="0 keeps the six-position decision, 3 verifies three after X, 12 verifies twelve from the cut",
    )
    parser.add_argument("--limit", type=int, default=24)
    parser.add_argument(
        "--trace", action="store_true", help="Show sources after writing"
    )
    source = parser.add_mutually_exclusive_group()
    source.add_argument("--pilot", action="store_true")
    source.add_argument("--prepared", type=Path)
    source.add_argument(
        "--training", action="append", type=Path, help="One document per path"
    )
    args = parser.parse_args()
    with ExitStack() as stack:
        base = args.prepared
        if args.training:
            base = Path(stack.enter_context(TemporaryDirectory()))
            local(args.training, base)
        reader = stack.enter_context(Reader(pilot=args.pilot, prepared=base))
        prompt = reader.names.encode(args.prompt)
        draft = write(reader, prompt, through=args.through, limit=args.limit)
        print(reader.names.show(draft.words), f"<{draft.stop}>")
        if args.trace:
            print(
                json.dumps(
                    [explain(reader, step) for step in draft.steps],
                    indent=2,
                    ensure_ascii=False,
                )
            )
            if not reader.sources.own:
                print(
                    "Adapted from Wikipedia contributors, CC BY-SA 4.0, https://creativecommons.org/licenses/by-sa/4.0/"
                )


if __name__ == "__main__":
    main()
