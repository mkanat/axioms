"""Complete arbitrary English prompts with the paper's position comparisons."""

from __future__ import annotations

import argparse
import json
import sys
from contextlib import ExitStack
from pathlib import Path
from tempfile import TemporaryDirectory
from typing import TYPE_CHECKING

from ai.training.prose.combined.agreement import live as corroboration
from ai.training.prose.combined.live import RULES
from ai.training.prose.history import extras
from ai.training.prose.live.engine import Reader
from ai.training.prose.live.local import local
from ai.training.prose.live.write import Length, explain, write

if TYPE_CHECKING:
    from collections.abc import Iterable


def parse() -> argparse.Namespace:
    """Accept independent prompts or a stream with one prompt per line."""
    parser = argparse.ArgumentParser(description=__doc__)
    parser.add_argument(
        "prefix",
        nargs="*",
        help="one quoted paragraph opening per prompt, or read stdin",
    )
    source = parser.add_mutually_exclusive_group()
    source.add_argument(
        "--pilot", action="store_true", help="use the small Wikipedia rehearsal"
    )
    source.add_argument(
        "--training",
        type=Path,
        action="append",
        help="use a local UTF-8 document with one row per line, repeat for more",
    )
    parser.add_argument(
        "--earlier",
        action="append",
        default=[],
        help="earlier paragraph for history, oldest first",
    )
    parser.add_argument(
        "--rule",
        action="append",
        help="text (default), text_col, combined, combined_col, one, one_col, three, return, confirmed, shorter, fixed, supported, history, J-elected, opening, rare, gap, joint, partners, agreement, or another literal ballot",
    )
    parser.add_argument(
        "--limit", type=int, default=6, help="maximum new positions including any End"
    )
    parser.add_argument(
        "--stride",
        type=int,
        choices=[1, 6],
        default=6,
        help="positions before realigning",
    )
    parser.add_argument(
        "--json", action="store_true", help="one JSON object per prompt and rule"
    )
    parser.add_argument(
        "--trace",
        action="store_true",
        help="include alignments and exact sources when available",
    )
    args = parser.parse_args()
    if args.limit < 1:
        parser.error("--limit must be positive")
    if not args.rule:
        args.rule = ["text"]
    if args.training and set(args.rule) & {
        *corroboration.RULES,
        "combined",
        "combined_col",
        "partners",
        "agreement",
        "unseen",
        "opening",
        "opening_col",
    }:
        parser.error("Those rules need separate tables from the Wikipedia experiment")
    if args.earlier and not set(args.rule) & {
        "history",
        "history_col",
        extras.ELECTED,
        *extras.LABELS,
        *RULES,
        *corroboration.RULES,
    }:
        parser.error("Include a history rule to use --earlier")
    return args


def complete(reader: Reader, prompts: Iterable[str], args: argparse.Namespace) -> None:
    """Never feed the reply to one prompt to the next independent prompt."""
    names = reader.names
    earlier = tuple(names.encode(x) for x in args.earlier)
    for line in prompts:
        prompt = names.encode(line)
        if not prompt:
            raise ValueError("Each prompt needs at least one token")
        for rule in args.rule:
            draft = write(
                reader,
                prompt,
                rule,
                earlier=earlier,
                length=Length(args.limit, args.stride),
            )
            steps = [explain(reader, s) for s in draft.steps] if args.trace else []
            if args.json:
                print(
                    json.dumps(
                        {
                            "prefix": names.show(prompt),
                            "rule": rule,
                            "continuation": names.show(draft.words),
                            "stop": draft.stop,
                            "stride": args.stride,
                            "trace": steps,
                        },
                        ensure_ascii=False,
                    ),
                    flush=True,
                )
            else:
                print(
                    f"{rule}  {names.show(prompt)} | {names.show(draft.words)}  [{draft.stop}]"
                )
                for step in steps:
                    for key, value in step.items():
                        print("    " if key == "cut" else "      ", key, value)
                sys.stdout.flush()


def main() -> None:
    """Use temporary files for a local collection and keep existing corpora untouched."""
    args = parse()
    with ExitStack() as stack:
        base = None
        if args.training:
            base = Path(stack.enter_context(TemporaryDirectory()))
            local(args.training, base)
        reader = stack.enter_context(Reader(pilot=args.pilot, prepared=base))
        complete(reader, args.prefix or sys.stdin, args)


if __name__ == "__main__":
    try:
        main()
    except (FileNotFoundError, ValueError) as exc:
        sys.exit(
            f"{exc}\nSee ai/training/prose/live/README.md for preparation and rules."
        )
